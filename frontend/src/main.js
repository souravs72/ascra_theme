import { createApp } from "vue";
import { FrappeUI, setConfig, frappeRequest, resourcesPlugin, pageMetaPlugin } from "frappe-ui";
import App from "./App.vue";
import "./index.css";

const app = createApp(App);
app.use(FrappeUI);
setConfig("resourceFetcher", frappeRequest);
app.use(resourcesPlugin);
app.use(pageMetaPlugin);
app.mount("#app");
