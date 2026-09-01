import json

import frappe
from frappe import _
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

try:
	from frappe.custom.doctype.custom_field.custom_field import delete_custom_fields
except ImportError:
	delete_custom_fields = None

from ascra_theme.utils.colors import DEFAULT_TOKENS

WORKSPACE_FIELD = {
	"fieldname": "ascra_animated_icon",
	"label": "Ascra Animated Icon",
	"fieldtype": "Data",
	"insert_after": "icon",
	"description": "Iconify line-md icon name, for example home or document-list",
}
CUSTOM_FIELD_SPEC = {"Workspace": [WORKSPACE_FIELD]}


def after_install():
	create_custom_fields(CUSTOM_FIELD_SPEC, ignore_validate=True)
	_ensure_default_settings()
	_ensure_operations_icon()
	_remove_manufacturing_desk_shortcut()


def after_migrate():
	after_install()


def before_uninstall():
	if delete_custom_fields:
		delete_custom_fields(CUSTOM_FIELD_SPEC)
		return
	for doctype, fields in CUSTOM_FIELD_SPEC.items():
		for field in fields:
			fieldname = field.get("fieldname") if isinstance(field, dict) else field
			custom_field = f"{doctype}-{fieldname}"
			if frappe.db.exists("Custom Field", custom_field):
				frappe.delete_doc("Custom Field", custom_field, ignore_permissions=True)


def _ensure_default_settings():
	if not frappe.db.exists("DocType", "Ascra Theme Settings"):
		return
	if frappe.db.exists("Ascra Theme Settings", "Ascra Theme Settings"):
		return
	doc = frappe.new_doc("Ascra Theme Settings")
	doc.update(
		{
			"app_title": frappe.get_website_settings("app_name") or "ERP",
			"tagline": _("Manufacturing, finance, and operations in one workspace."),
			"primary_color": DEFAULT_TOKENS["primary"],
			"accent_color": DEFAULT_TOKENS["accent"],
			"background_color": DEFAULT_TOKENS["background"],
			"surface_color": DEFAULT_TOKENS["surface"],
			"ink_color": DEFAULT_TOKENS["ink"],
			"login_hero_headline": _("Unified ERP for manufacturing and finance"),
			"login_hero_subtext": _("Production, inventory, accounting, and procurement — connected in one workspace."),
			"login_heading": _("Welcome back"),
			"login_subtitle": _("Sign in to your workspace."),
			"login_highlights": "\n".join(
				[
					"Production planning and shop-floor control",
					"General ledger, AP/AR, and financial reporting",
					"Inventory, warehousing, and stock movements",
					"Purchasing, suppliers, and cost tracking",
				]
			),
			"login_panel_badge": _("Manufacturing ERP"),
		}
	)
	doc.insert(ignore_permissions=True)


def _ensure_operations_icon():
	if frappe.db.exists("Workspace", "Operations"):
		frappe.db.set_value("Workspace", "Operations", "ascra_animated_icon", "gauge", update_modified=False)


def _remove_manufacturing_desk_shortcut():
	"""Drop the temporary Operations Desk patch off ERPNext's Manufacturing workspace.

	The desk lives on the Operations workspace (this app) and the Page
	manufacturing-operations. Do not keep a shortcut on Manufacturing.
	"""
	if not frappe.db.exists("Workspace", "Manufacturing"):
		return

	doc = frappe.get_doc("Workspace", "Manufacturing")
	changed = False

	for row in list(doc.shortcuts):
		if (row.type or "") == "Page" and (row.link_to or "") == "manufacturing-operations":
			doc.remove(row)
			changed = True

	try:
		content = json.loads(doc.content or "[]")
	except (TypeError, ValueError):
		content = []

	filtered = [
		block
		for block in content
		if block.get("id") != "ascra-ops-desk"
		and not (
			block.get("type") == "shortcut"
			and (block.get("data") or {}).get("shortcut_name") == "Operations Desk"
		)
	]
	if len(filtered) != len(content):
		doc.content = json.dumps(filtered)
		changed = True

	if not changed:
		return

	was_in_patch = frappe.flags.in_patch
	frappe.flags.in_patch = True
	try:
		doc.save(ignore_permissions=True)
	finally:
		frappe.flags.in_patch = was_in_patch
