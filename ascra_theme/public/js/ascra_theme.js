(function () {
	"use strict";

	frappe.provide("ascra_theme");

	ascra_theme.apply_tokens = function (payload) {
		const vars = (payload && payload.css_vars) || {};
		const root = document.documentElement;
		Object.keys(vars).forEach((name) => {
			root.style.setProperty(name, vars[name]);
		});
	};

	ascra_theme.ensure_full_width = function () {
		try {
			if (localStorage.container_fullwidth === undefined) {
				localStorage.container_fullwidth = "true";
			}
			if (localStorage.container_fullwidth === "true") {
				document.body.classList.add("full-width");
			}
		} catch (e) {}
	};

	$(document).ready(() => {
		ascra_theme.ensure_full_width();
		if (frappe.boot && frappe.boot.ascra_theme) {
			ascra_theme.apply_tokens(frappe.boot.ascra_theme);
		}
	});

	if (frappe.realtime) {
		frappe.realtime.on("ascra_theme_updated", function (data) {
			ascra_theme.apply_tokens(data);
			frappe.show_alert({ message: __("Colors updated"), indicator: "green" });
		});
	}
})();
