from frappe.www.message import get_context as _get_context
from frappe.www.message import no_cache  # noqa: F401

from ascra_theme.services.theme import get_login_context, get_settings


def get_context(context):
	_get_context(context)
	settings = get_settings()
	context.theme_settings = settings or {}
	context.login_branding = get_login_context(settings)
	return context
