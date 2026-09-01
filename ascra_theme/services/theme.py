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

DEFAULT_FONT_STACKS = {
	"ui": '"Manrope", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
	"display": '"Fraunces", "Iowan Old Style", Palatino, Georgia, serif',
	"mono": 'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace',
}

DEFAULT_MARK = "/assets/ascra_theme/images/ascra-mark.svg"
DEFAULT_SIDEBAR_MARK = "/assets/ascra_theme/images/ascra-mark-sidebar.svg"

DEFAULT_LOGIN_HIGHLIGHTS = [
	"Production planning and shop-floor control",
	"General ledger, AP/AR, and financial reporting",
	"Inventory, warehousing, and stock movements",
	"Purchasing, suppliers, and cost tracking",
]

DEFAULT_LOGIN_PILLARS = [
	{
		"icon": "cog-loop",
		"label": "Manufacturing",
		"desc": "Work orders, BOMs, and shop-floor execution",
	},
	{
		"icon": "text-box",
		"label": "Finance",
		"desc": "Ledger, payables, receivables, and reporting",
	},
	{
		"icon": "document-list",
		"label": "Inventory",
		"desc": "Stock levels, warehouses, and fulfillment",
	},
]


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


def get_font_stacks(settings=None) -> dict[str, str]:
	stacks = dict(DEFAULT_FONT_STACKS)
	if not settings:
		settings = get_settings()
	if not settings:
		return stacks

	for row in settings.get("fonts") or []:
		usage = (row.usage or "").strip().lower()
		family = _sanitize_font_family(row.family)
		if not family:
			continue
		quoted = f'"{family}"'
		if usage == "ui":
			stacks["ui"] = f'{quoted}, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
		elif usage == "display":
			stacks["display"] = f'{quoted}, "Iowan Old Style", Palatino, Georgia, serif'
		elif usage == "mono":
			stacks["mono"] = f'{quoted}, ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace'

	return stacks


def get_brand_logo(settings=None, *, for_login=False) -> str:
	settings = settings or get_settings()
	if not settings:
		return DEFAULT_MARK if for_login else DEFAULT_SIDEBAR_MARK
	if for_login:
		return settings.get("login_logo") or settings.get("sidebar_logo") or DEFAULT_MARK
	return settings.get("sidebar_logo") or settings.get("login_logo") or DEFAULT_SIDEBAR_MARK


def get_app_title(settings=None) -> str:
	settings = settings or get_settings()
	if settings and settings.get("app_title"):
		return settings.app_title
	return frappe.get_website_settings("app_name") or frappe.local.site or "ERP"


def get_tagline(settings=None) -> str:
	settings = settings or get_settings()
	return (settings.get("tagline") if settings else None) or ""


def get_login_highlights(settings=None) -> list[str]:
	settings = settings or get_settings()
	raw = settings.get("login_highlights") if settings else None
	if raw:
		return [line.strip() for line in raw.splitlines() if line.strip()]
	return list(DEFAULT_LOGIN_HIGHLIGHTS)


def get_login_panel_badge(settings=None) -> str:
	settings = settings or get_settings()
	return (settings.get("login_panel_badge") if settings else None) or ""


def get_login_pillars(settings=None) -> list[dict]:
	return list(DEFAULT_LOGIN_PILLARS)


def get_login_headline(settings=None) -> str:
	settings = settings or get_settings()
	if settings and settings.get("login_hero_headline"):
		return settings.login_hero_headline
	return _("Unified ERP for manufacturing and finance")


def get_login_hero_subtext(settings=None) -> str:
	settings = settings or get_settings()
	if settings and settings.get("login_hero_subtext"):
		return settings.login_hero_subtext
	return _("Production, inventory, accounting, and procurement — connected in one workspace.")


def get_login_context(settings=None) -> dict:
	settings = settings or get_settings()
	app_title = get_app_title(settings)
	return {
		"app_title": app_title,
		"tagline": get_tagline(settings),
		"brand_logo": get_brand_logo(settings, for_login=True),
		"login_headline": get_login_headline(settings),
		"login_hero_subtext": get_login_hero_subtext(settings),
		"login_heading": (settings.get("login_heading") if settings else None) or _("Welcome back"),
		"login_subtitle": (settings.get("login_subtitle") if settings else None)
		or _("Sign in to your workspace."),
		"login_highlights": get_login_highlights(settings),
		"login_pillars": get_login_pillars(settings),
		"login_panel_badge": get_login_panel_badge(settings),
	}


def get_boot_payload() -> dict:
	settings = get_settings()
	tokens = get_tokens()
	fonts = get_font_stacks(settings)
	css_vars = tokens_to_css_vars(tokens)
	css_vars["--ascra-font"] = fonts["ui"]
	css_vars["--ascra-display"] = fonts["display"]
	css_vars["--ascra-mono"] = fonts["mono"]

	return {
		"tokens": tokens,
		"css_vars": css_vars,
		"fonts": fonts,
		"app_title": get_app_title(settings),
		"tagline": get_tagline(settings),
		"sidebar_logo": settings.get("sidebar_logo") if settings else None,
		"login_logo": settings.get("login_logo") if settings else None,
		"brand_logo": get_brand_logo(settings),
		"favicon": settings.get("favicon_image") if settings else DEFAULT_MARK,
		"login_heading": (settings.get("login_heading") if settings else None) or _("Welcome back"),
		"login_subtitle": (settings.get("login_subtitle") if settings else None)
		or _("Sign in to your workspace."),
		"login_highlights": get_login_highlights(settings),
		"login_panel_badge": get_login_panel_badge(settings),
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

	for row in doc.get("fonts") or []:
		family = _sanitize_font_family(row.family)
		if row.family and not family:
			frappe.throw(_("Font family contains invalid characters."))


def on_settings_update(doc, method=None):
	cache_delete(CACHE_KEY)
	frappe.publish_realtime("ascra_theme_updated", get_boot_payload(), after_commit=True)


def reset_defaults():
	settings = frappe.get_doc(SETTINGS_DOCTYPE)
	settings.update(
		{
			"app_title": get_app_title(settings) or "ERP",
			"tagline": "",
			"primary_color": DEFAULT_TOKENS["primary"],
			"accent_color": DEFAULT_TOKENS["accent"],
			"background_color": DEFAULT_TOKENS["background"],
			"surface_color": DEFAULT_TOKENS["surface"],
			"ink_color": DEFAULT_TOKENS["ink"],
			"login_heading": _("Welcome back"),
			"login_subtitle": _("Sign in to your workspace."),
			"login_highlights": "\n".join(DEFAULT_LOGIN_HIGHLIGHTS),
			"login_panel_badge": _("Manufacturing ERP"),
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


def _sanitize_font_family(value: str | None) -> str:
	if not value:
		return ""
	cleaned = value.strip().replace('"', "").replace("'", "")
	if not cleaned or any(char in cleaned for char in (";", "{", "}", "<", ">")):
		return ""
	return cleaned
