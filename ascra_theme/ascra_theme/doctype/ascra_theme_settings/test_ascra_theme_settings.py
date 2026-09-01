import frappe
from frappe.tests.utils import FrappeTestCase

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
