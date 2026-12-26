from frappe.www.login import get_context as _get_context
from frappe.www.login import no_cache  # noqa: F401

import frappe

from ascra_theme.services.theme import get_tokens


def get_context(context):
	_get_context(context)
	context.no_cache = 1
	context.tokens = get_tokens()
	context.app_title = (
		frappe.get_website_settings("app_name")
		or frappe.get_system_settings("app_name")
		or "Ascra"
	)
	return context
