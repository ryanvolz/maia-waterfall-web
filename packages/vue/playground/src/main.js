import { createApp } from "vue";
import { Dialog, LocalStorage, Notify, Quasar, SessionStorage } from "quasar";

import "@quasar/extras/material-icons/material-icons.css";
import "quasar/src/css/index.sass";
import "./style.css";

import App from "./App.vue";

const app = createApp(App);
app.use(Quasar, {
  config: { dark: true },
  plugins: { Dialog, LocalStorage, Notify, SessionStorage },
});
app.mount("#app");
