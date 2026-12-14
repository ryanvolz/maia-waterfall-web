import asyncio
import logging
import os

import numpy as np
from fastapi import WebSocket, WebSocketDisconnect

logger = logging.getLogger("maia_waterfall_nicegui.spectrum_websocket")
logger.setLevel(os.environ.get("NICEGUI_MAIA_WATERFALL_LOG_LEVEL", "INFO"))
logger.propagate = False
_console_handler = logging.StreamHandler()
_console_handler.setLevel(logging.DEBUG)
logger.addHandler(_console_handler)


class SpectrumWebSocketBroadcaster:
    """Broadcast linear power spectra to Waterfall clients over WebSockets.

    Register :meth:`handle_websocket` with the app at the path used for the
    Waterfall's ``spectrum_url``, then call :meth:`broadcast` with each new
    spectrum.
    """

    def __init__(self) -> None:
        self._websockets: set[WebSocket] = set()

    @property
    def has_connections(self) -> bool:
        """Whether at least one Waterfall client is connected."""
        return bool(self._websockets)

    async def handle_websocket(self, websocket: WebSocket) -> None:
        """Accept a Waterfall WebSocket and track it until it disconnects."""
        await websocket.accept()
        self._websockets.add(websocket)
        logger.debug("Spectrum WebSocket connected: %s", websocket.client)
        try:
            # The client sends no messages, but receiving is needed to detect
            # when it disconnects.
            while (await websocket.receive())["type"] != "websocket.disconnect":
                pass
        except WebSocketDisconnect:
            pass
        finally:
            self._websockets.discard(websocket)
            logger.debug("Spectrum WebSocket disconnected: %s", websocket.client)

    async def broadcast(self, spectrum: np.ndarray) -> None:
        """Send a linear power spectrum to every connected Waterfall client.

        Spectra are transmitted as contiguous little-endian 32-bit floats, the
        binary format expected by the Waterfall client.
        """
        data = np.ascontiguousarray(spectrum, dtype="<f4").tobytes()
        websockets = list(self._websockets)
        results = await asyncio.gather(
            *(websocket.send_bytes(data) for websocket in websockets),
            return_exceptions=True,
        )
        for websocket, result in zip(websockets, results):
            if isinstance(result, Exception):
                # The endpoint will remove the socket when it observes that the
                # client disconnected.
                logger.debug(
                    "Failed to send spectrum to %s: %r", websocket.client, result
                )
