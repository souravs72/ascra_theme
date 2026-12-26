import frappe
from frappe import _


def get_portal_context(context):
	if frappe.session.user == "Guest":
		frappe.throw(_("Please login to access the portal"), frappe.PermissionError)

	user = frappe.session.user
	context.user_full_name = frappe.get_value("User", user, "full_name") or user
	customer = _customer_for_user(user)
	context.customer = customer
	context.stats = {"orders": 0, "invoices": 0, "outstanding": 0.0, "issues": 0}
	context.recent_orders = []
	context.recent_invoices = []

	if customer and frappe.db.exists("DocType", "Customer"):
		if frappe.db.exists("DocType", "Sales Order"):
			context.stats["orders"] = frappe.db.count("Sales Order", {"customer": customer})
			context.recent_orders = frappe.get_all(
				"Sales Order",
				filters={"customer": customer},
				fields=["name", "transaction_date", "grand_total", "status"],
				limit=5,
				order_by="transaction_date desc",
			)
		if frappe.db.exists("DocType", "Sales Invoice"):
			context.stats["invoices"] = frappe.db.count("Sales Invoice", {"customer": customer})
			context.recent_invoices = frappe.get_all(
				"Sales Invoice",
				filters={"customer": customer},
				fields=["name", "posting_date", "grand_total", "status", "outstanding_amount"],
				limit=5,
				order_by="posting_date desc",
			)
			outstanding_rows = frappe.get_all(
				"Sales Invoice",
				filters={"customer": customer, "docstatus": 1, "outstanding_amount": [">", 0]},
				fields=["outstanding_amount"],
			)
			context.stats["outstanding"] = sum(float(r.get("outstanding_amount") or 0) for r in outstanding_rows)
		if frappe.db.exists("DocType", "Issue"):
			context.stats["issues"] = frappe.db.count("Issue", {"customer": customer, "status": "Open"})

	context.parents = [{"name": _("Home"), "route": "/"}]
	context.title = _("Dashboard")
	context.show_sidebar = True
	return context


def _customer_for_user(user: str):
	if not frappe.db.exists("DocType", "Contact"):
		return None
	contact_name = (
		frappe.db.get_value("Contact", {"user": user}, "name")
		or frappe.db.get_value("Contact", {"email_id": user}, "name")
	)
	if not contact_name or not frappe.db.exists("DocType", "Dynamic Link"):
		return None
	return frappe.db.get_value(
		"Dynamic Link",
		{"parent": contact_name, "parenttype": "Contact", "link_doctype": "Customer"},
		"link_name",
	)
