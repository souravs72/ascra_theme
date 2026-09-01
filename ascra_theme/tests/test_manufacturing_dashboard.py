from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase

from ascra_theme.services.manufacturing_dashboard import build_insight, get_capabilities


class TestManufacturingDashboard(FrappeTestCase):
	def test_insight_uses_critical_action(self):
		kpis = [{"key": "achievement", "value": 94, "display": "94"}]
		actions = [
			{"severity": "critical", "summary": "RM-204 short by 850 kg", "title": "Cannot start"},
			{"severity": "warning", "summary": "Line-02 rejection", "title": "Quality"},
		]
		self.assertEqual(build_insight(kpis, actions, "manager"), "RM-204 short by 850 kg")

	def test_insight_when_clear(self):
		kpis = [{"key": "achievement", "value": 94, "display": "94"}]
		self.assertIn("94%", build_insight(kpis, [], "manager"))

	def test_operator_clear_copy(self):
		self.assertIn("job cards", build_insight([], [], "operator").lower())

	def test_guest_is_rejected(self):
		frappe.set_user("Guest")
		from ascra_theme.api import get_manufacturing_operations

		with self.assertRaises(frappe.PermissionError):
			get_manufacturing_operations()

	def test_capabilities_without_doctypes(self):
		frappe.set_user("Administrator")
		with patch("ascra_theme.services.manufacturing_dashboard._can_read", return_value=False):
			caps = get_capabilities()
		self.assertFalse(caps["any"])
		self.assertEqual(caps["persona"], "observer")
