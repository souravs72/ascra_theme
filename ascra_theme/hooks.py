app_name = "ascra_theme"
app_title = "Ascra Theme"
app_publisher = "Ascra Technologies"
app_description = "Ink & Ember desk, login, and portal theme for Frappe"
app_email = "hello@ascra.dev"
app_license = "mit"
app_logo_url = "/assets/ascra_theme/images/ascra-mark.svg"

app_include_css = [
	"/assets/ascra_theme/css/tokens.css",
	"/assets/ascra_theme/css/brand.css",
	"/assets/ascra_theme/css/desk.css?v=desk-3",
	"/assets/ascra_theme/css/operations.css?v=desk-3",
]
app_include_js = [
	"/assets/ascra_theme/vendor/iconify-icon.min.js",
	"/assets/ascra_theme/js/ascra_theme.js",
]

web_include_css = [
	"/assets/ascra_theme/css/tokens.css",
	"/assets/ascra_theme/css/brand.css",
	"/assets/ascra_theme/css/portal.css",
]
web_include_js = [
	"/assets/ascra_theme/vendor/iconify-icon.min.js",
	"/assets/ascra_theme/js/ascra_portal.js",
]

doctype_js = {"Workspace": "public/js/workspace_icon_picker.js"}

website_route_rules = [
	{"from_route": "/dashboard", "to_route": "portal_dashboard"},
	{"from_route": "/theme-studio", "to_route": "theme_studio"},
	{"from_route": "/theme-studio/<path:app_path>", "to_route": "theme_studio"},
]

portal_menu_items = [
	{"title": "Dashboard", "route": "/dashboard", "role": "Customer"},
]

website_context = {
	"favicon": "/assets/ascra_theme/images/ascra-mark.svg",
	"splash_image": "/assets/ascra_theme/images/ascra-mark.svg",
}

after_install = "ascra_theme.install.after_install"
after_migrate = "ascra_theme.install.after_migrate"
before_uninstall = "ascra_theme.install.before_uninstall"
boot_session = "ascra_theme.boot.boot_session"

doc_events = {
	"Ascra Theme Settings": {
		"validate": "ascra_theme.services.theme.validate_settings",
		"on_update": "ascra_theme.services.theme.on_settings_update",
	},
	"Workspace": {
		"validate": "ascra_theme.services.sidebar.validate_workspace_icon",
	},
}
