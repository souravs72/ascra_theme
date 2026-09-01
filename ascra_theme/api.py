import frappe
from frappe import _

from ascra_theme.services.sidebar import get_sidebar_pages
from ascra_theme.services.theme import get_boot_payload, get_tokens, reset_defaults
from ascra_theme.utils.errors import ERROR_CODES, error, ok
from ascra_theme.utils.logging import log_error


def _require_theme_read():
	if frappe.session.user == "Guest":
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	if not frappe.has_permission("Ascra Theme Settings", "read"):
		frappe.throw(_("Not permitted"), frappe.PermissionError)


@frappe.whitelist()
def get_theme():
	_require_theme_read()
	return ok("Theme loaded", get_boot_payload())


@frappe.whitelist()
def get_tokens_api():
	_require_theme_read()
	return ok("Tokens", get_tokens())


@frappe.whitelist()
def get_sidebar():
	_require_theme_read()
	return ok("Sidebar", {"pages": get_sidebar_pages()})


@frappe.whitelist()
def reset_theme():
	if not frappe.has_permission("Ascra Theme Settings", "write"):
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	try:
		return ok("Theme reset", reset_defaults())
	except Exception as exc:
		log_error("Reset theme failed", str(exc), exc=exc)
		frappe.throw(_("Reset failed: {0}").format(str(exc)))
