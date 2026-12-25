"""API client for My Integration.

Replace this with your device library. The library must accept the shared
Home Assistant web session.
"""
from __future__ import annotations

from typing import Any

import aiohttp

REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=10)


class MyApiError(Exception):
    """Base error of the client."""


class MyConnectionError(MyApiError):
    """The API cannot be reached or returned an unusable answer."""


class MyAuthError(MyApiError):
    """The API rejected the credentials."""


class MyClient:
    """Client for the API."""

    def __init__(
        self, host: str, api_key: str, session: aiohttp.ClientSession
    ) -> None:
        """Initialize the client."""
        self._host = host
        self._api_key = api_key
        self._session = session

    async def async_get_account(self) -> dict[str, Any]:
        """Return the account, with a stable "id" and a "name"."""
        return await self._async_get("account")

    async def async_get_status(self) -> dict[str, Any]:
        """Return the current values."""
        return await self._async_get("status")

    async def _async_get(self, path: str) -> dict[str, Any]:
        """Send a GET request."""
        try:
            async with self._session.get(
                f"https://{self._host}/api/{path}",
                headers={"Authorization": f"Bearer {self._api_key}"},
                timeout=REQUEST_TIMEOUT,
            ) as response:
                if response.status in (401, 403):
                    raise MyAuthError("Invalid credentials")
                response.raise_for_status()
                return await response.json()
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise MyConnectionError(str(err)) from err
