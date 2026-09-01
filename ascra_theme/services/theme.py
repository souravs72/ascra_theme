import frappe
from frappe import _

from ascra_theme.utils.cache import cache_delete, cache_get, cache_set
from ascra_theme.utils.colors import (
	DEFAULT_TOKENS,
	contrast_ratio,
	is_valid_hex,
	normalize_hex,
	tokens_to_css_vars,
)

SETTINGS_DOCTYPE = "Ascra Theme Settings"
CACHE_KEY = "tokens"
MIN_CONTRAST = 3.0

FIELD_MAP = {
	"primary": "primary_color",
	"accent": "accent_color",
	"background": "background_color",
	"surface": "surface_color",
	"ink": "ink_color",
}


def get_settings():
	if not frappe.db.exists("DocType", SETTINGS_DOCTYPE):
		return None
	try:
		return frappe.get_cached_doc(SETTINGS_DOCTYPE)
	except frappe.DoesNotExistError:
		return None


def get_tokens() -> dict:
	cached = cache_get(CACHE_KEY)
	if cached:
		return cached

	tokens = dict(DEFAULT_TOKENS)
	settings = get_settings()
	if settings:
		for token_key, fieldname in FIELD_MAP.items():
			tokens[token_key] = normalize_hex(settings.get(fieldname), DEFAULT_TOKENS[token_key])
		tokens["primary_hover"] = _shade(tokens["primary"], 0.82)
		tokens["accent_hover"] = _shade(tokens["accent"], 0.82)

	cache_set(CACHE_KEY, tokens, expires_in_sec=600)
	return tokens


def get_boot_payload() -> dict:
	settings = get_settings()
	tokens = get_tokens()
	return {
		"tokens": tokens,
		"css_vars": tokens_to_css_vars(tokens),
		"app_title": (settings.app_title if settings else None) or "Ascra",
		"tagline": (settings.tagline if settings else None) or "Quiet ink. A single ember.",
		"sidebar_logo": settings.sidebar_logo if settings else None,
		"favicon": settings.favicon_image if settings else "/assets/ascra_theme/images/ascra-mark.svg",
		"login_heading": (settings.login_heading if settings else None) or "Welcome back",
		"login_subtitle": (settings.login_subtitle if settings else None)
		or "Sign in to your Ascra workspace.",
	}


def validate_settings(doc, method=None):
	for fieldname in FIELD_MAP.values():
		value = doc.get(fieldname)
		if value and not is_valid_hex(value):
			frappe.throw(_("{0} must be a hex color like #243056").format(fieldname))

	primary = normalize_hex(doc.get("primary_color"), DEFAULT_TOKENS["primary"])
	surface = normalize_hex(doc.get("surface_color"), DEFAULT_TOKENS["surface"])
	if contrast_ratio(primary, surface) < MIN_CONTRAST:
		frappe.throw(_("Primary color does not contrast enough with the surface color."))


def on_settings_update(doc, method=None):
	cache_delete(CACHE_KEY)
	frappe.publish_realtime("ascra_theme_updated", get_boot_payload(), after_commit=True)


def reset_defaults():
	settings = frappe.get_doc(SETTINGS_DOCTYPE)
	settings.update(
		{
			"app_title": "Ascra",
			"tagline": "Quiet ink. A single ember.",
			"primary_color": DEFAULT_TOKENS["primary"],
			"accent_color": DEFAULT_TOKENS["accent"],
			"background_color": DEFAULT_TOKENS["background"],
			"surface_color": DEFAULT_TOKENS["surface"],
			"ink_color": DEFAULT_TOKENS["ink"],
			"login_heading": "Welcome back",
			"login_subtitle": "Sign in to your Ascra workspace.",
		}
	)
	settings.save()
	return get_boot_payload()


def _shade(hex_color: str, factor: float) -> str:
	from ascra_theme.utils.colors import hex_to_rgb

	red, green, blue = hex_to_rgb(hex_color)
	red = max(0, min(255, int(red * factor)))
	green = max(0, min(255, int(green * factor)))
	blue = max(0, min(255, int(blue * factor)))
	return f"#{red:02X}{green:02X}{blue:02X}"
