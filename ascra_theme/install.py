import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

from ascra_theme.utils.colors import DEFAULT_TOKENS

WORKSPACE_FIELD = {
	"fieldname": "ascra_animated_icon",
	"label": "Ascra Animated Icon",
	"fieldtype": "Data",
	"insert_after": "icon",
	"description": "Iconify line-md icon name, for example home or document-list",
}


def after_install():
	create_custom_fields({"Workspace": [WORKSPACE_FIELD]}, ignore_validate=True)
	_ensure_default_settings()


def after_migrate():
	after_install()


def _ensure_default_settings():
	if not frappe.db.exists("DocType", "Ascra Theme Settings"):
		return
	if frappe.db.exists("Ascra Theme Settings", "Ascra Theme Settings"):
		return
	doc = frappe.new_doc("Ascra Theme Settings")
	doc.update(
		{
			"app_title": "Ascra",
			"tagline": "Quiet ink. A single ember.",
			"primary_color": DEFAULT_TOKENS["primary"],
			"accent_color": DEFAULT_TOKENS["accent"],
			"background_color": DEFAULT_TOKENS["background"],
			"surface_color": DEFAULT_TOKENS["surface"],
			"ink_color": DEFAULT_TOKENS["ink"],
			"login_heading": "Welcome back",
			"login_subtitle": "Sign in to your Ascra workspace.",
		}
	)
	doc.insert(ignore_permissions=True)
