# maia-waterfall-vue

Vue components for the maia-waterfall display. The `maia-waterfall-vue` ES module currently exports:

- `Waterfall` for the display without a built-in toolbar.
- `WaterfallWithToolbar` for the display and its Quasar controls.

The module bundles the WASM library found in the [maia-waterfall-js](../js) package and so does not need it as a dependency.

(The Vue component sources are used directly by the nicegui and widget packages as part of their own frontend builds. They do not depend on the bundled `maia-waterfall-vue` package.)

## Using the components

A Vue app should install Quasar and register the Quasar plugins used by the components. The toolbar uses Quasar UI components and Dialog; the components also use LocalStorage, SessionStorage, and Notify. The app must import the Quasar stylesheet and an icon font supported by the selected Quasar icon set.

```js
import { createApp } from "vue";
import { Dialog, LocalStorage, Notify, Quasar, SessionStorage } from "quasar";
import "@quasar/extras/material-icons/material-icons.css";
import "quasar/src/css/index.sass";
import App from "./App.vue";

const app = createApp(App);
app.use(Quasar, {
  plugins: { Dialog, LocalStorage, Notify, SessionStorage },
});
app.mount("#app");
```

See [`playground/`](./playground) for a complete example and the component props/events.

## Development

### Application for testing

The `playground/` app is a standalone Vue + Quasar application for developing and manually testing the components. It fills the page with `WaterfallWithToolbar` but intentionally does not produce spectra; connect an external source through the toolbar, for example using the repository's [`mqtt_spectra`](../../examples/mqtt_spectra) example.

From the repository root, run the `vue-dev` task (in the `vue-dev` Pixi environment):

```sh
pixi run vue-dev
```

Vite serves the playground locally and hot-reloads changes to the app and component sources. The app uses the same Quasar setup expected of a Vue host: install Quasar on the Vue app, register the Dialog, LocalStorage, Notify, and SessionStorage plugins, and import Quasar's CSS and the Material Icons styles.

### Environments

There are two environments related to the vue package. The `vue` environment contains the `maia-waterfall-vue` node module built from the conda recipe and globally installed in the environment prefix. It is useful for testing the package in its distributed form. The `vue-dev` environment is intended for development.

This package uses the `maia-waterfall` node module from the `js` package within this repository. For the conda recipe, the `maia-waterfall` module is supplied by depending on the `maia-waterfall-js` conda package and linking that global module into the local `node_modules` directory within the build work directory. For the `vue-dev` environment, the `maia-waterfall` module is provided in the local `node_modules` directory through a link to the `js` pixi environment as specified in the `package.json`. This allows Vite to monitor for changes in `maia-waterfall` and update accordingly.

### Workflow tasks

To build the library artifact:

```sh
pixi run build-vue-js
```

To update the npm lockfile after changing `package.json`:

```sh
pixi run lock-update-vue
```

If you change the Conda recipe or Pixi package metadata, update the relevant Pixi environments with:

```sh
pixi update -e vue -e vue-dev
```

The root Pixi workspace also defines a Conda package for this package. Conda build/publish follows the repository's normal workflow:

```sh
pixi publish --target-dir dist
```

## License

Licensed under either of

 * Apache License, Version 2.0
   ([LICENSE-APACHE](LICENSE-APACHE) or http://www.apache.org/licenses/LICENSE-2.0)
 * MIT license
   ([LICENSE-MIT](LICENSE-MIT) or http://opensource.org/licenses/MIT)

at your option.

## Contribution

Unless you explicitly state otherwise, any contribution intentionally submitted for inclusion in this work, as defined in the Apache-2.0 license, shall be dual licensed as above, without any additional terms or conditions.
