frappe.ui.form.on("Ascra Theme Settings", {
	refresh(frm) {
		frm.add_custom_button(__("Open Theme Studio"), () => {
			window.open("/theme-studio", "_blank");
		});
		frm.add_custom_button(__("Reset theme defaults"), () => {
			frappe.confirm(__("Restore default colors and login copy?"), () => {
				frappe.call({
					method: "ascra_theme.api.reset_theme",
					freeze: true,
					callback() {
						frm.reload_doc();
						frappe.show_alert({ message: __("Theme restored"), indicator: "green" });
					},
				});
			});
		});
		render_preview(frm);
	},
	validate(frm) {
		const hex = /^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$/;
		["primary_color", "accent_color", "background_color", "surface_color", "ink_color"].forEach((field) => {
			const value = frm.doc[field];
			if (value && !hex.test(value)) {
				frappe.msgprint(__("{0} must be a hex color", [field]));
				frappe.validated = false;
			}
		});
	},
	primary_color: render_preview,
	accent_color: render_preview,
	background_color: render_preview,
	surface_color: render_preview,
	ink_color: render_preview,
	after_save(frm) {
		frappe.show_alert({ message: __("Theme saved. Reload Desk to see every surface."), indicator: "green" });
		render_preview(frm);
	},
});

function render_preview(frm) {
	const primary = frm.doc.primary_color || "#243056";
	const accent = frm.doc.accent_color || "#C45C26";
	const background = frm.doc.background_color || "#F6F1E8";
	const surface = frm.doc.surface_color || "#FFFCF7";
	const ink = frm.doc.ink_color || "#1B2436";
	const html = `
		<div style="display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;margin-top:8px;">
			${swatch("Ink", primary)}
			${swatch("Ember", accent)}
			${swatch("Parchment", background)}
			${swatch("Surface", surface)}
			${swatch("Text ink", ink)}
		</div>
		<div style="margin-top:16px;padding:16px;border-radius:12px;background:${background};border:1px solid ${primary}22;">
			<div style="display:flex;gap:12px;align-items:center;">
				<div style="width:140px;background:${ink};color:${surface};padding:12px;border-radius:10px;font-size:12px;">Sidebar</div>
				<div style="flex:1;background:${surface};border:1px solid ${primary}22;border-radius:10px;padding:12px;">
					<div style="font-weight:600;color:${ink};">${frappe.utils.escape_html(frm.doc.app_title || __("ERP"))}</div>
					<div style="font-size:12px;color:${accent};margin-top:4px;">${frappe.utils.escape_html(frm.doc.tagline || "")}</div>
					<button type="button" style="margin-top:10px;background:${accent};color:#fff;border:0;border-radius:8px;padding:6px 12px;">Primary action</button>
				</div>
			</div>
		</div>`;
	frm.get_field("preview_html").$wrapper.html(html);
}

function swatch(label, color) {
	return `<div style="border:1px solid #e4ddd2;border-radius:10px;overflow:hidden;background:#fffcf7;">
		<div style="height:42px;background:${color};"></div>
		<div style="padding:8px 10px;font-size:11px;color:#1b2436;">${label}<br><code>${color}</code></div>
	</div>`;
}
