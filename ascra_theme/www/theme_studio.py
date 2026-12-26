import frappe
from frappe import _


def get_context(context):
	if frappe.session.user == "Guest":
		frappe.throw(_("Please log in to open Theme Studio"), frappe.PermissionError)
	if not frappe.has_permission("Ascra Theme Settings", "read"):
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	context.no_cache = 1
	context.no_sidebar = 1
	context.no_header = 1
	context.build_version = frappe.utils.get_build_version()
	return context
