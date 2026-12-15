import asyncio
import logging
import os

import numpy as np
from nicegui import app, background_tasks, binding, native, ui

from maia_waterfall_nicegui import SpectrumWebSocketBroadcaster, WaterfallWithToolbar

logger = logging.getLogger("maia_waterfall_nicegui.app")
logger.setLevel(os.environ.get("NICEGUI_MAIA_WATERFALL_LOG_LEVEL", "INFO"))
logger.propagate = False
_console_handler = logging.StreamHandler()
_console_handler.setLevel(logging.DEBUG)
logger.addHandler(_console_handler)

# Rate at which spectra are produced, which the waterfall also needs to be told
SPECTRUM_RATE_HZ = 10

spectra = SpectrumWebSocketBroadcaster()
app.websocket("/spectra")(spectra.handle_websocket)


class SpectrumPlayer:
    """Generates spectra for all waterfalls, which can be paused and resumed"""

    playing = binding.BindableProperty()

    def __init__(self) -> None:
        self.playing = True

    async def run(self) -> None:
        rng = np.random.default_rng()
        loop = asyncio.get_running_loop()
        period = 1 / SPECTRUM_RATE_HZ
        # Sleep until absolute deadlines on a regular grid instead of for a fixed
        # time after each spectrum, so that the time spent generating and sending
        # does not add to the interval and the real rate is SPECTRUM_RATE_HZ.
        deadline = loop.time()
        while not app.is_stopped:
            deadline += period
            delay = deadline - loop.time()
            if delay < -period:
                # More than one period behind (such as after a stall): continue
                # from now instead of sending the missed spectra in a burst
                deadline = loop.time()
                delay = 0
            await asyncio.sleep(max(delay, 0))
            if self.playing and spectra.has_connections:
                await spectra.broadcast(rng.normal(scale=1e-1, size=2048) ** 2)


player = SpectrumPlayer()
app.on_startup(lambda: background_tasks.create(player.run(), name="spectrum_player"))


@ui.page("/")
def root() -> None:
    ui.query(".nicegui-content").classes("p-0").style(
        "min-height: inherit; max-height: 0px"
    )

    if "waterfall" not in app.storage.user:
        app.storage.user["waterfall"] = {
            "num_freq_samples": 2048,
            "num_time_samples": 250,
        }

    waterfall_kwargs = app.storage.user["waterfall"]
    waterfall_kwargs["spectrum_url"] = str(
        ui.context.client.request.url.replace(
            scheme="wss" if ui.context.client.request.url.scheme == "https" else "ws",
            path="/spectra",
            query="",
            fragment="",
        )
    )
    try:
        with WaterfallWithToolbar(**waterfall_kwargs).bind_all_to(
            app.storage.user["waterfall"]
        ) as waterfall:
            waterfall.bind_attr(
                "paused",
                player,
                "playing",
                forward=lambda paused: not paused,
                backward=lambda playing: not playing,
            )
    except TypeError:
        del app.storage.user["waterfall"]
        raise RuntimeError(
            "Waterfall got invalid saved arguments. Storage has been cleared, try again."
        )
    waterfall.spectrum_rate_hz = SPECTRUM_RATE_HZ
    waterfall.sample_rate_hz = 10e6
    waterfall.center_freq_hz = 0

    logger.debug(f"Initial waterfall props: {waterfall.props}")
    if len(app.storage.user["waterfall"].change_handlers) < 2:
        app.storage.user["waterfall"].on_change(
            lambda e: logger.debug(f"Stored waterfall state: {e.sender}")
        )


def main(reload=False):
    ui.run(
        port=native.find_open_port(),
        reload=reload,
        storage_secret="maia-waterfall-nicegui-demo-app-secret-mpIMYOdUJQ",
        uvicorn_reload_includes="*.py,components/*.css,components/*.js",
        title="Maia Waterfall NiceGUI",
        favicon='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" height="24px" width="24px" fill="#1f1f1f"><path d="M2,18V16q0.95,0 1.41-0.5T5.35,15t1.94,0.5T8.65,16q0.95,0 1.41-0.5Q10.53,15 12,15q1.43,0 1.94,0.5T15.35,16q0.95,0 1.39-0.5T18.65,15t1.94,0.5T22,16v2q-1.42,0-1.94-0.5T18.65,17t-1.36,0.5T15.35,18q-1.43,0-1.94-0.5T12,17q-0.95,0-1.41,0.5T8.65,18T6.74,17.5T5.35,17T3.94,17.5Q3.48,18 2,18Zm0-4V12q0.95,0 1.41-0.5T5.35,11q1.42,0 1.91,0.5T8.65,12q0.95,0 1.41-0.5Q10.53,11 12,11q1.43,0 1.93,0.5T15.3,12q0.95,0 1.41-0.5T18.65,11q1.43,0 1.94,0.5T22,12v2q-1.47,0-1.96-0.5T18.65,13t-1.36,0.5T15.35,14q-1.43,0-1.94-0.5T12,13q-0.95,0-1.39,0.5T8.7,14T6.74,13.5T5.35,13T3.94,13.5T2,14Zm0-4V8Q2.95,8 3.41,7.5T5.35,7Q6.78,7 7.26,7.5T8.65,8Q9.6,8 10.06,7.5Q10.53,7 12,7q1.43,0 1.93,0.5T15.3,8q0.95,0 1.41-0.5T18.65,7q1.43,0 1.94,0.5T22,8v2q-1.47,0-1.96-0.5T18.65,9T17.29,9.5T15.35,10q-1.43,0-1.94-0.5T12,9q-0.95,0-1.39,0.5T8.7,10T6.74,9.5T5.35,9T3.94,9.5T2,10Z"/></svg>',
        dark=True,
    )


if __name__ in {"__main__", "__mp_main__"}:
    main(reload=True)
