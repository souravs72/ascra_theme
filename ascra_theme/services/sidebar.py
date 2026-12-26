import re

import frappe
from frappe import _
from frappe.desk.desktop import get_workspace_sidebar_items
from frappe.desk.utils import slug

DEFAULT_ICON = "arrow-small-right"
ICON_NAME_RE = re.compile(r"^[a-z0-9-]+$")

DEFAULT_WORKSPACE_ICONS = {
	"Home": "home",
	"Accounting": "text-box",
	"Buying": "clipboard-list",
	"Selling": "document-list",
	"Stock": "grid-twotone",
	"Assets": "briefcase",
	"Manufacturing": "cog-loop",
	"Quality": "check-list",
	"Projects": "calendar",
	"Support": "alert-circle",
	"HR": "account",
	"Helpdesk": "chat-round-dots",
	"CRM": "person",
	"Users": "account",
	"Website": "globe",
	"Payroll": "text-box",
	"ERPNext Settings": "cog",
	"Tools": "wrench",
	"Operations": "gauge",
}


def validate_workspace_icon(doc, method=None):
	icon = (doc.get("ascra_animated_icon") or "").strip()
	if not icon:
		return
	if not ICON_NAME_RE.match(icon):
		frappe.throw(
			_("Ascra Animated Icon must use lowercase letters, numbers, and hyphens only.")
		)


def workspace_route(page: dict) -> str:
	title = page.get("title") or page.get("name") or ""
	ws_slug = slug(title)
	if page.get("public"):
		return f"/app/{ws_slug}"
	return f"/app/private/{ws_slug}"


def get_desktop_pages():
	"""Build sidebar page list for server-rendered desk shell."""
	return _build_sidebar_pages()


def get_sidebar_pages():
	"""Minimal sidebar payload for authenticated API consumers."""
	return [
		{
			"title": page.get("title"),
			"name": page.get("name"),
			"route": page.get("route"),
			"public": page.get("public"),
			"animated_icon": page.get("animated_icon"),
		}
		for page in _build_sidebar_pages()
	]


def _build_sidebar_pages():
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

	page_names = [row.get("name") for row in parent_pages if row.get("name")]
	workspace_icons = {}
	if page_names:
		workspace_icons = {
			ws.name: ws.ascra_animated_icon
			for ws in frappe.get_all(
				"Workspace",
				filters={"name": ["in", page_names]},
				fields=["name", "ascra_animated_icon"],
			)
			if ws.ascra_animated_icon
		}

	for row in parent_pages:
		name = row.get("name")
		custom_icon = workspace_icons.get(name)
		nav_icon = order_map.get(name, (None, None))[1]
		default_icon = DEFAULT_WORKSPACE_ICONS.get(name) or DEFAULT_WORKSPACE_ICONS.get(row.get("title"))
		row["animated_icon"] = nav_icon or custom_icon or default_icon or DEFAULT_ICON
		row["route"] = workspace_route(row)

	return parent_pages
