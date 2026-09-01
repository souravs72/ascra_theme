(function () {
	"use strict";

	document.addEventListener("DOMContentLoaded", function () {
		document.body.classList.add("ascra-portal-active");
		document.querySelectorAll(".web-sidebar .sidebar-item a").forEach((link) => {
			if (link.querySelector("iconify-icon")) return;
			const label = (link.textContent || "").trim().toLowerCase();
			const map = {
				home: "home",
				dashboard: "gauge",
				orders: "document-list",
				invoices: "text-box",
				addresses: "map-marker",
				issues: "alert-circle",
				"my account": "account",
			};
			const icon = map[label] || "arrow-small-right";
			const mark = document.createElement("iconify-icon");
			mark.setAttribute("icon", `line-md:${icon}`);
			mark.setAttribute("width", "16");
			link.prepend(mark);
		});
	});
})();
