app_name = "ascra_theme"
app_title = "Ascra Theme"
app_publisher = "Ascra Technologies"
app_description = "Color-only Desk theme for Frappe"
app_email = "hello@ascra.dev"
app_license = "mit"

app_include_css = [
	"/assets/ascra_theme/css/tokens.css?v=5",
	"/assets/ascra_theme/css/desk.css?v=5",
]
app_include_js = [
	"/assets/ascra_theme/js/ascra_theme.js?v=5",
]

web_include_css = [
	"/assets/ascra_theme/css/tokens.css?v=5",
	"/assets/ascra_theme/css/web.css?v=5",
]

after_install = "ascra_theme.install.after_install"
after_migrate = "ascra_theme.install.after_migrate"
before_uninstall = "ascra_theme.install.before_uninstall"
boot_session = "ascra_theme.boot.boot_session"

doc_events = {
	"Ascra Theme Settings": {
		"validate": "ascra_theme.services.theme.validate_settings",
		"on_update": "ascra_theme.services.theme.on_settings_update",
	},
}
