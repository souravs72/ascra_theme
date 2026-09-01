(function () {
	"use strict";

	frappe.provide("ascra_theme");

	ascra_theme.apply_tokens = function (payload) {
		const vars = (payload && payload.css_vars) || {};
		const root = document.documentElement;
		Object.keys(vars).forEach((name) => {
			root.style.setProperty(name, vars[name]);
		});
		if (payload && payload.app_title) {
			document.title = payload.app_title;
		}
	};

	ascra_theme.setup = function () {
		document.body.classList.add("ascra-theme-active");
		if (frappe.boot && frappe.boot.ascra_theme) {
			ascra_theme.apply_tokens(frappe.boot.ascra_theme);
		}
		ascra_theme.run_patches();
	};

	ascra_theme.run_patches = function () {
		document.body.classList.add("ascra-theme-active");
		$(".vertical-sidebar").removeClass("semi-nav");
		$("body").removeClass("sidebar-menu-opened");
		ascra_theme.highlight_active_route();
		ascra_theme.mutate_workspace_container();
		ascra_theme.inject_navbar_toggle();
		ascra_theme.mutate_number_cards();
	};

	ascra_theme.mutate_number_cards = function () {
		$(".number-widget-box").each(function (index) {
			$(this).attr("data-color-index", index % 4);
		});
	};

	ascra_theme.inject_navbar_toggle = function () {
		if ($(".header-toggle").length) {
			$(".vertical-sidebar").removeClass("semi-nav");
			const collapsed = $("body").hasClass("sidebar-collapsed");
			$(".header-toggle iconify-icon").attr(
				"icon",
				collapsed ? "line-md:menu-fold-right" : "line-md:menu-fold-left"
			);
			return;
		}

		const toggle_html = `
			<div class="ascra-header-controls">
				<span class="ascra-header-brand" title="Ascra" aria-label="Ascra">
					<img class="ascra-brand-mark" src="/assets/ascra_theme/images/ascra-mark.svg" alt="" width="32" height="32">
				</span>
				<span class="header-toggle" title="Toggle sidebar" role="button" tabindex="0">
					<iconify-icon icon="line-md:menu-fold-left"></iconify-icon>
				</span>
			</div>`;

		const $header = $(".navbar .container, .navbar, .sticky-top").first();
		if ($header.length) {
			$header.prepend(toggle_html);
		}

		const sync_toggle_ui = function () {
			const collapsed = $("body").hasClass("sidebar-collapsed");
			$(".header-toggle iconify-icon").attr(
				"icon",
				collapsed ? "line-md:menu-fold-right" : "line-md:menu-fold-left"
			);
			$(".vertical-sidebar").removeClass("semi-nav");
		};

		const toggle_sidebar = function () {
			$("body").toggleClass("sidebar-collapsed");
			$("body").removeClass("sidebar-menu-opened");
			try {
				localStorage.setItem(
					"ascra_theme_sidebar_collapsed",
					$("body").hasClass("sidebar-collapsed") ? "1" : "0"
				);
			} catch (e) {}
			sync_toggle_ui();
		};

		$(document).on("click", ".header-toggle", toggle_sidebar);
		$(document).on("click", ".ascra-header-brand", function () {
			if ($("body").hasClass("sidebar-collapsed")) {
				toggle_sidebar();
			}
		});

		try {
			if (localStorage.getItem("ascra_theme_sidebar_collapsed") === "1") {
				$("body").addClass("sidebar-collapsed");
			}
		} catch (e) {}
		sync_toggle_ui();
	};

	ascra_theme.highlight_active_route = function () {
		const current_route = window.location.pathname;
		$(".main-nav > li").removeClass("active");
		$(`.main-nav > li > a[href="${current_route}"]`).parent().addClass("active");
		if (current_route && current_route !== "/app") {
			$(".main-nav > li > a").each(function () {
				const href = $(this).attr("href");
				if (href && current_route.startsWith(href) && href !== "/app") {
					$(this).parent().addClass("active");
				}
			});
		}
	};

	ascra_theme.mutate_workspace_container = function () {
		["#body > .content > .container", "#body > .content > .page-head > .container", ".page-body.container"].forEach(
			(selector) => {
				$(selector).removeClass("container").addClass("container-fluid");
			}
		);
	};

	["ListView", "FormView", "KanbanView", "ReportView", "GanttView", "Workspace"].forEach((name) => {
		const Orig = frappe.views[name];
		if (!Orig) return;
		frappe.views[name] = class extends Orig {
			make() {
				super.make();
				ascra_theme.run_patches();
			}
		};
	});

	$(document).ready(() => {
		ascra_theme.setup();
		new MutationObserver(() => ascra_theme.run_patches()).observe(document.body, {
			childList: true,
			subtree: true,
		});
	});

	$(document).on("app_ready page-change", () => ascra_theme.run_patches());

	if (frappe.realtime) {
		frappe.realtime.on("ascra_theme_updated", function (data) {
			ascra_theme.apply_tokens(data);
			frappe.show_alert({ message: __("Theme updated"), indicator: "green" });
		});
	}
})();
