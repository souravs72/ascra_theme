from frappe.www.login import get_context as _get_context
from frappe.www.login import no_cache  # noqa: F401

from ascra_theme.services.theme import get_settings


def get_context(context):
	_get_context(context)
	context.theme_settings = get_settings() or {}
	return context
