import frappe
from frappe.tests.utils import FrappeTestCase

from ascra_theme.services.sidebar import get_sidebar_pages, validate_workspace_icon, workspace_route
from ascra_theme.services.theme import (
	DEFAULT_LOGIN_HIGHLIGHTS,
	get_boot_payload,
	get_font_stacks,
	get_login_context,
	get_login_highlights,
)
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

	def test_boot_payload_has_font_css_vars(self):
		payload = get_boot_payload()
		self.assertIn("css_vars", payload)
		self.assertIn("--ascra-font", payload["css_vars"])
		self.assertIn("--ascra-display", payload["css_vars"])
		self.assertIn("fonts", payload)

	def test_default_font_stacks(self):
		stacks = get_font_stacks()
		self.assertIn("Manrope", stacks["ui"])
		self.assertIn("Fraunces", stacks["display"])

	def test_public_workspace_route(self):
		self.assertEqual(workspace_route({"title": "Selling", "public": 1}), "/app/selling")

	def test_private_workspace_route(self):
		self.assertEqual(workspace_route({"title": "My Space", "public": 0}), "/app/private/my-space")

	def test_sidebar_pages_shape(self):
		pages = get_sidebar_pages()
		self.assertIsInstance(pages, list)
		for page in pages:
			self.assertIn("route", page)
			self.assertIn("title", page)
			self.assertNotIn("cards", page)

	def test_valid_icon_name(self):
		doc = frappe._dict(ascra_animated_icon="home")
		validate_workspace_icon(doc)

	def test_login_context_has_erp_defaults(self):
		context = get_login_context()
		self.assertIn("login_heading", context)
		self.assertIn("login_pillars", context)
		self.assertEqual(len(context["login_pillars"]), 3)

	def test_login_highlights_fallback(self):
		highlights = get_login_highlights()
		self.assertEqual(highlights, DEFAULT_LOGIN_HIGHLIGHTS)

	def test_invalid_icon_name_raises(self):
		doc = frappe._dict(ascra_animated_icon="Home<script>")
		with self.assertRaises(frappe.ValidationError):
			validate_workspace_icon(doc)
