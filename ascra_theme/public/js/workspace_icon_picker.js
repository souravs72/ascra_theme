frappe.ui.form.on("Workspace", {
	refresh(frm) {
		AscraIconPicker.setup(frm);
	},
	onload(frm) {
		AscraIconPicker.setup(frm);
	},
});

const AscraIconPicker = {
	icons: [
		"home", "account", "document-list", "text-box", "alert-circle", "chat",
		"briefcase", "calendar", "cog", "star", "bell", "shield", "search",
		"gauge", "folder", "image", "lock", "key", "phone", "mail", "flag",
		"grid-3", "list", "navigation", "shopping-cart", "sun", "moon",
	],
	setup(frm) {
		const field = frm.fields_dict.ascra_animated_icon;
		if (!field || field.$wrapper.find(".btn-icon-picker").length) return;
		const $btn = $(`<button class="btn btn-xs btn-default btn-icon-picker" style="margin-left:8px;">
			<iconify-icon icon="line-md:search" width="14"></iconify-icon>
			<span style="margin-left:4px;">${__("Choose Icon")}</span>
		</button>`);
		field.$label_area.append($btn);
		$btn.on("click", (e) => {
			e.preventDefault();
			this.show_dialog(frm);
		});
	},
	show_dialog(frm) {
		const d = new frappe.ui.Dialog({
			title: __("Select Animated Icon"),
			fields: [
				{ label: __("Search Icons"), fieldname: "search", fieldtype: "Data" },
				{ label: __("Icons"), fieldname: "icon_grid", fieldtype: "HTML" },
			],
		});
		const render = (filter = "") => {
			let html = `<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(80px,1fr));gap:12px;max-height:420px;overflow:auto;padding:12px;">`;
			this.icons.filter((name) => name.includes(filter.toLowerCase())).forEach((icon) => {
				html += `<div class="icon-item text-center" data-icon="${icon}" style="padding:10px;border:1px solid var(--border-color);border-radius:8px;cursor:pointer;">
					<iconify-icon icon="line-md:${icon}" width="28" height="28"></iconify-icon>
					<div style="font-size:11px;margin-top:6px;">${icon}</div>
				</div>`;
			});
			html += `</div>`;
			d.get_field("icon_grid").$wrapper.html(html);
			d.get_field("icon_grid").$wrapper.find(".icon-item").on("click", function () {
				frm.set_value("ascra_animated_icon", $(this).attr("data-icon"));
				d.hide();
			});
		};
		d.fields_dict.search.$input.on("input", (e) => render(e.target.value));
		d.show();
		render();
	},
};
