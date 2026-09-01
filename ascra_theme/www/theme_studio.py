import frappe


def get_context(context):
	if frappe.session.user == "Guest":
		frappe.throw(frappe._("Please log in to open Theme Studio"), frappe.PermissionError)
	context.no_cache = 1
	context.no_sidebar = 1
	context.no_header = 1
	return context
