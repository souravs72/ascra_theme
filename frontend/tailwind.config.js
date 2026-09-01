import frappeUIPreset from "frappe-ui/tailwind";

export default {
	presets: [frappeUIPreset],
	content: [
		"./index.html",
		"./src/**/*.{vue,js,ts}",
		"./node_modules/frappe-ui/src/components/**/*.{vue,js,ts}",
	],
	theme: {
		extend: {
			fontFamily: {
				sans: ["Manrope", "ui-sans-serif", "system-ui"],
				display: ["Fraunces", "Georgia", "serif"],
			},
			colors: {
				ink: "#1B2436",
				ember: "#C45C26",
				parchment: "#F6F1E8",
				surface: "#FFFCF7",
			},
		},
	},
};
