import json

import frappe
from frappe.desk.desktop import get_desktop_page, get_workspace_sidebar_items


@frappe.whitelist()
def get_desktop_pages():
	pages_data = get_workspace_sidebar_items()
	pages = pages_data.get("pages") or []

	settings = None
	if frappe.db.exists("DocType", "Ascra Theme Settings"):
		try:
			settings = frappe.get_cached_doc("Ascra Theme Settings")
		except frappe.DoesNotExistError:
			settings = None

	order_map = {}
	if settings:
		for idx, row in enumerate(settings.get("workspace_nav") or []):
			if row.workspace:
				order_map[row.workspace] = (row.sort_order or idx, row.icon)

	parent_pages = [page for page in pages if not page.get("parent_page")]
	if order_map:
		parent_pages.sort(key=lambda page: order_map.get(page.get("name"), (10_000, None))[0])

	for row in parent_pages:
		custom_icon = frappe.db.get_value("Workspace", row.get("name"), "ascra_animated_icon")
		nav_icon = order_map.get(row.get("name"), (None, None))[1]
		row["custom_animated_icon"] = nav_icon or custom_icon

		desktop_page = get_desktop_page(json.dumps(row, default=str))
		row["cards"] = desktop_page.get("cards") if desktop_page else []

		children = [child for child in pages if child.get("parent_page") == row.get("name")]
		for child in children:
			child["custom_animated_icon"] = frappe.db.get_value(
				"Workspace", child.get("name"), "ascra_animated_icon"
			)
		row["child_workspace"] = children

	return parent_pages
