import logging
import traceback

import frappe

logger = frappe.logger("ascra_theme") or logging.getLogger("ascra_theme")


def log_error(title: str, message: str, exc: Exception | None = None):
	if exc:
		tb = traceback.format_exc()
		logger.error("%s - %s\n%s", title, message, tb)
		frappe.log_error(tb, title)
	else:
		logger.error("%s - %s", title, message)
		frappe.log_error(message, title)
