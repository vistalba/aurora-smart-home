"""API client for My Media Player.

Replace this with your device library. The library must accept the shared
Home Assistant web session.
"""
from __future__ import annotations

from typing import Any

import aiohttp

REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=10)


class MyConnectionError(Exception):
    """The device cannot be reached or returned an unusable answer."""


class MyMediaPlayerClient:
    """Client for the device."""

    def __init__(self, host: str, session: aiohttp.ClientSession) -> None:
        """Initialize the client."""
        self._host = host
        self._session = session

    async def async_get_info(self) -> dict[str, Any]:
        """Return the device info, with "serial", "name" and "model"."""
        return await self._async_request("GET", "info")

    async def async_get_status(self) -> dict[str, Any]:
        """Return the playback status."""
        return await self._async_request("GET", "status")

    async def async_send_command(self, command: str, **kwargs: Any) -> None:
        """Send a command to the device."""
        await self._async_request("POST", f"command/{command}", json=kwargs)

    async def _async_request(
        self, method: str, path: str, **kwargs: Any
    ) -> dict[str, Any]:
        """Send a request."""
        try:
            async with self._session.request(
                method,
                f"http://{self._host}/api/{path}",
                timeout=REQUEST_TIMEOUT,
                **kwargs,
            ) as response:
                response.raise_for_status()
                return await response.json()
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise MyConnectionError(str(err)) from err
