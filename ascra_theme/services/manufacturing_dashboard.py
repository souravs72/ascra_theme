import frappe
from frappe import _
from frappe.utils import add_days, cint, flt, formatdate, getdate, today

OPEN_WO_STATUSES = ("Not Started", "In Process", "Submitted")
CLOSED_WO_STATUSES = ("Completed", "Stopped", "Closed", "Cancelled")
OPEN_JOB_STATUSES = ("Open", "Work In Progress", "Material Transferred", "On Hold")

MAX_ROWS = 8


def get_operations_dashboard(company=None, from_date=None, to_date=None):
	"""Role-aware operations payload. Never bypasses DocType permissions."""
	if frappe.session.user == "Guest":
		frappe.throw(_("Not permitted"), frappe.PermissionError)

	caps = get_capabilities()
	if not caps["any"]:
		return {
			"available": False,
			"persona": "none",
			"headline": _("No manufacturing access"),
			"insight": _("Your roles do not include production, quality, or stock documents."),
			"capabilities": caps,
			"kpis": [],
			"charts": {},
			"tiles": [],
			"actions": [],
			"sections": {},
			"filters": _filters(company, from_date, to_date),
		}

	filters = _filters(company, from_date, to_date)
	kpis = []
	actions = []
	sections = {}

	if caps["work_order"]:
		prod = _production(filters)
		kpis.extend(prod["kpis"])
		actions.extend(prod["actions"])
		sections["production"] = prod["section"]
		materials = _materials(filters)
		kpis.extend(materials["kpis"])
		actions.extend(materials["actions"])
		sections["materials"] = materials["section"]

	if caps["job_card"] or caps["workstation"] or caps["downtime"]:
		floor = _floor(filters, caps)
		kpis.extend(floor["kpis"])
		actions.extend(floor["actions"])
		sections["floor"] = floor["section"]

	if caps["quality"]:
		quality = _quality(filters)
		kpis.extend(quality["kpis"])
		actions.extend(quality["actions"])
		sections["quality"] = quality["section"]

	if caps["sales_order"]:
		delivery = _delivery(filters)
		kpis.extend(delivery["kpis"])
		actions.extend(delivery["actions"])
		sections["delivery"] = delivery["section"]

	actions = _sort_actions(actions)[:12]
	persona = caps["persona"]
	charts = _charts(filters, caps)
	tiles = _summary_tiles(kpis, sections, charts)
	return {
		"available": True,
		"persona": persona,
		"persona_label": _persona_label(persona),
		"headline": _headline(persona),
		"insight": build_insight(kpis, actions, persona),
		"capabilities": caps,
		"kpis": kpis,
		"charts": charts,
		"tiles": tiles,
		"actions": actions,
		"sections": sections,
		"quick_actions": _quick_actions(caps),
		"filters": filters,
	}


def get_capabilities():
	roles = set(frappe.get_roles())
	caps = {
		"work_order": _can_read("Work Order"),
		"job_card": _can_read("Job Card"),
		"downtime": _can_read("Downtime Entry"),
		"workstation": _can_read("Workstation"),
		"quality": _can_read("Quality Inspection"),
		"sales_order": _can_read("Sales Order"),
		"production_plan": _can_read("Production Plan"),
		"plant_floor": _can_read("Plant Floor"),
		"is_manager": bool(roles & {"Manufacturing Manager", "System Manager", "Administrator"}),
		"is_user": "Manufacturing User" in roles,
		"is_operator": "Operator" in roles,
		"is_quality": "Quality Manager" in roles,
		"is_stock": bool(roles & {"Stock User", "Stock Manager"}),
		"is_sales": bool(roles & {"Sales User", "Sales Manager"}),
		"roles": sorted(roles),
	}
	caps["any"] = any(
		caps[key]
		for key in (
			"work_order",
			"job_card",
			"downtime",
			"workstation",
			"quality",
			"sales_order",
		)
	)
	caps["persona"] = _persona(caps)
	caps["employee"] = _employee_for_user() if caps["is_operator"] or caps["job_card"] else None
	return caps


def build_insight(kpis, actions, persona="manager"):
	kpi_map = {k["key"]: k for k in kpis}
	critical = [a for a in actions if a.get("severity") == "critical"]
	if critical:
		return critical[0]["summary"]
	if actions:
		return _("{0} items need attention today.").format(len(actions))

	achievement = kpi_map.get("achievement")
	if achievement and achievement.get("value") is not None:
		return _("Production is at {0}% of plan. No blockers right now.").format(achievement["display"])
	if persona == "operator":
		return _("No assigned job cards need you right now.")
	return _("No blockers right now.")


def _persona(caps):
	if not caps.get("any"):
		return "observer"
	if caps["is_manager"]:
		return "manager"
	if caps["is_operator"] and not caps["is_user"]:
		return "operator"
	if caps["is_user"]:
		return "user"
	if caps["is_quality"] and caps["quality"]:
		return "quality"
	if caps["is_sales"] and caps["sales_order"]:
		return "sales"
	if caps["is_stock"]:
		return "stock"
	if caps["work_order"]:
		return "user"
	if caps["job_card"]:
		return "operator"
	if caps["quality"]:
		return "quality"
	return "observer"


def _persona_label(persona):
	return {
		"manager": _("Production control"),
		"user": _("Shop execution"),
		"operator": _("Shop floor"),
		"quality": _("Quality"),
		"sales": _("Delivery"),
		"stock": _("Materials"),
		"observer": _("Operations"),
		"none": _("No access"),
	}.get(persona, _("Operations"))


def _headline(persona):
	return {
		"manager": _("What needs a decision today"),
		"user": _("What to run on the floor"),
		"operator": _("Your work right now"),
		"quality": _("Quality that needs a call"),
		"sales": _("Orders that may miss the date"),
		"stock": _("What can block production"),
	}.get(persona, _("Operations"))


def _can_read(doctype):
	if not frappe.db.exists("DocType", doctype):
		return False
	return bool(frappe.has_permission(doctype, "read"))


def _filters(company, from_date, to_date):
	company = company or frappe.defaults.get_user_default("Company")
	end = getdate(to_date) if to_date else getdate(today())
	start = getdate(from_date) if from_date else add_days(end, -6)
	return {
		"company": company,
		"from_date": str(start),
		"to_date": str(end),
		"today": str(getdate(today())),
	}


def _employee_for_user():
	if not frappe.db.exists("DocType", "Employee"):
		return None
	return frappe.db.get_value("Employee", {"user_id": frappe.session.user}, "name")


def _values(filters):
	return {
		"company": filters.get("company") or "",
		"from_date": filters["from_date"],
		"to_date": filters["to_date"],
		"today": filters["today"],
	}


def _company_sql(filters, alias="wo"):
	if filters.get("company"):
		return f" AND {alias}.company = %(company)s"
	return ""


def _production(filters):
	values = _values(filters)
	company_sql = _company_sql(filters)
	row = frappe.db.sql(
		f"""
		SELECT
			IFNULL(SUM(wo.qty), 0) AS planned,
			IFNULL(SUM(wo.produced_qty), 0) AS produced
		FROM `tabWork Order` wo
		WHERE wo.docstatus = 1
			{company_sql}
			AND DATE(IFNULL(wo.planned_start_date, wo.creation))
				BETWEEN %(from_date)s AND %(to_date)s
		""",
		values,
		as_dict=True,
	)[0]
	planned = flt(row.planned)
	produced = flt(row.produced)
	pct = round(produced / planned * 100, 1) if planned else None

	overdue = frappe.db.sql(
		f"""
		SELECT wo.name, wo.production_item, wo.qty, wo.produced_qty,
			wo.status, wo.planned_end_date, wo.sales_order
		FROM `tabWork Order` wo
		WHERE wo.docstatus = 1
			{company_sql}
			AND wo.status NOT IN ('Completed', 'Stopped', 'Closed', 'Cancelled')
			AND wo.planned_end_date IS NOT NULL
			AND DATE(wo.planned_end_date) < %(today)s
		ORDER BY wo.planned_end_date ASC
		LIMIT {MAX_ROWS}
		""",
		values,
		as_dict=True,
	)
	overdue_count = cint(
		frappe.db.sql(
			f"""
			SELECT COUNT(*) FROM `tabWork Order` wo
			WHERE wo.docstatus = 1
				{company_sql}
				AND wo.status NOT IN ('Completed', 'Stopped', 'Closed', 'Cancelled')
				AND wo.planned_end_date IS NOT NULL
				AND DATE(wo.planned_end_date) < %(today)s
			""",
			values,
		)[0][0]
	)

	status_mix = frappe.db.sql(
		f"""
		SELECT wo.status AS label, COUNT(*) AS value
		FROM `tabWork Order` wo
		WHERE wo.docstatus = 1
			{company_sql}
			AND DATE(IFNULL(wo.planned_start_date, wo.creation))
				BETWEEN %(from_date)s AND %(to_date)s
		GROUP BY wo.status
		ORDER BY value DESC
		""",
		values,
		as_dict=True,
	)

	open_rows = frappe.db.sql(
		f"""
		SELECT wo.name, wo.production_item, wo.item_name, wo.qty, wo.produced_qty,
			wo.status, wo.planned_end_date
		FROM `tabWork Order` wo
		WHERE wo.docstatus = 1
			{company_sql}
			AND wo.status IN ('Not Started', 'In Process', 'Submitted')
		ORDER BY wo.planned_end_date IS NULL, wo.planned_end_date ASC
		LIMIT {MAX_ROWS}
		""",
		values,
		as_dict=True,
	)

	actions = []
	for wo in overdue:
		late = (getdate(today()) - getdate(wo.planned_end_date)).days
		actions.append(
			_action(
				"critical",
				wo.name,
				_("Overdue by {0} days").format(late),
				_("{0} · {1} of {2} produced").format(
					wo.production_item, _n(wo.produced_qty), _n(wo.qty)
				),
				["Form", "Work Order", wo.name],
			)
		)

	kpis = [
		_kpi(
			"achievement",
			_("Plan achieved"),
			pct,
			"%" if pct is not None else None,
			_("Planned {0} · produced {1}").format(_n(planned), _n(produced)),
			"success" if pct is None else "success" if pct >= 95 else "warning" if pct >= 80 else "danger",
			["List", "Work Order"],
		),
		_kpi(
			"overdue",
			_("Overdue work orders"),
			overdue_count,
			None,
			_("Past planned end date, still open"),
			"danger" if overdue_count else "success",
			["List", "Work Order"],
		),
	]
	return {
		"kpis": kpis,
		"actions": actions,
		"section": {
			"title": _("Production"),
			"status_mix": status_mix,
			"open": [_wo_row(r) for r in open_rows],
			"planned": planned,
			"produced": produced,
			"empty": _("No open work orders."),
		},
	}


def _materials(filters):
	values = _values(filters)
	company_sql = _company_sql(filters, "wo")
	rows = frappe.db.sql(
		f"""
		SELECT
			wo.name AS work_order,
			wo.production_item,
			woi.item_code,
			woi.item_name,
			woi.required_qty,
			woi.transferred_qty,
			IFNULL(bin.actual_qty, IFNULL(woi.available_qty_at_source_warehouse, 0)) AS available_qty
		FROM `tabWork Order` wo
		INNER JOIN `tabWork Order Item` woi ON woi.parent = wo.name
		LEFT JOIN `tabBin` bin
			ON bin.item_code = woi.item_code
			AND bin.warehouse = woi.source_warehouse
		WHERE wo.docstatus = 1
			{company_sql}
			AND wo.status NOT IN ('Completed', 'Stopped', 'Closed', 'Cancelled')
			AND IFNULL(woi.include_item_in_manufacturing, 1) = 1
			AND (
				IFNULL(bin.actual_qty, IFNULL(woi.available_qty_at_source_warehouse, 0))
				< (woi.required_qty - IFNULL(woi.transferred_qty, 0))
			)
			AND (woi.required_qty - IFNULL(woi.transferred_qty, 0)) > 0
		ORDER BY (woi.required_qty - IFNULL(woi.transferred_qty, 0) - IFNULL(bin.actual_qty, 0)) DESC
		LIMIT 24
		""",
		values,
		as_dict=True,
	)
	blocked = {}
	for row in rows:
		need = flt(row.required_qty) - flt(row.transferred_qty)
		short = max(need - flt(row.available_qty), 0)
		entry = blocked.setdefault(
			row.work_order,
			{
				"work_order": row.work_order,
				"production_item": row.production_item,
				"items": [],
			},
		)
		entry["items"].append(
			{
				"item_code": row.item_code,
				"item_name": row.item_name,
				"required": flt(row.required_qty),
				"available": flt(row.available_qty),
				"shortage": short,
			}
		)

	blocked_list = list(blocked.values())[:MAX_ROWS]
	count = len(blocked)
	actions = []
	for block in blocked_list[:5]:
		first = block["items"][0]
		actions.append(
			_action(
				"critical",
				block["work_order"],
				_("Cannot start — material short"),
				_("{0} short on {1}").format(_n(first["shortage"]), first["item_code"]),
				["Form", "Work Order", block["work_order"]],
			)
		)

	report_route = (
		["query-report", "Work Order Stock Report"]
		if frappe.db.exists("Report", "Work Order Stock Report")
		else ["List", "Work Order"]
	)
	return {
		"kpis": [
			_kpi(
				"shortages",
				_("Work orders short of material"),
				count,
				None,
				_("Open orders that cannot fully issue stock"),
				"danger" if count else "success",
				report_route,
			)
		],
		"actions": actions,
		"section": {
			"title": _("Material readiness"),
			"rows": blocked_list,
			"empty": _("All open work orders have material available."),
		},
	}


def _floor(filters, caps):
	values = _values(filters)
	kpis = []
	actions = []
	section = {"title": _("Shop floor"), "job_cards": [], "workstations": [], "downtime": []}

	if caps["job_card"]:
		job_filters = {
			"docstatus": ["<", 2],
			"status": ["in", OPEN_JOB_STATUSES],
		}
		if filters.get("company"):
			job_filters["company"] = filters["company"]
		if caps["persona"] == "operator" and caps.get("employee"):
			parents = frappe.get_all(
				"Job Card Time Log",
				filters={"employee": caps["employee"]},
				pluck="parent",
			)
			if parents:
				job_filters["name"] = ["in", parents]
			else:
				job_filters["owner"] = frappe.session.user

		jobs = frappe.get_list(
			"Job Card",
			filters=job_filters,
			fields=[
				"name",
				"production_item",
				"operation",
				"workstation",
				"status",
				"for_quantity",
				"total_completed_qty",
				"work_order",
			],
			order_by="modified desc",
			limit_page_length=MAX_ROWS,
		)
		section["job_cards"] = jobs
		on_hold = [j for j in jobs if j.status == "On Hold"]
		count_filters = {"docstatus": ["<", 2], "status": ["in", OPEN_JOB_STATUSES]}
		if filters.get("company"):
			count_filters["company"] = filters["company"]
		ongoing = cint(frappe.db.count("Job Card", count_filters))
		kpis.append(
			_kpi(
				"job_cards",
				_("Ongoing job cards") if caps["persona"] != "operator" else _("Your open jobs"),
				len(jobs) if caps["persona"] == "operator" else ongoing,
				None,
				_("Not completed"),
				"warning" if jobs else "success",
				["List", "Job Card"],
			)
		)
		for job in on_hold:
			actions.append(
				_action(
					"warning",
					job.name,
					_("Job card on hold"),
					_("{0} · {1}").format(job.operation or job.production_item, job.workstation or ""),
					["Form", "Job Card", job.name],
				)
			)

	if caps["workstation"]:
		stations = frappe.get_list(
			"Workstation",
			filters={"status": ["in", ["Problem", "Maintenance", "Off"]]},
			fields=["name", "status", "plant_floor", "workstation_type"],
			limit_page_length=MAX_ROWS,
		)
		section["workstations"] = stations
		for station in stations:
			severity = "critical" if station.status in ("Problem", "Maintenance") else "warning"
			actions.append(
				_action(
					severity,
					station.name,
					_("Workstation {0}").format(station.status.lower()),
					station.plant_floor or station.workstation_type or station.name,
					["Form", "Workstation", station.name],
				)
			)

	if caps["downtime"]:
		minutes = flt(
			frappe.db.sql(
				"""
				SELECT IFNULL(SUM(downtime), 0)
				FROM `tabDowntime Entry`
				WHERE DATE(from_time) = %(today)s
				""",
				values,
			)[0][0]
		)
		by_reason = frappe.db.sql(
			"""
			SELECT IFNULL(stop_reason, 'Other') AS label, IFNULL(SUM(downtime), 0) AS value
			FROM `tabDowntime Entry`
			WHERE DATE(from_time) BETWEEN %(from_date)s AND %(to_date)s
			GROUP BY stop_reason
			ORDER BY value DESC
			LIMIT 6
			""",
			values,
			as_dict=True,
		)
		section["downtime"] = by_reason
		kpis.append(
			_kpi(
				"downtime",
				_("Downtime today"),
				round(minutes, 0),
				_("min"),
				_("Logged machine stoppages"),
				"danger" if minutes else "success",
				["List", "Downtime Entry"],
			)
		)
		if minutes:
			top_reason = by_reason[0]["label"] if by_reason else _("See downtime entries")
			actions.append(
				_action(
					"critical",
					"downtime",
					_("{0} min downtime today").format(_n(minutes)),
					top_reason,
					["List", "Downtime Entry"],
				)
			)

	section["empty"] = _("Floor is clear.")
	return {"kpis": kpis, "actions": actions, "section": section}


def _quality(filters):
	values = _values(filters)
	company_sql = " AND company = %(company)s" if filters.get("company") else ""
	# report_date exists on Quality Inspection; fall back to creation in SQL
	has_report_date = frappe.db.has_column("Quality Inspection", "report_date")
	date_expr = "IFNULL(report_date, creation)" if has_report_date else "creation"
	row = frappe.db.sql(
		f"""
		SELECT
			SUM(CASE WHEN status = 'Rejected' THEN 1 ELSE 0 END) AS rejected,
			SUM(CASE WHEN status = 'Accepted' THEN 1 ELSE 0 END) AS accepted,
			COUNT(*) AS total
		FROM `tabQuality Inspection`
		WHERE docstatus = 1
			{company_sql}
			AND DATE({date_expr}) BETWEEN %(from_date)s AND %(to_date)s
		""",
		values,
		as_dict=True,
	)[0]
	total = cint(row.total)
	rejected = cint(row.rejected)
	pct = round(rejected / total * 100, 1) if total else 0
	qi_filters = {"docstatus": 1, "status": "Rejected"}
	if filters.get("company"):
		qi_filters["company"] = filters["company"]
	today_rejects = frappe.get_list(
		"Quality Inspection",
		filters=qi_filters,
		fields=["name", "item_code", "inspection_type", "reference_type", "reference_name"],
		order_by="modified desc",
		limit_page_length=MAX_ROWS,
	)
	actions = [
		_action(
			"warning",
			qi.name,
			_("Inspection rejected"),
			_("{0} · {1}").format(qi.item_code, qi.inspection_type or qi.reference_type or ""),
			["Form", "Quality Inspection", qi.name],
		)
		for qi in today_rejects[:5]
	]
	return {
		"kpis": [
			_kpi(
				"rejection",
				_("Rejection rate"),
				pct,
				"%",
				_("{0} rejected of {1} inspections").format(rejected, total),
				"danger" if pct >= 5 else "warning" if pct else "success",
				["List", "Quality Inspection"],
			)
		],
		"actions": actions,
		"section": {
			"title": _("Quality"),
			"rejected": rejected,
			"accepted": cint(row.accepted),
			"total": total,
			"rows": today_rejects,
			"empty": _("No rejected inspections in this period."),
		},
	}


def _delivery(filters):
	horizon = add_days(getdate(today()), 3)
	so_filters = {
		"docstatus": 1,
		"status": ["not in", ["Closed", "Completed", "Cancelled"]],
		"delivery_date": ["<=", horizon],
		"per_delivered": ["<", 99.99],
	}
	if filters.get("company"):
		so_filters["company"] = filters["company"]
	orders = frappe.get_list(
		"Sales Order",
		filters=so_filters,
		fields=["name", "customer", "delivery_date", "per_delivered", "grand_total"],
		order_by="delivery_date asc",
		limit_page_length=MAX_ROWS,
	)
	wo_by_so = {}
	if orders and _can_read("Work Order"):
		wos = frappe.get_list(
			"Work Order",
			filters={"sales_order": ["in", [o.name for o in orders]], "docstatus": 1},
			fields=["name", "sales_order", "qty", "produced_qty", "status"],
		)
		for wo in wos:
			wo_by_so.setdefault(wo.sales_order, []).append(wo)

	rows = []
	at_risk = 0
	actions = []
	for order in orders:
		linked = wo_by_so.get(order.name, [])
		produced = sum(flt(w.produced_qty) for w in linked)
		planned = sum(flt(w.qty) for w in linked) or None
		due = getdate(order.delivery_date)
		overdue = due < getdate(today())
		risk = "critical" if overdue or flt(order.per_delivered) < 50 else "warning"
		at_risk += 1
		rows.append(
			{
				"name": order.name,
				"customer": order.customer,
				"delivery_date": str(order.delivery_date),
				"per_delivered": flt(order.per_delivered),
				"produced": produced,
				"planned": planned,
				"risk": risk,
			}
		)
		if overdue or flt(order.per_delivered) < 80:
			actions.append(
				_action(
					"critical" if overdue else "warning",
					order.name,
					_("Delivery at risk") if not overdue else _("Delivery overdue"),
					_("{0} · {1}% delivered").format(order.customer, _n(order.per_delivered)),
					["Form", "Sales Order", order.name],
				)
			)
	return {
		"kpis": [
			_kpi(
				"at_risk",
				_("Orders due in 3 days"),
				len(orders),
				None,
				_("Not fully delivered"),
				"danger" if at_risk else "success",
				["List", "Sales Order"],
			)
		],
		"actions": actions,
		"section": {
			"title": _("Delivery risk"),
			"rows": rows,
			"empty": _("No sales orders due in the next 3 days."),
		},
	}


def _period_days(filters):
	days = []
	day = getdate(filters["from_date"])
	end = getdate(filters["to_date"])
	while day <= end and len(days) < 31:
		days.append(day)
		day = add_days(day, 1)
	return days


def _fill_series(days, by_day, *keys):
	out = {key: [] for key in keys}
	for day in days:
		row = by_day.get(str(day), {})
		for key in keys:
			out[key].append(flt(row.get(key)))
	return out


def _charts(filters, caps):
	days = _period_days(filters)
	labels = [formatdate(day, "dd MMM") for day in days]
	charts = {}
	values = _values(filters)

	if caps.get("work_order"):
		rows = frappe.db.sql(
			f"""
			SELECT
				DATE(IFNULL(wo.planned_start_date, wo.creation)) AS day,
				wo.status,
				COUNT(*) AS n,
				IFNULL(SUM(wo.produced_qty), 0) AS produced
			FROM `tabWork Order` wo
			WHERE wo.docstatus = 1
				{_company_sql(filters)}
				AND DATE(IFNULL(wo.planned_start_date, wo.creation))
					BETWEEN %(from_date)s AND %(to_date)s
			GROUP BY day, wo.status
			""",
			values,
			as_dict=True,
		)
		mix = {}
		produced_by_day = {}
		for row in rows:
			key = str(getdate(row.day))
			bucket = mix.setdefault(key, {})
			bucket[row.status] = cint(row.n)
			produced_by_day[key] = produced_by_day.get(key, 0) + flt(row.produced)
		completed, in_process, not_started = [], [], []
		produced = []
		for day in days:
			key = str(day)
			bucket = mix.get(key, {})
			completed.append(cint(bucket.get("Completed")))
			in_process.append(cint(bucket.get("In Process")))
			not_started.append(cint(bucket.get("Not Started")) + cint(bucket.get("Submitted")))
			produced.append(flt(produced_by_day.get(key)))
		charts["production"] = {
			"title": _("Work orders"),
			"subtitle": _("Status by planned start"),
			"type": "bar",
			"stacked": True,
			"labels": labels,
			"datasets": [
				{"name": _("Completed"), "values": completed},
				{"name": _("In Process"), "values": in_process},
				{"name": _("Not Started"), "values": not_started},
			],
			"colors": ["#2f6b4f", "#c4892a", "#3a5f8a"],
			"spark": produced,
		}

	if caps.get("quality"):
		has_report_date = frappe.db.has_column("Quality Inspection", "report_date")
		date_expr = "IFNULL(report_date, creation)" if has_report_date else "creation"
		company_sql = " AND company = %(company)s" if filters.get("company") else ""
		rows = frappe.db.sql(
			f"""
			SELECT
				DATE({date_expr}) AS day,
				SUM(CASE WHEN status = 'Accepted' THEN 1 ELSE 0 END) AS accepted,
				SUM(CASE WHEN status = 'Rejected' THEN 1 ELSE 0 END) AS rejected
			FROM `tabQuality Inspection`
			WHERE docstatus = 1
				{company_sql}
				AND DATE({date_expr}) BETWEEN %(from_date)s AND %(to_date)s
			GROUP BY day
			""",
			values,
			as_dict=True,
		)
		by_day = {str(getdate(row.day)): row for row in rows}
		series = _fill_series(days, by_day, "accepted", "rejected")
		charts["quality"] = {
			"title": _("Quality inspections"),
			"subtitle": _("Accepted vs rejected"),
			"type": "line",
			"area": True,
			"labels": labels,
			"datasets": [
				{"name": _("Accepted"), "values": series["accepted"]},
				{"name": _("Rejected"), "values": series["rejected"]},
			],
			"colors": ["#2f6b4f", "#b5473a"],
			"spark": [a + r for a, r in zip(series["accepted"], series["rejected"])],
		}

	if caps.get("downtime"):
		rows = frappe.db.sql(
			"""
			SELECT DATE(from_time) AS day, IFNULL(SUM(downtime), 0) AS mins
			FROM `tabDowntime Entry`
			WHERE DATE(from_time) BETWEEN %(from_date)s AND %(to_date)s
			GROUP BY day
			""",
			values,
			as_dict=True,
		)
		by_day = {str(getdate(row.day)): {"mins": row.mins} for row in rows}
		charts["downtime_spark"] = _fill_series(days, by_day, "mins")["mins"]

	return charts


def _kpi_map(kpis):
	return {row["key"]: row for row in kpis}


def _summary_tiles(kpis, sections, charts):
	by_key = _kpi_map(kpis)
	production = sections.get("production") or {}
	quality = sections.get("quality") or {}
	tiles = []
	if by_key.get("achievement") or by_key.get("overdue"):
		ach = by_key.get("achievement") or {}
		overdue = by_key.get("overdue") or {}
		tiles.append(
			{
				"key": "production",
				"title": _("Production"),
				"tone": "primary",
				"delta": ach.get("display") or "—",
				"delta_suffix": ach.get("suffix") or "",
				"delta_hint": _("Plan this week"),
				"metrics": [
					{"label": _("Produced"), "value": _n(production.get("produced"))},
					{"label": _("Planned"), "value": _n(production.get("planned"))},
					{"label": _("Overdue"), "value": overdue.get("display") or "0"},
				],
				"spark": (charts.get("production") or {}).get("spark") or [],
				"route": ["List", "Work Order"],
			}
		)
	if by_key.get("downtime") or by_key.get("shortages") or by_key.get("job_cards"):
		down = by_key.get("downtime") or {}
		short = by_key.get("shortages") or {}
		jobs = by_key.get("job_cards") or {}
		tiles.append(
			{
				"key": "floor",
				"title": _("Shop floor"),
				"tone": "accent",
				"delta": down.get("display") or "0",
				"delta_suffix": down.get("suffix") or _("min"),
				"delta_hint": _("Downtime today"),
				"metrics": [
					{"label": _("Short WOs"), "value": short.get("display") or "0"},
					{"label": _("Job cards"), "value": jobs.get("display") or "0"},
					{"label": _("Stops"), "value": down.get("display") or "0"},
				],
				"spark": charts.get("downtime_spark") or [],
				"route": ["List", "Downtime Entry"],
			}
		)
	if by_key.get("rejection") or by_key.get("at_risk"):
		rej = by_key.get("rejection") or {}
		risk = by_key.get("at_risk") or {}
		tiles.append(
			{
				"key": "quality",
				"title": _("Quality & delivery"),
				"tone": "success",
				"delta": rej.get("display") or "0",
				"delta_suffix": rej.get("suffix") or "%",
				"delta_hint": _("Rejection rate"),
				"metrics": [
					{"label": _("Accepted"), "value": _n(quality.get("accepted"))},
					{"label": _("Rejected"), "value": _n(quality.get("rejected"))},
					{"label": _("Due 3 days"), "value": risk.get("display") or "0"},
				],
				"spark": (charts.get("quality") or {}).get("spark") or [],
				"route": ["List", "Quality Inspection"],
			}
		)
	return tiles


def _quick_actions(caps):
	actions = []
	if caps["work_order"] and (caps["is_manager"] or caps["is_user"]):
		actions.append({"label": _("New Work Order"), "route": ["Form", "Work Order", "new"]})
	if caps["production_plan"] and caps["is_manager"]:
		actions.append({"label": _("Production Plan"), "route": ["List", "Production Plan"]})
	if frappe.db.exists("Page", "visual-plant-floor"):
		actions.append({"label": _("Plant Floor"), "route": ["visual-plant-floor"]})
	if caps["job_card"]:
		actions.append({"label": _("Job Cards"), "route": ["List", "Job Card"]})
	if caps["work_order"]:
		actions.append({"label": _("Work Orders"), "route": ["List", "Work Order"]})
	return actions[:5]


def _kpi(key, label, value, suffix, hint, tone, route):
	display = "—" if value is None else _n(value)
	return {
		"key": key,
		"label": label,
		"value": value,
		"display": display,
		"suffix": suffix or "",
		"hint": hint,
		"tone": tone,
		"route": route,
	}


def _action(severity, key, title, summary, route):
	return {
		"severity": severity,
		"key": key,
		"title": title,
		"summary": summary,
		"route": route,
	}


def _sort_actions(actions):
	rank = {"critical": 0, "warning": 1, "info": 2}
	return sorted(actions, key=lambda a: (rank.get(a["severity"], 9), a["title"]))


def _wo_row(row):
	qty = flt(row.qty) or 0
	produced = flt(row.produced_qty)
	return {
		"name": row.name,
		"item": row.production_item,
		"item_name": row.item_name,
		"status": row.status,
		"qty": qty,
		"produced": produced,
		"pct": round(produced / qty * 100) if qty else 0,
		"planned_end": str(row.planned_end_date) if row.planned_end_date else None,
	}


def _n(value):
	if value is None:
		return "—"
	number = flt(value)
	if number == int(number):
		return f"{int(number):,}"
	return f"{number:.1f}"
