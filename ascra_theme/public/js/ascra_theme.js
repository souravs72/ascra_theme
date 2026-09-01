(function () {
	"use strict";

	frappe.provide("ascra_theme");

	ascra_theme._patch_timer = null;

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
		ascra_theme.bind_sidebar_logo_fallback();
		if (frappe.boot && frappe.boot.ascra_theme) {
			ascra_theme.apply_tokens(frappe.boot.ascra_theme);
		}
	};

	ascra_theme.bind_sidebar_logo_fallback = function () {
		document.querySelectorAll(".ascra-sidebar-logo[data-ascra-logo-fallback]").forEach((img) => {
			if (img.dataset.ascraFallbackBound) return;
			img.dataset.ascraFallbackBound = "1";
			const show_fallback = () => {
				img.style.display = "none";
				const fallback = img.parentElement && img.parentElement.querySelector(".ascra-sidebar-brand-fallback");
				if (fallback) fallback.hidden = false;
			};
			img.addEventListener("error", show_fallback);
			if (img.complete && img.naturalWidth === 0) show_fallback();
		});
	};

	ascra_theme.schedule_patches = function () {
		if (ascra_theme._patch_timer) {
			clearTimeout(ascra_theme._patch_timer);
		}
		ascra_theme._patch_timer = setTimeout(() => {
			ascra_theme._patch_timer = null;
			ascra_theme.run_patches();
		}, 75);
	};

	ascra_theme.get_route = function () {
		if (!frappe.get_route) return [];
		const route = frappe.get_route();
		return Array.isArray(route) ? route : [];
	};

	ascra_theme.run_patches = function () {
		try {
			document.body.classList.add("ascra-theme-active");
			$(".vertical-sidebar").removeClass("semi-nav");
			$("body").removeClass("sidebar-menu-opened");
			ascra_theme.highlight_active_route();
			ascra_theme.mutate_workspace_container();
			ascra_theme.inject_navbar_toggle();
			ascra_theme.patch_workspace_layout();
			ascra_theme.mutate_number_cards();
		} catch (error) {
			console.warn("[ascra_theme] desk patch skipped:", error);
		}
	};

	ascra_theme.patch_workspace_layout = function () {
		const route = ascra_theme.get_route();
		const is_workspace = !route.length || route[0] === "Workspaces";
		document.body.classList.toggle("ascra-workspace-view", is_workspace);
		if (is_workspace) {
			$(".layout-side-section, .sidebar-toggle-btn, .workspace-sidebar-skeleton").hide();
			$(".layout-main-section-wrapper").addClass("col-12 ascra-main-expanded");
		} else {
			$(".layout-side-section, .sidebar-toggle-btn, .workspace-sidebar-skeleton").show();
			$(".layout-main-section-wrapper").removeClass("col-12 ascra-main-expanded");
		}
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

		const app_title = frappe.boot?.ascra_theme?.app_title || "Ascra";
		const toggle_html = `
			<div class="ascra-header-controls">
				<span class="ascra-header-brand" title="${app_title}" aria-label="${app_title}">
					<img class="ascra-brand-mark" src="/assets/ascra_theme/images/ascra-mark-sidebar.svg" alt="" width="32" height="32">
				</span>
				<span class="header-toggle" title="${__("Toggle sidebar")}" role="button" tabindex="0">
					<iconify-icon icon="line-md:menu-fold-left"></iconify-icon>
				</span>
			</div>`;

		const $container = $(".navbar .container").first();
		if ($container.length) {
			$container.prepend(toggle_html);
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

		let matched = false;
		$(".main-nav > li > a").each(function () {
			const href = $(this).attr("href");
			if (href === current_route) {
				$(this).parent().addClass("active");
				matched = true;
			}
		});

		if (!matched && frappe.get_route) {
			const route = ascra_theme.get_route();
			if (route[0] === "Workspaces" && route[1]) {
				const slug = route[1].toLowerCase().replace(/\s+/g, "-");
				$(`.main-nav > li > a[href$="/${slug}"]`).parent().addClass("active");
				matched = true;
			} else if (!route.length || (route[0] === "Workspaces" && !route[1])) {
				$('.main-nav > li > a[href="/app/home"]').first().parent().addClass("active");
			}
		}

		if (!matched && current_route && current_route !== "/app") {
			$(".main-nav > li > a").each(function () {
				const href = $(this).attr("href");
				if (href && href !== "/app" && current_route.startsWith(href)) {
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

	$(document).on("click", ".open-mobile-menu", function (e) {
		e.preventDefault();
		$("body").toggleClass("sidebar-menu-opened");
	});

	$(document).ready(() => {
		ascra_theme.setup();
		const body = document.getElementById("body");
		if (body) {
			new MutationObserver(() => ascra_theme.schedule_patches()).observe(body, {
				childList: true,
				subtree: true,
			});
		}
	});

	$(document).on("app_ready page-change", () => ascra_theme.schedule_patches());

	// Recover if desk patches interrupted Application startup (frappe.app.logout missing)
	$(window).on("load", () => {
		setTimeout(() => {
			if (typeof frappe.app?.logout !== "function" && typeof frappe.start_app === "function") {
				try {
					frappe.start_app();
				} catch (error) {
					console.warn("[ascra_theme] unable to restore frappe.app:", error);
				}
			}
		}, 0);
	});

	if (frappe.realtime) {
		frappe.realtime.on("ascra_theme_updated", function (data) {
			ascra_theme.apply_tokens(data);
			frappe.show_alert({ message: __("Theme updated"), indicator: "green" });
		});
	}
})();
