import { existsSync } from "node:fs";
import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import { quasar, transformAssetUrls } from "@quasar/vite-plugin";
import cssInjectedByJsPlugin from "vite-plugin-css-injected-by-js";

export default defineConfig({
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
  build: {
    cssCodeSplit: true,
    emptyOutDir: true,
    outDir: "./maia_waterfall_nicegui/components",
    lib: {
      entry: {
        waterfall: existsSync("./src/Waterfall.vue")
          ? "./src/Waterfall.vue"
          : "../vue/src/Waterfall.vue",
        waterfall_with_toolbar: existsSync("./src/WaterfallWithToolbar.vue")
          ? "./src/WaterfallWithToolbar.vue"
          : "../vue/src/WaterfallWithToolbar.vue",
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
});
