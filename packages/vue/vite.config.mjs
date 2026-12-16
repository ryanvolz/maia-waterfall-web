import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import { quasar, transformAssetUrls } from "@quasar/vite-plugin";
import cssInjectedByJsPlugin from "vite-plugin-css-injected-by-js";

export default defineConfig({
  plugins: [
    vue({ template: { transformAssetUrls } }),
    quasar({}),
    cssInjectedByJsPlugin(),
  ],
  build: {
    outDir: "./dist",
    lib: {
      entry: "./src/index.js",
      formats: ["es"],
      fileName: "index",
    },
    minify: true,
    rolldownOptions: {
      external: ["vue", "quasar"],
    },
  },
});
