import frappe

PREFIX = "ascra_theme"


def cache_get(key: str):
	return frappe.cache().get_value(f"{PREFIX}:{key}")


def cache_set(key: str, value, expires_in_sec: int = 300):
	frappe.cache().set_value(f"{PREFIX}:{key}", value, expires_in_sec=expires_in_sec)


def cache_delete(key: str):
	frappe.cache().delete_value(f"{PREFIX}:{key}")
