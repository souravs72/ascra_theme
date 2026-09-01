import frappe
from frappe import _

from ascra_theme.services.sidebar import get_desktop_pages
from ascra_theme.services.theme import get_boot_payload, get_tokens, reset_defaults
from ascra_theme.utils.errors import ERROR_CODES, error, ok
from ascra_theme.utils.logging import log_error


@frappe.whitelist()
def get_theme():
	return ok("Theme loaded", get_boot_payload())


@frappe.whitelist()
def get_tokens_api():
	return ok("Tokens", get_tokens())


@frappe.whitelist()
def get_sidebar():
	return ok("Sidebar", {"pages": get_desktop_pages()})


@frappe.whitelist()
def reset_theme():
	if not frappe.has_permission("Ascra Theme Settings", "write"):
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	try:
		return ok("Theme reset", reset_defaults())
	except Exception as exc:
		log_error("Reset theme failed", str(exc), exc=exc)
		return error("Reset failed", {"detail": str(exc)}, code=ERROR_CODES["APP_ERROR"])
