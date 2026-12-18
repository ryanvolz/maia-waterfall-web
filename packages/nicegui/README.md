# maia_waterfall_nicegui

## Installation

```sh
pip install maia_waterfall_nicegui
```

or with [uv](https://github.com/astral-sh/uv):

```sh
uv add maia_waterfall_nicegui
```

## Demo app

The package includes a demonstration application that plays back pseudorandom noise, or the data source can be changed from the user interface to a websocket spectrum source (see below) or an MQTT spectrum source (see [mqtt_spectra](../../examples/mqtt_spectra) example).

Run the demo in your Python environment with `maia_waterfall_nicegui` installed with:

```sh
python -m maia_waterfall_nicegui
```

Alternatively, if you have [pixi](https://pixi.prefix.dev) installed and have cloned this repository, run the `nicegui-app` task from the repository directory:

```sh
pixi run nicegui-app
```

## Using the Waterfall components

The package exports two NiceGUI elements:

- `Waterfall` displays the waterfall and spectrum without built-in controls.
- `WaterfallWithToolbar` adds a toolbar for interacting with the display.

Both accept the same keyword-only configuration arguments (and `WaterfallWithToolbar` accepts a few additional toolbar-specific arguments). For example, configure the number of frequency bins and time history rows, axis metadata, and display range when creating an element:

```python
from maia_waterfall_nicegui import Waterfall, WaterfallWithToolbar
from nicegui import ui


@ui.page("/")
def page():
    WaterfallWithToolbar(
        num_freq_samples=2048,
        num_time_samples=250,
        center_freq_hz=100e6,
        sample_rate_hz=10e6,
        spectrum_rate_hz=10,
        min_db=-80,
        max_db=0,
        averaging_count=1,
        colormap="turbo",
    )
```

Use `Waterfall` instead if you want to provide controls yourself or only need to set initial values from Python. All of the arguments can also be accessed and changed as attributes of the element object, and all of those attributes are bindable and can be connected to other NiceGUI values; the demo app shows binding the pause control to the spectrum producer.

To push data directly over the NiceGUI connection, call `put_spectrum` with linear power values. A one-dimensional array adds one spectrum; a two-dimensional array adds multiple spectra. Values are converted to 32-bit floats and converted to decibels relative to full scale (dBFS, with 1.0 as full scale) for display:

```python
import numpy as np
from maia_waterfall_nicegui import Waterfall
from nicegui import ui


@ui.page("/direct")
def direct_page():
    waterfall = Waterfall(num_freq_samples=4)
    waterfall.put_spectrum(np.array([1.0, 0.5, 0.25, 0.1]))
```

The above is only good as a mechanical example for calling `put_spectrum`. Typically one would want to do that continuously from an async thread as spectra are produced.

The `put_spectrum` method passes the data through NiceGUI's websocket connection as base64-encoded text and calls a Javascript function directly. To avoid the encoding overhead or connect the waterfall to an external data source, set `spectrum_url` to a WebSocket or MQTT data source instead; see the next section for setting up a WebSocket source within a NiceGUI application or [mqtt_spectra](../../examples/mqtt_spectra) for an example of an MQTT source.

## Streaming spectra over WebSockets

`Waterfall` can receive spectra over a WebSocket by setting its `spectrum_url` property. Register a `SpectrumWebSocketBroadcaster` instance's WebSocket handler with NiceGUI's app at the matching path, then call `broadcast` with each linear power spectrum:

```python
from maia_waterfall_nicegui import SpectrumWebSocketBroadcaster, Waterfall
from nicegui import app, ui

spectra = SpectrumWebSocketBroadcaster()
app.websocket("/spectra")(spectra.handle_websocket)


@ui.page("/")
def page():
    request_url = ui.context.client.request.url
    spectrum_url = request_url.replace(
        scheme="wss" if request_url.scheme == "https" else "ws",
        path="/spectra",
        query="",
        fragment="",
    )
    waterfall = Waterfall(spectrum_url=str(spectrum_url))
    # Set other Waterfall properties as needed.

async def publish_spectrum(linear_spectrum):
    await spectra.broadcast(linear_spectrum)
```

The broadcaster tracks connected clients and sends each spectrum as contiguous little-endian float32 binary data, as expected by the Waterfall client.

## Development

We recommend using [pixi](https://pixi.prefix.dev) for development.
It will automatically manage virtual environments and dependencies for you.

There are two environments related to the NiceGUI package. The `nicegui` environment contains the built (Conda) package and its dependencies, while the `nicegui-dev` environment contains the development dependencies and an editable installation of the `maia_waterfall_nicegui` package. The latter should be used for development, while the former can be used for testing a clean installation.

### Environments

There are two environments related to the nicegui package. The `nicegui` environment contains the `maia_waterfall_nicegui` Python package built from the conda recipe. It is useful for testing the package in its distributed form. The `nicegui-dev` environment is intended for development. It contains the development dependencies and an editable installation of the `maia_waterfall_nicegui` package.

This package uses the `maia-waterfall` node module from the `js` package and the `maia-waterfall-vue` node module from the `vue` package within this repository. For `maia-waterfall-vue`, the source (`src/`) files are used so this package can bundle everything on its own (which is why it needs `maia-waterfall` as well). For the conda recipe, these modules are supplied by depending on the `maia-waterfall-js` and `maia-waterfall-vue` conda packages and linking those global modules into the local `node_modules` directory within the build work directory. For the `nicegui-dev` environment, the `maia-waterfall` module is provided in the local `node_modules` directory through a link to the `js` pixi environment as specified in the `package.json`. The `maia-waterfall-vue` module, however, is supplied through an alias in the Vite config that points directly to the source files in the vue package directory. This allows Vite to monitor for changes in `maia-waterfall` and the `maia-waterfall-vue` source files and update accordingly.

### Workflow tasks

To run the example NiceGUI Waterfall app in development mode:
```sh
pixi run nicegui-dev
```

This will auto-reload when any changes are made to the Python source or Vue components. The Vue component sources live in `packages/vue/src` and are compiled as part of the NiceGUI frontend build. If changes are also made in the `packages/js` package to the Rust WebAssembly library, those will not be detected automatically while a `nicegui-dev` task is running. You will need to trigger a library rebuild by running:
```sh
pixi run build-nicegui-js
```

If you update the NiceGUI `package.json` file to add/remove frontend dependencies, update its lock file with:
```sh
pixi run lock-update-nicegui
```

If you update the `pyproject.toml` or `recipe.yaml` to add/remove dependencies, update the pixi lock file with:
```sh
pixi update -e nicegui -e nicegui-dev
```

To build `maia_waterfall_nicegui` Python wheel and sdist that will be placed in the `dist/` directory:
```sh
pixi run build-nicegui-wheel
```

## License

Licensed under either of

 * Apache License, Version 2.0
   ([LICENSE-APACHE](LICENSE-APACHE) or http://www.apache.org/licenses/LICENSE-2.0)
 * MIT license
   ([LICENSE-MIT](LICENSE-MIT) or http://opensource.org/licenses/MIT)

at your option.

## Contribution

Unless you explicitly state otherwise, any contribution intentionally submitted for inclusion in the work by you, as defined in the Apache-2.0 license, shall be dual licensed as above, without any additional terms or conditions.
