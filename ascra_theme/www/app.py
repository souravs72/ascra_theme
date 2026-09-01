import json
import re

import frappe
import frappe.sessions
from frappe import _
from frappe.utils.jinja_globals import is_rtl

from ascra_theme.services.sidebar import get_desktop_pages
from ascra_theme.services.theme import get_settings

SCRIPT_TAG_PATTERN = re.compile(r"\<script[^<]*\</script\>")
CLOSING_SCRIPT_TAG_PATTERN = re.compile(r"</script\>")


def get_context(context):
	if frappe.session.user == "Guest":
		frappe.throw(_("Log in to access this page."), frappe.PermissionError)

	if not frappe.db.exists("User", frappe.session.user):
		try:
			frappe.local.login_manager.logout()
		except Exception:
			pass
		frappe.throw(_("Please log in again."), frappe.AuthenticationError)

	elif frappe.db.get_value("User", frappe.session.user, "user_type", order_by=None) == "Website User":
		frappe.throw(_("You are not permitted to access this page."), frappe.PermissionError)

	hooks = frappe.get_hooks()
	try:
		boot = frappe.sessions.get()
	except Exception as exc:
		raise frappe.SessionBootFailed from exc

	csrf_token = frappe.sessions.get_csrf_token()
	frappe.db.commit()

	boot_json = frappe.as_json(boot, indent=None, separators=(",", ":"))
	boot_json = SCRIPT_TAG_PATTERN.sub("", boot_json)
	boot_json = CLOSING_SCRIPT_TAG_PATTERN.sub("", boot_json)

	include_js = hooks.get("app_include_js", []) + frappe.conf.get("app_include_js", [])
	include_css = hooks.get("app_include_css", []) + frappe.conf.get("app_include_css", [])
	include_icons = hooks.get("app_include_icons", [])
	frappe.local.preload_assets["icons"].extend(include_icons)

	settings = get_settings()
	context.update(
		{
			"no_cache": 1,
			"build_version": frappe.utils.get_build_version(),
			"include_js": include_js,
			"include_css": include_css,
			"include_icons": include_icons,
			"layout_direction": "rtl" if is_rtl() else "ltr",
			"lang": frappe.local.lang,
			"sounds": hooks.get("sounds", []),
			"boot": boot if context.get("for_mobile") else json.loads(boot_json),
			"desk_theme": boot.get("desk_theme") or "Light",
			"csrf_token": csrf_token,
			"google_analytics_id": frappe.conf.get("google_analytics_id"),
			"google_analytics_anonymize_ip": frappe.conf.get("google_analytics_anonymize_ip"),
			"app_name": (
				(settings.app_title if settings else None)
				or frappe.get_website_settings("app_name")
				or frappe.get_system_settings("app_name")
				or "Ascra"
			),
			"app_logo": (
				(settings.sidebar_logo if settings else None) or frappe.get_website_settings("app_logo") or ""
			),
			"pages": get_desktop_pages(),
			"theme_settings": settings or frappe._dict(),
		}
	)
	return context
