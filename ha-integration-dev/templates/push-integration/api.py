"""WebSocket client for My Integration.

Replace this with your device library. The library must accept the shared
Home Assistant web session.
"""
from __future__ import annotations

from collections.abc import AsyncIterator
import json
import logging
from typing import Any

import aiohttp

_LOGGER = logging.getLogger(__name__)


class MyConnectionError(Exception):
    """The device cannot be reached or closed the connection."""


class MyPushClient:
    """Client that receives updates from the device."""

    def __init__(self, host: str, session: aiohttp.ClientSession) -> None:
        """Initialize the client."""
        self._host = host
        self._session = session
        self._ws: aiohttp.ClientWebSocketResponse | None = None

    async def async_connect(self) -> None:
        """Open the connection."""
        try:
            self._ws = await self._session.ws_connect(
                f"ws://{self._host}/ws", heartbeat=30
            )
        except (aiohttp.ClientError, TimeoutError) as err:
            raise MyConnectionError(str(err)) from err

    async def async_messages(self) -> AsyncIterator[dict[str, Any]]:
        """Yield updates, raise MyConnectionError when the connection ends."""
        if self._ws is None:
            raise MyConnectionError("Not connected")
        async for msg in self._ws:
            if msg.type is not aiohttp.WSMsgType.TEXT:
                continue
            try:
                data = json.loads(msg.data)
            except json.JSONDecodeError:
                _LOGGER.debug("Ignored a message that is not valid JSON")
                continue
            if isinstance(data, dict):
                yield data
        raise MyConnectionError("Connection closed")

    async def async_disconnect(self) -> None:
        """Close the connection."""
        if self._ws is not None:
            await self._ws.close()
            self._ws = None
