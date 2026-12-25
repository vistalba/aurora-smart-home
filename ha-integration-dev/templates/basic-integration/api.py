"""API client for My Integration.

Replace this with your device library. The library must accept the shared
Home Assistant web session.
"""
from __future__ import annotations

from dataclasses import dataclass

import aiohttp

REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=10)


class MyConnectionError(Exception):
    """The device cannot be reached or returned an unusable answer."""


@dataclass(frozen=True)
class DeviceStatus:
    """Status of the device."""

    serial: str
    name: str
    status: str


class MyClient:
    """Client for the device."""

    def __init__(self, host: str, session: aiohttp.ClientSession) -> None:
        """Initialize the client."""
        self._host = host
        self._session = session

    async def async_get_status(self) -> DeviceStatus:
        """Fetch the device status."""
        try:
            async with self._session.get(
                f"http://{self._host}/api/status", timeout=REQUEST_TIMEOUT
            ) as response:
                response.raise_for_status()
                data = await response.json()
            return DeviceStatus(
                serial=data["serial"], name=data["name"], status=data["status"]
            )
        except (aiohttp.ClientError, TimeoutError, KeyError, ValueError) as err:
            raise MyConnectionError(str(err)) from err
