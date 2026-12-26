from frappe.tests.utils import FrappeTestCase

from ascra_theme.services.theme import get_boot_payload
from ascra_theme.utils.colors import DEFAULT_TOKENS, contrast_ratio, is_valid_hex, normalize_hex


class TestAscraThemeSettings(FrappeTestCase):
	def test_defaults_are_valid_hex(self):
		for value in DEFAULT_TOKENS.values():
			self.assertTrue(is_valid_hex(value), value)

	def test_primary_contrasts_with_surface(self):
		ratio = contrast_ratio(DEFAULT_TOKENS["primary"], DEFAULT_TOKENS["surface"])
		self.assertGreaterEqual(ratio, 3.0)

	def test_normalize_short_hex(self):
		self.assertEqual(normalize_hex("#abc", "#000000"), "#aabbcc")

	def test_boot_payload_has_color_css_vars(self):
		payload = get_boot_payload()
		self.assertIn("tokens", payload)
		self.assertIn("css_vars", payload)
		self.assertIn("--ascra-ink", payload["css_vars"])
		self.assertIn("--ascra-background", payload["css_vars"])
		self.assertIn("--primary", payload["css_vars"])
