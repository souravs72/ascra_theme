from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase

from ascra_theme.api import get_theme
from ascra_theme.utils.colors import contrast_ratio, hex_to_rgb, is_valid_hex, tokens_to_css_vars
from ascra_theme.utils.errors import ok


class TestAscraThemeColors(FrappeTestCase):
	def test_hex_to_rgb(self):
		self.assertEqual(hex_to_rgb("#243056"), (36, 48, 86))

	def test_invalid_hex(self):
		self.assertFalse(is_valid_hex("blue"))
		self.assertFalse(is_valid_hex("#gg0000"))

	def test_css_vars_include_frappe_primary(self):
		css = tokens_to_css_vars({"primary": "#243056", "primary_hover": "#1A2342", "accent": "#C45C26"})
		self.assertEqual(css["--primary"], "#243056")
		self.assertIn("--ascra-primary-rgb", css)

	def test_ok_payload(self):
		payload = ok("Theme loaded", {"title": "Ascra"})
		self.assertTrue(payload["ok"])
		self.assertEqual(payload["data"]["title"], "Ascra")

	def test_ember_on_parchment_is_readable(self):
		self.assertGreaterEqual(contrast_ratio("#C45C26", "#F6F1E8"), 3.0)

	def test_get_theme_requires_permission(self):
		frappe.set_user("Guest")
		with self.assertRaises(frappe.PermissionError):
			get_theme()

	def test_get_theme_for_system_manager(self):
		frappe.set_user("Administrator")
		with patch("ascra_theme.api._require_theme_read"):
			response = get_theme()
		self.assertTrue(response["ok"])
		self.assertIn("tokens", response["data"])
