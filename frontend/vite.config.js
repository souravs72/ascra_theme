import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import frappeui from "frappe-ui/vite";
import path from "path";
import { fileURLToPath } from "url";

const dirname = path.dirname(fileURLToPath(import.meta.url));

export default defineConfig({
	plugins: [
		frappeui({
			frappeProxy: false,
			jinjaBootData: false,
			lucideIcons: true,
			buildConfig: false,
		}),
		vue(),
	],
	resolve: {
		alias: {
			"@": path.resolve(dirname, "src"),
		},
	},
	server: {
		port: 8080,
		proxy: {
			"/api": "http://127.0.0.1:8000",
			"/assets": "http://127.0.0.1:8000",
		},
	},
	build: {
		outDir: "../ascra_theme/public/frontend",
		emptyOutDir: true,
		rollupOptions: {
			output: {
				entryFileNames: "assets/theme-studio.js",
				chunkFileNames: "assets/[name].js",
				assetFileNames: "assets/theme-studio[extname]",
			},
		},
	},
});
