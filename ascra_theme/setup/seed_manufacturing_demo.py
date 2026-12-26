"""Idempotent manufacturing + stock + accounts demo data for client presentations.

Run:
	bench --site astro.com execute ascra_theme.setup.seed_manufacturing_demo.execute
"""

from __future__ import annotations

import frappe
from frappe.utils import add_days, add_to_date, flt, now_datetime, today

from erpnext.manufacturing.doctype.work_order.work_order import make_stock_entry as wo_stock_entry
from erpnext.stock.doctype.stock_entry.stock_entry_utils import make_stock_entry as simple_stock_entry

COMPANY = "Ascra Technologies"
CURRENCY = "INR"
STORES = "Stores - AT"
WIP = "Work In Progress - AT"
FG = "Finished Goods - AT"
SCRAP = "Scrap - AT"
COST_CENTER = "Main - AT"

FG_ITEM = "AP-200"
RM_HOUSING = "AP-HOUSING"
RM_MOTOR = "AP-MOTOR"
RM_SEAL = "AP-SEAL"
SCRAP_ITEM = "AP-SCRAP"

CUSTOMER_A = "Meridian Industrial Pvt Ltd"
CUSTOMER_B = "Harbor Utilities Ltd"
SUPPLIER_CAST = "Deccan Castings"
SUPPLIER_MOTOR = "Volt Motor Works"
PROJECT = "AP-200 Pump Line"
ROUTING = "AP-200 Standard Route"
FLOOR = "Main Assembly Floor"

HSN_BY_ITEM = {
	FG_ITEM: "84137010",
	RM_HOUSING: "73259910",
	RM_MOTOR: "85015210",
	RM_SEAL: "84842000",
	SCRAP_ITEM: "72044900",
}


def _hsn_code(item_code):
	code = HSN_BY_ITEM.get(item_code)
	if not code or not frappe.db.exists("DocType", "GST HSN Code"):
		return None
	if not frappe.db.exists("GST HSN Code", code):
		frappe.get_doc({"doctype": "GST HSN Code", "hsn_code": code, "description": item_code}).insert(
			ignore_permissions=True
		)
	return code


def ensure_company():
	"""Create Ascra Technologies if missing (fresh sites / UAT)."""
	if frappe.db.exists("Company", COMPANY):
		return
	frappe.get_doc(
		{
			"doctype": "Company",
			"company_name": COMPANY,
			"abbr": "AT",
			"default_currency": CURRENCY,
			"country": "India",
			"create_chart_of_accounts_based_on": "Standard Template",
			"chart_of_accounts": "Standard",
			"domain": "Manufacturing",
		}
	).insert(ignore_permissions=True)


def execute():
	frappe.set_user("Administrator")
	log = []
	for label, fn in (
		("company", ensure_company),
		("warehouses", _warehouses),
		("settings", _settings),
		("parties", _parties),
		("employees", _employees),
		("items", _items),
		("prices", _prices),
		("shop_floor", _shop_floor),
		("bom", _bom),
		("opening_stock", _opening_stock),
		("selling", _selling),
		("buying", _buying),
		("work_orders", _work_orders),
		("quality_and_downtime", _quality_and_downtime),
	):
		try:
			fn()
			frappe.db.commit()
			log.append({"step": label, "ok": True})
		except Exception:
			frappe.db.rollback()
			trace = frappe.get_traceback()
			frappe.log_error(trace, f"Manufacturing demo seed: {label}")
			log.append({"step": label, "ok": False, "error": trace[-2000:]})
	summary = None
	try:
		summary = _summary()
	except Exception:
		summary = {"error": frappe.get_traceback()[-1500:]}
	return {"log": log, "summary": summary}


def _income_account():
	return (
		frappe.db.get_value(
			"Account",
			{"account_type": "Income Account", "company": COMPANY, "is_group": 0, "disabled": 0},
			"name",
		)
		or frappe.db.get_value("Account", {"name": f"Sales - AT"})
	)


def _cogs_account():
	return (
		frappe.db.get_value("Account", {"name": f"Cost of Goods Sold - AT"})
		or frappe.db.get_value(
			"Account",
			{"account_type": "Cost of Goods Sold", "company": COMPANY, "is_group": 0},
			"name",
		)
	)


def _settings():
	ms = frappe.get_single("Manufacturing Settings")
	ms.update(
		{
			"default_wip_warehouse": WIP,
			"default_fg_warehouse": FG,
			"default_scrap_warehouse": SCRAP,
			"backflush_raw_materials_based_on": "Material Transferred for Manufacture",
			"overproduction_percentage_for_work_order": 0,
			"overproduction_percentage_for_sales_order": 0,
			"disable_capacity_planning": 1,
			"update_bom_costs_automatically": 1,
		}
	)
	ms.save(ignore_permissions=True)

	ss = frappe.get_single("Stock Settings")
	ss.default_warehouse = STORES
	ss.stock_uom = "Nos"
	ss.allow_negative_stock = 0
	ss.auto_insert_price_list_rate_if_missing = 1
	ss.save(ignore_permissions=True)

	frappe.db.set_single_value("Global Defaults", "default_company", COMPANY)
	frappe.db.set_default("company", COMPANY)


def _warehouses():
	if frappe.db.exists("Warehouse", SCRAP):
		return
	parent = "All Warehouses - AT"
	doc = frappe.get_doc(
		{
			"doctype": "Warehouse",
			"warehouse_name": "Scrap",
			"company": COMPANY,
			"parent_warehouse": parent if frappe.db.exists("Warehouse", parent) else None,
			"is_group": 0,
			"account": "Stock In Hand - AT" if frappe.db.exists("Account", "Stock In Hand - AT") else None,
		}
	)
	doc.insert(ignore_permissions=True)


def _ensure(doctype, name, values):
	if frappe.db.exists(doctype, name):
		return frappe.get_doc(doctype, name)
	doc = frappe.get_doc({"doctype": doctype, "name": name, **values})
	doc.insert(ignore_permissions=True)
	return doc


def _link_address(link_doctype, link_name, line, city="Pune"):
	if frappe.db.exists(
		"Dynamic Link",
		{"link_doctype": link_doctype, "link_name": link_name, "parenttype": "Address"},
	):
		return
	addr = frappe.get_doc(
		{
			"doctype": "Address",
			"address_title": link_name,
			"address_type": "Billing",
			"address_line1": line,
			"city": city,
			"state": "Maharashtra",
			"country": "India",
			"pincode": "411001",
			"is_primary_address": 1,
			"is_shipping_address": 1,
			"links": [{"link_doctype": link_doctype, "link_name": link_name}],
		}
	)
	addr.insert(ignore_permissions=True)


def _parties():
	cust_a = _ensure(
		"Customer",
		CUSTOMER_A,
		{
			"customer_name": CUSTOMER_A,
			"customer_type": "Company",
			"customer_group": "Commercial" if frappe.db.exists("Customer Group", "Commercial") else "All Customer Groups",
			"territory": "India" if frappe.db.exists("Territory", "India") else "All Territories",
			"default_currency": CURRENCY,
			"gst_category": "Unregistered",
		},
	)
	cust_b = _ensure(
		"Customer",
		CUSTOMER_B,
		{
			"customer_name": CUSTOMER_B,
			"customer_type": "Company",
			"customer_group": "Commercial" if frappe.db.exists("Customer Group", "Commercial") else "All Customer Groups",
			"territory": "India" if frappe.db.exists("Territory", "India") else "All Territories",
			"default_currency": CURRENCY,
			"gst_category": "Unregistered",
		},
	)
	sg = frappe.db.get_value("Supplier Group", {"is_group": 0}) or "All Supplier Groups"
	cast = _ensure(
		"Supplier",
		SUPPLIER_CAST,
		{
			"supplier_name": SUPPLIER_CAST,
			"supplier_group": sg,
			"supplier_type": "Company",
			"country": "India",
			"default_currency": CURRENCY,
			"gst_category": "Unregistered",
		},
	)
	motor = _ensure(
		"Supplier",
		SUPPLIER_MOTOR,
		{
			"supplier_name": SUPPLIER_MOTOR,
			"supplier_group": sg,
			"supplier_type": "Company",
			"country": "India",
			"default_currency": CURRENCY,
			"gst_category": "Unregistered",
		},
	)
	_link_address("Customer", cust_a.name, "14 Industrial Estate, Chakan")
	_link_address("Customer", cust_b.name, "88 Harbour Road, Nhava")
	_link_address("Supplier", cast.name, "22 Foundry Road, Kolhapur", "Kolhapur")
	_link_address("Supplier", motor.name, "7 Motor Complex, Bhosari")

	if frappe.db.exists("DocType", "Project") and not frappe.db.exists(
		"Project", {"project_name": PROJECT}
	):
		frappe.get_doc(
			{
				"doctype": "Project",
				"project_name": PROJECT,
				"company": COMPANY,
				"status": "Open",
				"expected_start_date": add_days(today(), -20),
				"expected_end_date": add_days(today(), 30),
				"priority": "High",
				"notes": "Client demo: AP-200 industrial pump line.",
			}
		).insert(ignore_permissions=True)


def _employees():
	if frappe.db.exists("DocType", "Designation"):
		for name in ("Machine Operator", "Quality Inspector"):
			if not frappe.db.exists("Designation", name):
				frappe.get_doc({"doctype": "Designation", "designation_name": name}).insert(
					ignore_permissions=True
				)

	series = "HR-EMP-"
	field = frappe.get_meta("Employee").get_field("naming_series")
	if field and field.options:
		series = field.options.split("\n")[0]

	for first, last, gender, emp_no, designation in (
		("Rajesh", "Kulkarni", "Male", "EMP-1001", "Machine Operator"),
		("Priya", "Menon", "Female", "EMP-1002", "Quality Inspector"),
	):
		if frappe.db.exists("Employee", {"employee_number": emp_no}) or frappe.db.exists(
			"Employee", {"first_name": first, "last_name": last}
		):
			continue
		frappe.get_doc(
			{
				"doctype": "Employee",
				"naming_series": series,
				"first_name": first,
				"last_name": last,
				"gender": gender,
				"date_of_birth": "1992-04-12",
				"date_of_joining": "2021-06-01",
				"company": COMPANY,
				"status": "Active",
				"employee_number": emp_no,
				"designation": designation,
				"cell_number": "9876500101",
				"personal_email": f"{first.lower()}.{last.lower()}@ascratech.example",
			}
		).insert(ignore_permissions=True)


def _item(code, name, group, **extra):
	if frappe.db.exists("Item", code):
		return frappe.get_doc("Item", code)
	defaults = extra.pop("defaults", {})
	income = _income_account()
	cogs = _cogs_account()
	doc = frappe.get_doc(
		{
			"doctype": "Item",
			"item_code": code,
			"item_name": name,
			"item_group": group if frappe.db.exists("Item Group", group) else "All Item Groups",
			"stock_uom": "Nos",
			"is_stock_item": 1,
			"include_item_in_manufacturing": 1,
			"description": name,
			"country_of_origin": "India",
			"is_purchase_item": extra.get("is_purchase_item", 1),
			"is_sales_item": extra.get("is_sales_item", 0),
			"valuation_rate": extra.get("valuation_rate", 0),
			"standard_rate": extra.get("standard_rate", 0),
			"item_defaults": [
				{
					"company": COMPANY,
					"default_warehouse": defaults.get("warehouse", STORES),
					"buying_cost_center": COST_CENTER,
					"selling_cost_center": COST_CENTER,
					"expense_account": cogs,
					"income_account": income,
				}
			],
		}
	)
	skip = {"defaults", "is_purchase_item", "is_sales_item", "valuation_rate", "standard_rate"}
	doc.update({k: v for k, v in extra.items() if k not in skip})
	# re-apply the extra flags that were also in the constructor
	for key in ("is_purchase_item", "is_sales_item", "valuation_rate", "standard_rate"):
		if key in extra:
			doc.set(key, extra[key])
	hsn = _hsn_code(code)
	if hsn:
		doc.gst_hsn_code = hsn
	doc.insert(ignore_permissions=True)
	return doc


def _items():
	_item(
		FG_ITEM,
		"AP-200 Industrial Process Pump",
		"Products",
		is_purchase_item=0,
		is_sales_item=1,
		valuation_rate=28500,
		standard_rate=45000,
		default_material_request_type="Manufacture",
		defaults={"warehouse": FG},
	)
	_item(RM_HOUSING, "Cast Iron Pump Housing", "Raw Material", valuation_rate=4200, standard_rate=4200)
	_item(RM_MOTOR, "Electric Motor 2HP IE2", "Raw Material", valuation_rate=9800, standard_rate=9800)
	_item(RM_SEAL, "Mechanical Seal Kit", "Raw Material", valuation_rate=1600, standard_rate=1600)
	scrap = _item(
		SCRAP_ITEM,
		"Aluminum Turnings",
		"Raw Material",
		valuation_rate=40,
		standard_rate=40,
		is_sales_item=0,
		defaults={"warehouse": SCRAP},
	)
	if scrap.stock_uom != "Kg" and frappe.db.exists("UOM", "Kg"):
		if not frappe.db.exists("Bin", {"item_code": SCRAP_ITEM, "actual_qty": [">", 0]}):
			scrap.stock_uom = "Kg"
			scrap.save(ignore_permissions=True)


def _prices():
	for item, rate, plist in (
		(FG_ITEM, 45000, "Standard Selling"),
		(RM_HOUSING, 4200, "Standard Buying"),
		(RM_MOTOR, 9800, "Standard Buying"),
		(RM_SEAL, 1600, "Standard Buying"),
	):
		if not frappe.db.exists("Price List", plist):
			continue
		if frappe.db.exists("Item Price", {"item_code": item, "price_list": plist}):
			continue
		frappe.get_doc(
			{
				"doctype": "Item Price",
				"item_code": item,
				"price_list": plist,
				"price_list_rate": rate,
				"currency": CURRENCY,
			}
		).insert(ignore_permissions=True)


def _shop_floor():
	_ensure(
		"Plant Floor",
		FLOOR,
		{"floor_name": FLOOR, "company": COMPANY, "warehouse": WIP},
	)
	wtype = _ensure("Workstation Type", "CNC Cell", {"workstation_type": "CNC Cell"})
	for name, status, capacity in (
		("CNC-01", "Production", 2),
		("CNC-04", "Problem", 1),
		("PRESS-02", "Idle", 1),
	):
		if frappe.db.exists("Workstation", name):
			ws = frappe.get_doc("Workstation", name)
			if name == "CNC-04" and ws.status != "Problem":
				ws.status = "Problem"
				ws.save(ignore_permissions=True)
			continue
		ws = frappe.get_doc(
			{
				"doctype": "Workstation",
				"workstation_name": name,
				"workstation_type": wtype.name,
				"plant_floor": FLOOR,
				"production_capacity": capacity,
				"warehouse": WIP,
				"status": status,
				"hour_rate_electricity": 80,
				"hour_rate_consumable": 40,
				"hour_rate_rent": 120,
				"hour_rate_labour": 260,
				"description": f"{name} on the main assembly floor",
				"working_hours": [{"start_time": "08:00:00", "end_time": "17:00:00", "enabled": 1}],
			}
		)
		ws.insert(ignore_permissions=True)

	for name, ws, desc in (
		("Machine Housing", "CNC-01", "CNC machining of the pump housing"),
		("Fit Motor", "PRESS-02", "Mount and align the 2HP motor"),
		("Final Test", "PRESS-02", "Pressure and leak test"),
	):
		if frappe.db.exists("Operation", name):
			continue
		frappe.get_doc(
			{
				"doctype": "Operation",
				"name": name,
				"workstation": ws,
				"description": desc,
			}
		).insert(ignore_permissions=True)

	if not frappe.db.exists("Routing", ROUTING):
		rt = frappe.get_doc({"doctype": "Routing", "routing_name": ROUTING})
		for op, ws, mins in (
			("Machine Housing", "CNC-01", 90),
			("Fit Motor", "PRESS-02", 45),
			("Final Test", "PRESS-02", 30),
		):
			rt.append(
				"operations",
				{
					"operation": op,
					"workstation": ws,
					"time_in_mins": mins,
					"hour_rate": 500,
					"batch_size": 1,
					"sequence_id": None,
				},
			)
		rt.insert(ignore_permissions=True)


def _project_name():
	return frappe.db.get_value("Project", {"project_name": PROJECT})


def _bom():
	existing = frappe.db.get_value("BOM", {"item": FG_ITEM, "is_default": 1, "docstatus": 1})
	if existing:
		return
	bom = frappe.get_doc(
		{
			"doctype": "BOM",
			"item": FG_ITEM,
			"company": COMPANY,
			"quantity": 1,
			"is_active": 1,
			"is_default": 1,
			"currency": CURRENCY,
			"rm_cost_as_per": "Valuation Rate",
			"with_operations": 1,
			"routing": ROUTING,
			"transfer_material_against": "Work Order",
			"inspection_required": 0,
		}
	)
	for code, qty in ((RM_HOUSING, 1), (RM_MOTOR, 1), (RM_SEAL, 1)):
		item = frappe.get_doc("Item", code)
		bom.append(
			"items",
			{
				"item_code": code,
				"qty": qty,
				"uom": item.stock_uom,
				"stock_uom": item.stock_uom,
				"rate": item.valuation_rate,
				"source_warehouse": STORES,
				"include_item_in_manufacturing": 1,
			},
		)
	scrap_uom = frappe.db.get_value("Item", SCRAP_ITEM, "stock_uom") or "Nos"
	scrap_qty = 0.25 if scrap_uom != "Nos" else 1
	bom.append(
		"scrap_items",
		{
			"item_code": SCRAP_ITEM,
			"stock_qty": scrap_qty,
			"rate": 40,
			"stock_uom": scrap_uom,
		},
	)
	bom.insert(ignore_permissions=True)
	bom.get_routing()
	bom.save(ignore_permissions=True)
	bom.submit()


def _opening_stock():
	# 18 motors: 6 consumed by completed WO, 4 by overdue WO, 5 transferred to running WO → 3 left.
	# Short WO of 20 cannot start.
	receipts = (
		(RM_HOUSING, 80, 4200),
		(RM_SEAL, 80, 1600),
		(RM_MOTOR, 18, 9800),
	)
	for item, qty, rate in receipts:
		bin_qty = flt(frappe.db.get_value("Bin", {"item_code": item, "warehouse": STORES}, "actual_qty"))
		if bin_qty >= qty:
			continue
		simple_stock_entry(
			item_code=item,
			qty=qty - bin_qty,
			to_warehouse=STORES,
			company=COMPANY,
			rate=rate,
			purpose="Material Receipt",
			posting_date=add_days(today(), -18),
		)


def _selling():
	selling_pl = "Standard Selling" if frappe.db.exists("Price List", "Standard Selling") else None
	if not frappe.db.exists("Sales Order", {"customer": CUSTOMER_A, "po_no": "MI-4508"}):
		so1 = frappe.get_doc(
			{
				"doctype": "Sales Order",
				"customer": CUSTOMER_A,
				"company": COMPANY,
				"transaction_date": today(),
				"delivery_date": add_days(today(), 1),
				"order_type": "Sales",
				"currency": CURRENCY,
				"po_no": "MI-4508",
				"po_date": add_days(today(), -4),
				"selling_price_list": selling_pl,
				"set_warehouse": FG,
				"project": PROJECT if frappe.db.exists("Project", PROJECT) else None,
				"items": [
					{
						"item_code": FG_ITEM,
						"qty": 10,
						"rate": 45000,
						"delivery_date": add_days(today(), 1),
						"warehouse": FG,
					}
				],
			}
		)
		so1.insert(ignore_permissions=True)
		so1.submit()

	if not frappe.db.exists("Sales Order", {"customer": CUSTOMER_B, "po_no": "HU-8821"}):
		so2 = frappe.get_doc(
			{
				"doctype": "Sales Order",
				"customer": CUSTOMER_B,
				"company": COMPANY,
				"transaction_date": add_days(today(), -2),
				"delivery_date": add_days(today(), 2),
				"order_type": "Sales",
				"currency": CURRENCY,
				"po_no": "HU-8821",
				"selling_price_list": selling_pl,
				"set_warehouse": FG,
				"project": PROJECT if frappe.db.exists("Project", PROJECT) else None,
				"items": [
					{
						"item_code": FG_ITEM,
						"qty": 6,
						"rate": 45000,
						"delivery_date": add_days(today(), 2),
						"warehouse": FG,
					}
				],
			}
		)
		so2.insert(ignore_permissions=True)
		so2.submit()


def _party_name(doctype, label):
	return (
		frappe.db.get_value(doctype, {"name": label}, "name")
		or frappe.db.get_value(doctype, {doctype.lower().replace(" ", "_") + "_name": label}, "name")
		or label
	)


def _buying():
	motor = _party_name("Supplier", SUPPLIER_MOTOR)
	if frappe.db.exists("Purchase Order", {"supplier": motor}):
		return
	buying_pl = "Standard Buying" if frappe.db.exists("Price List", "Standard Buying") else None
	po = frappe.get_doc(
		{
			"doctype": "Purchase Order",
			"supplier": motor,
			"company": COMPANY,
			"transaction_date": today(),
			"schedule_date": add_days(today(), 4),
			"currency": CURRENCY,
			"buying_price_list": buying_pl,
			"set_warehouse": STORES,
			"items": [
				{
					"item_code": RM_MOTOR,
					"qty": 25,
					"rate": 9800,
					"schedule_date": add_days(today(), 4),
					"warehouse": STORES,
				}
			],
		}
	)
	po.insert(ignore_permissions=True)
	po.submit()

	if not frappe.db.exists("Material Request", {"title": "Motors for AP-200 shortage"}):
		mr = frappe.get_doc(
			{
				"doctype": "Material Request",
				"material_request_type": "Purchase",
				"company": COMPANY,
				"transaction_date": today(),
				"schedule_date": add_days(today(), 3),
				"title": "Motors for AP-200 shortage",
				"items": [
					{
						"item_code": RM_MOTOR,
						"qty": 25,
						"schedule_date": add_days(today(), 3),
						"warehouse": STORES,
						"uom": "Nos",
					}
				],
			}
		)
		if mr.meta.has_field("title"):
			pass
		mr.insert(ignore_permissions=True)
		mr.submit()


def _find_wo(qty, sales_order):
	filters = {"production_item": FG_ITEM, "qty": qty, "docstatus": 1, "company": COMPANY}
	if sales_order:
		filters["sales_order"] = sales_order
	else:
		filters["sales_order"] = ["in", ["", None]]
	return frappe.db.get_value("Work Order", filters)


def _work_orders():
	bom = frappe.db.get_value("BOM", {"item": FG_ITEM, "is_default": 1, "docstatus": 1})
	so_a = frappe.db.get_value("Sales Order", {"po_no": "MI-4508"})
	so_b = frappe.db.get_value("Sales Order", {"po_no": "HU-8821"})

	wo_done = _make_wo(qty=6, planned_start=add_days(today(), -5), sales_order=so_b, bom=bom)
	if wo_done and flt(frappe.db.get_value("Work Order", wo_done, "produced_qty")) < 6:
		_transfer_only(wo_done, 6, posting_date=add_days(today(), -1))
		_complete_job_cards(wo_done, 6, days_ago=1)
		_manufacture(wo_done, 6, posting_date=add_days(today(), -1))

	wo_late = _make_wo(qty=10, planned_start=add_days(today(), -12), sales_order=so_a, bom=bom)
	if wo_late:
		if flt(frappe.db.get_value("Work Order", wo_late, "produced_qty")) < 4:
			_transfer_only(wo_late, 4, posting_date=add_days(today(), -2))
			_complete_job_cards(wo_late, 4, days_ago=2)
			_manufacture(wo_late, 4, posting_date=add_days(today(), -2))
		frappe.db.set_value("Work Order", wo_late, "planned_end_date", add_days(now_datetime(), -2))
		frappe.db.set_value("Work Order", wo_late, "planned_start_date", add_days(now_datetime(), -12))

	wo_short = _make_wo(qty=20, planned_start=today(), sales_order=None, bom=bom)
	if wo_short:
		frappe.db.set_value("Work Order", wo_short, "planned_end_date", add_days(now_datetime(), 5))

	wo_run = _make_wo(qty=5, planned_start=today(), sales_order=None, bom=bom)
	if wo_run:
		_transfer_only(wo_run, 5)
		_start_job_cards(wo_run)


def _make_wo(qty, planned_start, sales_order, bom):
	existing = _find_wo(qty, sales_order)
	if existing:
		return existing
	wo = frappe.new_doc("Work Order")
	wo.production_item = FG_ITEM
	wo.bom_no = bom
	wo.qty = qty
	wo.company = COMPANY
	wo.source_warehouse = STORES
	wo.wip_warehouse = WIP
	wo.fg_warehouse = FG
	wo.scrap_warehouse = SCRAP
	wo.use_multi_level_bom = 0
	wo.skip_transfer = 0
	wo.sales_order = sales_order
	wo.planned_start_date = planned_start
	project = _project_name()
	if project:
		wo.project = project
	wo.get_items_and_operations_from_bom()
	for row in wo.required_items:
		row.source_warehouse = STORES
	wo.insert(ignore_permissions=True)
	wo.submit()
	return wo.name


def _transfer_only(wo_name, qty, posting_date=None):
	if frappe.db.exists(
		"Stock Entry",
		{"work_order": wo_name, "purpose": "Material Transfer for Manufacture", "docstatus": 1},
	):
		return
	se = frappe.get_doc(wo_stock_entry(wo_name, "Material Transfer for Manufacture", qty))
	se.set_posting_time = 1
	se.posting_date = posting_date or today()
	se.insert(ignore_permissions=True)
	se.submit()


def _manufacture(wo_name, qty, posting_date=None):
	if frappe.db.exists("Stock Entry", {"work_order": wo_name, "purpose": "Manufacture", "docstatus": 1}):
		return
	se = frappe.get_doc(wo_stock_entry(wo_name, "Manufacture", qty))
	se.set_posting_time = 1
	se.posting_date = posting_date or today()
	se.insert(ignore_permissions=True)
	se.submit()


def _complete_job_cards(wo_name, qty, days_ago=1):
	emp = frappe.db.get_value("Employee", {"first_name": "Rajesh"}, "name")
	cards = frappe.get_all(
		"Job Card",
		filters={"work_order": wo_name, "docstatus": 0},
		fields=["name"],
		order_by="creation asc",
	)
	start = add_to_date(now_datetime(), days=-days_ago, hours=-4)
	for i, row in enumerate(cards):
		jc = frappe.get_doc("Job Card", row.name)
		if flt(jc.for_quantity) != flt(qty):
			jc.for_quantity = qty
		if not jc.time_logs:
			from_time = add_to_date(start, minutes=i * 90)
			jc.append(
				"time_logs",
				{
					"from_time": from_time,
					"to_time": add_to_date(from_time, minutes=60),
					"employee": emp,
					"completed_qty": qty,
				},
			)
		else:
			jc.time_logs[0].completed_qty = qty
			if not jc.time_logs[0].to_time:
				jc.time_logs[0].to_time = add_to_date(jc.time_logs[0].from_time, minutes=60)
		jc.save(ignore_permissions=True)
		jc.submit()


def _start_job_cards(wo_name):
	emp = frappe.db.get_value("Employee", {"first_name": "Rajesh"}, "name")
	cards = frappe.get_all(
		"Job Card",
		filters={"work_order": wo_name, "docstatus": ["<", 2]},
		pluck="name",
		order_by="idx asc",
	)
	for idx, name in enumerate(cards):
		jc = frappe.get_doc("Job Card", name)
		if jc.time_logs:
			if idx == 1 and jc.status != "On Hold":
				jc.status = "On Hold"
				jc.save(ignore_permissions=True)
			continue
		jc.append(
			"time_logs",
			{
				"from_time": now_datetime(),
				"employee": emp,
				"completed_qty": 0,
			},
		)
		if idx == 1:
			jc.status = "On Hold"
		jc.save(ignore_permissions=True)


def _quality_and_downtime():
	inspector = frappe.session.user
	cards = frappe.get_all(
		"Job Card",
		filters={"production_item": FG_ITEM, "docstatus": ["<", 2]},
		pluck="name",
		order_by="modified desc",
		limit=2,
	)
	if cards and not frappe.db.exists("Quality Inspection", {"item_code": FG_ITEM, "status": "Rejected"}):
		qi = frappe.get_doc(
			{
				"doctype": "Quality Inspection",
				"naming_series": "MAT-QA-.YYYY.-",
				"company": COMPANY,
				"report_date": today(),
				"inspection_type": "In Process",
				"reference_type": "Job Card",
				"reference_name": cards[0],
				"item_code": FG_ITEM,
				"sample_size": 1,
				"inspected_by": inspector,
				"status": "Rejected",
				"remarks": "Seal face scored; leak at 6 bar. Hold the batch.",
				"manual_inspection": 1,
			}
		)
		qi.insert(ignore_permissions=True)
		qi.submit()

	ref = cards[1] if len(cards) > 1 else (cards[0] if cards else None)
	if ref and not frappe.db.exists("Quality Inspection", {"item_code": FG_ITEM, "status": "Accepted"}):
		qi = frappe.get_doc(
			{
				"doctype": "Quality Inspection",
				"naming_series": "MAT-QA-.YYYY.-",
				"company": COMPANY,
				"report_date": add_days(today(), -1),
				"inspection_type": "In Process",
				"reference_type": "Job Card",
				"reference_name": ref,
				"item_code": FG_ITEM,
				"sample_size": 2,
				"inspected_by": inspector,
				"status": "Accepted",
				"remarks": "Pressure test passed.",
				"manual_inspection": 1,
			}
		)
		qi.insert(ignore_permissions=True)
		qi.submit()

	if not frappe.db.exists("Downtime Entry", {"workstation": "CNC-04"}):
		op = frappe.db.get_value("Employee", {"first_name": "Rajesh"}, "name")
		now = now_datetime()
		frappe.get_doc(
			{
				"doctype": "Downtime Entry",
				"naming_series": "DT-",
				"workstation": "CNC-04",
				"operator": op,
				"from_time": now.replace(hour=8, minute=10, second=0, microsecond=0),
				"to_time": now.replace(hour=10, minute=32, second=0, microsecond=0),
				"stop_reason": "Machine malfunction",
				"remarks": "Spindle overheat on CNC-04. Maintenance called.",
			}
		).insert(ignore_permissions=True)


def _summary():
	from ascra_theme.services.manufacturing_dashboard import get_operations_dashboard

	dash = get_operations_dashboard(company=COMPANY)
	return {
		"company": COMPANY,
		"finished_item": FG_ITEM,
		"bom": frappe.db.get_value("BOM", {"item": FG_ITEM, "is_default": 1, "docstatus": 1}),
		"customers": [CUSTOMER_A, CUSTOMER_B],
		"sales_orders": frappe.get_all(
			"Sales Order",
			filters={"docstatus": 1, "company": COMPANY},
			fields=["name", "customer", "po_no", "delivery_date", "grand_total"],
		),
		"work_orders": frappe.get_all(
			"Work Order",
			filters={"company": COMPANY, "docstatus": 1},
			fields=["name", "status", "qty", "produced_qty", "sales_order", "planned_end_date"],
		),
		"job_cards": frappe.get_all(
			"Job Card",
			filters={"docstatus": ["<", 2]},
			fields=["name", "status", "operation", "workstation", "work_order"],
			limit=12,
		),
		"stock": frappe.db.sql(
			"""
			select item_code, warehouse, actual_qty
			from tabBin
			where item_code in %s and actual_qty != 0
			""",
			((FG_ITEM, RM_HOUSING, RM_MOTOR, RM_SEAL, SCRAP_ITEM),),
			as_dict=True,
		),
		"dashboard_kpis": dash.get("kpis"),
		"dashboard_actions": [
			{"title": a.get("title"), "summary": a.get("summary")} for a in (dash.get("actions") or [])
		],
		"insight": dash.get("insight"),
	}
