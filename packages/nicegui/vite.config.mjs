import { resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import { quasar, transformAssetUrls } from "@quasar/vite-plugin";
import cssInjectedByJsPlugin from "vite-plugin-css-injected-by-js";

const packageRoot = fileURLToPath(new URL(".", import.meta.url));

export default defineConfig(({ mode }) => {
  return {
    plugins: [
      vue({
        template: { transformAssetUrls },
      }),
      quasar({}),
      cssInjectedByJsPlugin({
        jsAssetsFilterFunction: (chunk) =>
          chunk.fileName === "waterfall.js" ||
          chunk.fileName === "waterfall_with_toolbar.js",
      }),
    ],
    resolve: {
      dedupe: ["maia-waterfall", "quasar", "vue"],
      alias: {
        ...(mode === "local-source"
          ? {
              "maia-waterfall-vue/src/Waterfall.vue": resolve(
                packageRoot,
                "../vue/src/Waterfall.vue",
              ),
              "maia-waterfall-vue/src/WaterfallWithToolbar.vue": resolve(
                packageRoot,
                "../vue/src/WaterfallWithToolbar.vue",
              ),
            }
          : {}),
      },
    },
    build: {
      cssCodeSplit: true,
      emptyOutDir: true,
      outDir: "./maia_waterfall_nicegui/components",
      lib: {
        entry: {
          waterfall: "./src/waterfall.js",
          waterfall_with_toolbar: "./src/waterfall_with_toolbar.js",
        },
        formats: ["es"],
        fileName: (format, entryName) => `${entryName}.js`,
        name: "maia_waterfall_nicegui",
      },
      minify: false,
      rolldownOptions: {
        external: ["vue"],
        output: {
          entryFileNames: `[name].js`,
          chunkFileNames: `_[name].js`,
          assetFileNames: `[name].[ext]`,
        },
      },
    },
  };
});
