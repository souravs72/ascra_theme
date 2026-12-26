import frappe

from ascra_theme.utils.colors import DEFAULT_TOKENS

LEGACY_CUSTOM_FIELD = "Workspace-ascra_animated_icon"


def after_install():
	_remove_legacy_artifacts()
	_ensure_default_settings()


def after_migrate():
	after_install()


def before_uninstall():
	_remove_legacy_artifacts()


def _remove_legacy_artifacts():
	if frappe.db.exists("Custom Field", LEGACY_CUSTOM_FIELD):
		frappe.delete_doc("Custom Field", LEGACY_CUSTOM_FIELD, ignore_permissions=True)
	if frappe.db.exists("Workspace", "Operations") and frappe.db.get_value(
		"Workspace", "Operations", "module"
	) == "Ascra Theme":
		frappe.delete_doc("Workspace", "Operations", ignore_permissions=True, force=True)
	if frappe.db.exists("Page", "manufacturing-operations"):
		frappe.delete_doc("Page", "manufacturing-operations", ignore_permissions=True, force=True)
	for doctype in ("Ascra Font Setting", "Ascra Workspace Nav"):
		if frappe.db.exists("DocType", doctype):
			frappe.delete_doc("DocType", doctype, ignore_permissions=True, force=True)


def _ensure_default_settings():
	if not frappe.db.exists("DocType", "Ascra Theme Settings"):
		return
	if frappe.db.exists("Ascra Theme Settings", "Ascra Theme Settings"):
		return
	doc = frappe.new_doc("Ascra Theme Settings")
	doc.update(
		{
			"primary_color": DEFAULT_TOKENS["primary"],
			"accent_color": DEFAULT_TOKENS["accent"],
			"background_color": DEFAULT_TOKENS["background"],
			"surface_color": DEFAULT_TOKENS["surface"],
			"ink_color": DEFAULT_TOKENS["ink"],
		}
	)
	doc.insert(ignore_permissions=True)
