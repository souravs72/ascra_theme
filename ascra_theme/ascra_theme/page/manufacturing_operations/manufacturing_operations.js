frappe.pages["manufacturing-operations"].on_page_load = function (wrapper) {
	frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Operations"),
		single_column: true,
	});
	wrapper.ops_desk = new ascra_theme.OperationsDesk(wrapper);
};

frappe.pages["manufacturing-operations"].on_page_show = function (wrapper) {
	if (wrapper.ops_desk) {
		wrapper.ops_desk.refresh();
	}
};

frappe.provide("ascra_theme");

ascra_theme.OperationsDesk = class OperationsDesk {
	constructor(wrapper) {
		this.wrapper = wrapper;
		this.page = wrapper.page;
		this.$body = $(wrapper).find(".layout-main-section");
		this.state = null;
		this.make();
		this.refresh();
	}

	make() {
		this.page.set_title(__("Operations"));
		this.page.add_field({
			fieldtype: "Link",
			fieldname: "company",
			label: __("Company"),
			options: "Company",
			default: frappe.defaults.get_user_default("Company"),
			change: () => this.refresh(),
		});
		this.page.add_field({
			fieldtype: "Date",
			fieldname: "from_date",
			label: __("From"),
			default: frappe.datetime.add_days(frappe.datetime.get_today(), -6),
			change: () => this.refresh(),
		});
		this.page.add_field({
			fieldtype: "Date",
			fieldname: "to_date",
			label: __("To"),
			default: frappe.datetime.get_today(),
			change: () => this.refresh(),
		});
		this.page.set_primary_action(__("Refresh"), () => this.refresh(), "refresh");
		this.$body.html(`<div class="ascra-ops"><div class="ascra-ops-loading">${__("Loading operations…")}</div></div>`);
	}

	filters() {
		const get = (name) => {
			const field = this.page.fields_dict && this.page.fields_dict[name];
			return field ? field.get_value() : null;
		};
		return {
			company: get("company"),
			from_date: get("from_date"),
			to_date: get("to_date"),
		};
	}

	refresh() {
		const args = this.filters();
		this.$body.find(".ascra-ops").addClass("is-loading");
		frappe
			.call({
				method: "ascra_theme.api.get_manufacturing_operations",
				args,
			})
			.then((r) => {
				const payload = (r.message && r.message.data) || r.message || {};
				this.state = payload;
				this.render(payload);
			})
			.catch(() => {
				this.$body.html(
					`<div class="ascra-ops"><div class="ascra-ops-empty">${__("Could not load operations.")}</div></div>`
				);
			});
	}

	render(data) {
		if (!data || !data.available) {
			this.$body.html(`
				<div class="ascra-ops">
					<div class="ascra-ops-empty">
						<h2>${frappe.utils.escape_html(data && data.headline ? data.headline : __("No access"))}</h2>
						<p>${frappe.utils.escape_html(data && data.insight ? data.insight : "")}</p>
					</div>
				</div>
			`);
			return;
		}
		const sections = data.sections || {};
		const html = `
			<div class="ascra-ops">
				${this.hero_html(data)}
				${this.kpis_html(data.kpis || [])}
				<div class="ascra-ops-grid">
					${this.actions_html(data.actions || [])}
					${this.quick_html(data.quick_actions || [])}
				</div>
				<div class="ascra-ops-grid ascra-ops-grid-wide">
					${this.production_html(sections.production)}
					${this.materials_html(sections.materials)}
					${this.floor_html(sections.floor, data.persona)}
					${this.quality_html(sections.quality)}
					${this.delivery_html(sections.delivery)}
				</div>
			</div>
		`;
		this.$body.html(html);
		this.bind();
	}

	hero_html(data) {
		return `
			<section class="ascra-ops-hero">
				<div>
					<p class="ascra-ops-kicker">${frappe.utils.escape_html(data.persona_label || "")}</p>
					<h1>${frappe.utils.escape_html(data.headline)}</h1>
					<p class="ascra-ops-insight">${frappe.utils.escape_html(data.insight)}</p>
				</div>
			</section>
		`;
	}

	kpis_html(kpis) {
		if (!kpis.length) return "";
		return `<section class="ascra-ops-kpis">${kpis.map((k) => this.kpi_card(k)).join("")}</section>`;
	}

	kpi_card(k) {
		const suffix = k.suffix ? `<span class="ascra-ops-suffix">${frappe.utils.escape_html(k.suffix)}</span>` : "";
		return `
			<button type="button" class="ascra-ops-kpi tone-${frappe.utils.escape_html(k.tone)}" data-route='${JSON.stringify(k.route)}'>
				<span class="label">${frappe.utils.escape_html(k.label)}</span>
				<span class="value">${frappe.utils.escape_html(String(k.display))}${suffix}</span>
				<span class="hint">${frappe.utils.escape_html(k.hint || "")}</span>
			</button>
		`;
	}

	actions_html(actions) {
		let body = `<p class="ascra-ops-quiet">${__("Nothing needs you right now.")}</p>`;
		if (actions.length) {
			body = `<ul class="ascra-ops-actions">${actions
				.map(
					(a) => `
				<li>
					<button type="button" class="ascra-ops-action sev-${a.severity}" data-route='${JSON.stringify(a.route)}'>
						<span class="dot"></span>
						<span>
							<strong>${frappe.utils.escape_html(a.title)}</strong>
							<em>${frappe.utils.escape_html(a.summary)}</em>
						</span>
					</button>
				</li>`
				)
				.join("")}</ul>`;
		}
		return `<section class="ascra-ops-card"><header>${__("Action required")}</header>${body}</section>`;
	}

	quick_html(actions) {
		if (!actions.length) return "";
		const buttons = actions
			.map(
				(a) =>
					`<button type="button" class="ascra-ops-chip" data-route='${JSON.stringify(a.route)}'>${frappe.utils.escape_html(a.label)}</button>`
			)
			.join("");
		return `<section class="ascra-ops-card"><header>${__("Go to")}</header><div class="ascra-ops-chips">${buttons}</div></section>`;
	}

	production_html(section) {
		if (!section) return "";
		const mix = (section.status_mix || [])
			.map((row) => {
				const max = Math.max(...section.status_mix.map((r) => r.value), 1);
				const width = Math.round((row.value / max) * 100);
				return `<div class="ascra-ops-bar"><span>${frappe.utils.escape_html(row.label)}</span><i style="width:${width}%"></i><b>${row.value}</b></div>`;
			})
			.join("");
		const rows = (section.open || [])
			.map(
				(wo) => `
			<button type="button" class="ascra-ops-row" data-route='${JSON.stringify(["Form", "Work Order", wo.name])}'>
				<span>
					<strong>${frappe.utils.escape_html(wo.name)}</strong>
					<em>${frappe.utils.escape_html(wo.item || "")}</em>
				</span>
				<span class="ascra-ops-meta">
					<span class="badge">${frappe.utils.escape_html(wo.status)}</span>
					<span>${wo.pct}%</span>
				</span>
			</button>`
			)
			.join("");
		return `
			<section class="ascra-ops-card">
				<header>${frappe.utils.escape_html(section.title)}</header>
				${mix ? `<div class="ascra-ops-bars">${mix}</div>` : ""}
				${rows || `<p class="ascra-ops-quiet">${frappe.utils.escape_html(section.empty)}</p>`}
			</section>
		`;
	}

	materials_html(section) {
		if (!section) return "";
		const rows = (section.rows || [])
			.map((block) => {
				const items = (block.items || [])
					.slice(0, 3)
					.map((i) => `${frappe.utils.escape_html(i.item_code)} (−${i.shortage})`)
					.join(", ");
				return `
				<button type="button" class="ascra-ops-row" data-route='${JSON.stringify(["Form", "Work Order", block.work_order])}'>
					<span>
						<strong>${frappe.utils.escape_html(block.work_order)}</strong>
						<em>${frappe.utils.escape_html(items)}</em>
					</span>
					<span class="badge badge-danger">${__("Short")}</span>
				</button>`;
			})
			.join("");
		return `
			<section class="ascra-ops-card">
				<header>${frappe.utils.escape_html(section.title)}</header>
				${rows || `<p class="ascra-ops-quiet">${frappe.utils.escape_html(section.empty)}</p>`}
			</section>
		`;
	}

	floor_html(section, persona) {
		if (!section) return "";
		const jobs = (section.job_cards || [])
			.map(
				(j) => `
			<button type="button" class="ascra-ops-row" data-route='${JSON.stringify(["Form", "Job Card", j.name])}'>
				<span>
					<strong>${frappe.utils.escape_html(j.operation || j.name)}</strong>
					<em>${frappe.utils.escape_html(j.workstation || j.production_item || "")}</em>
				</span>
				<span class="badge">${frappe.utils.escape_html(j.status)}</span>
			</button>`
			)
			.join("");
		const stations = (section.workstations || [])
			.map(
				(s) => `
			<button type="button" class="ascra-ops-row" data-route='${JSON.stringify(["Form", "Workstation", s.name])}'>
				<span><strong>${frappe.utils.escape_html(s.name)}</strong></span>
				<span class="badge badge-danger">${frappe.utils.escape_html(s.status)}</span>
			</button>`
			)
			.join("");
		const downtime = (section.downtime || [])
			.map((d) => `<div class="ascra-ops-bar"><span>${frappe.utils.escape_html(d.label)}</span><b>${Math.round(d.value)} min</b></div>`)
			.join("");
		const empty = !jobs && !stations && !downtime;
		return `
			<section class="ascra-ops-card">
				<header>${persona === "operator" ? __("Your jobs") : frappe.utils.escape_html(section.title)}</header>
				${jobs}${stations}${downtime ? `<div class="ascra-ops-bars">${downtime}</div>` : ""}
				${empty ? `<p class="ascra-ops-quiet">${frappe.utils.escape_html(section.empty)}</p>` : ""}
			</section>
		`;
	}

	quality_html(section) {
		if (!section) return "";
		const rows = (section.rows || [])
			.map(
				(q) => `
			<button type="button" class="ascra-ops-row" data-route='${JSON.stringify(["Form", "Quality Inspection", q.name])}'>
				<span>
					<strong>${frappe.utils.escape_html(q.name)}</strong>
					<em>${frappe.utils.escape_html(q.item_code || "")}</em>
				</span>
				<span class="badge badge-danger">${__("Rejected")}</span>
			</button>`
			)
			.join("");
		return `
			<section class="ascra-ops-card">
				<header>${frappe.utils.escape_html(section.title)}</header>
				<p class="ascra-ops-quiet">${__("Accepted")} ${section.accepted || 0} · ${__("Rejected")} ${section.rejected || 0}</p>
				${rows || `<p class="ascra-ops-quiet">${frappe.utils.escape_html(section.empty)}</p>`}
			</section>
		`;
	}

	delivery_html(section) {
		if (!section) return "";
		const rows = (section.rows || [])
			.map(
				(o) => `
			<button type="button" class="ascra-ops-row" data-route='${JSON.stringify(["Form", "Sales Order", o.name])}'>
				<span>
					<strong>${frappe.utils.escape_html(o.name)}</strong>
					<em>${frappe.utils.escape_html(o.customer || "")} · ${frappe.utils.escape_html(o.delivery_date)}</em>
				</span>
				<span class="badge ${o.risk === "critical" ? "badge-danger" : ""}">${Math.round(o.per_delivered)}%</span>
			</button>`
			)
			.join("");
		return `
			<section class="ascra-ops-card">
				<header>${frappe.utils.escape_html(section.title)}</header>
				${rows || `<p class="ascra-ops-quiet">${frappe.utils.escape_html(section.empty)}</p>`}
			</section>
		`;
	}

	bind() {
		this.$body.find("[data-route]").on("click", function () {
			let route;
			try {
				route = JSON.parse(this.getAttribute("data-route"));
			} catch (e) {
				return;
			}
			if (Array.isArray(route) && route.length) {
				frappe.set_route(route);
			}
		});
	}
};
