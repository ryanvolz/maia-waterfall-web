import { resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import { quasar, transformAssetUrls } from "@quasar/vite-plugin";

const playgroundRoot = fileURLToPath(new URL(".", import.meta.url));
const packageRoot = resolve(playgroundRoot, "..");

export default defineConfig(({ mode }) => {
  return {
    root: playgroundRoot,
    plugins: [vue({ template: { transformAssetUrls } }), quasar({})],
    // Excluding maia-waterfall from optimizeDeps is a fix for an error importing WASM
    // see https://github.com/vitejs/vite/issues/24025
    optimizeDeps: {
      exclude: ["maia-waterfall"],
    },
    resolve: {
      dedupe: ["maia-waterfall", "quasar", "vue"],
      alias: {
        ...(mode === "local-package"
          ? {
              "maia-waterfall-vue": resolve(packageRoot, "src/index.js"),
            }
          : {}),
      },
    },
    server: {
      port: 5174,
      open: false,
    },
  };
});
