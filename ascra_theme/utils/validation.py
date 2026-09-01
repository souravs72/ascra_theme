import frappe

from ascra_theme.utils.errors import ERROR_CODES


def require_fields(payload: dict, fields: list[str]):
	missing = [name for name in fields if not payload.get(name)]
	if missing:
		frappe.throw(f"{ERROR_CODES['VALIDATION_ERROR']}: missing fields: {', '.join(missing)}")
