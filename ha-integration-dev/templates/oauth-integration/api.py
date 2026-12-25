"""API client for My Integration.

Replace this with your service library. The library must accept the shared
Home Assistant web session.
"""
from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

import aiohttp

from .const import API_URL

REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=10)


class MyConnectionError(Exception):
    """The API cannot be reached or returned an unusable answer."""


class MyAuthError(Exception):
    """The API rejected the access token."""


class MyClient:
    """Client for the API."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        get_access_token: Callable[[], Awaitable[str]],
    ) -> None:
        """Initialize the client."""
        self._session = session
        self._get_access_token = get_access_token

    async def async_get_user(self) -> dict[str, Any]:
        """Return the user, with a stable "id" and a "name"."""
        return await self._async_get("me")

    async def async_get_status(self) -> dict[str, Any]:
        """Return the current values."""
        return await self._async_get("status")

    async def _async_get(self, path: str) -> dict[str, Any]:
        """Send a GET request."""
        token = await self._get_access_token()
        try:
            async with self._session.get(
                f"{API_URL}/{path}",
                headers={"Authorization": f"Bearer {token}"},
                timeout=REQUEST_TIMEOUT,
            ) as response:
                if response.status in (401, 403):
                    raise MyAuthError("Access token rejected")
                response.raise_for_status()
                return await response.json()
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise MyConnectionError(str(err)) from err
