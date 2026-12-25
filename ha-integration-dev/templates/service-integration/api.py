"""API client for My Service.

Replace this with your service library. The library must accept the shared
Home Assistant web session.
"""
from __future__ import annotations

from typing import Any

import aiohttp

from .const import API_URL

REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=10)


class MyApiError(Exception):
    """Base error of the client."""


class MyConnectionError(MyApiError):
    """The API cannot be reached or returned an unusable answer."""


class MyAuthError(MyApiError):
    """The API rejected the API key."""


class MyServiceClient:
    """Client for the API."""

    def __init__(self, api_key: str, session: aiohttp.ClientSession) -> None:
        """Initialize the client."""
        self._api_key = api_key
        self._session = session

    async def async_get_account(self) -> dict[str, Any]:
        """Return the account, with a stable "id" and a "name"."""
        return await self._async_request("GET", "account")

    async def async_get_data(self, device_id: str, data_type: str) -> dict[str, Any]:
        """Return the status, history or configuration of a device."""
        return await self._async_request("GET", f"devices/{device_id}/{data_type}")

    async def async_query(self, device_id: str, query: str | None) -> dict[str, Any]:
        """Query the status of a device."""
        return await self._async_request(
            "POST", f"devices/{device_id}/query", json={"query": query}
        )

    async def async_execute(
        self, device_id: str, action: str, parameters: dict[str, Any]
    ) -> None:
        """Execute an action on a device."""
        await self._async_request(
            "POST",
            f"devices/{device_id}/actions/{action}",
            json={"parameters": parameters},
        )

    async def _async_request(
        self, method: str, path: str, **kwargs: Any
    ) -> dict[str, Any]:
        """Send a request."""
        try:
            async with self._session.request(
                method,
                f"{API_URL}/{path}",
                headers={"Authorization": f"Bearer {self._api_key}"},
                timeout=REQUEST_TIMEOUT,
                **kwargs,
            ) as response:
                if response.status in (401, 403):
                    raise MyAuthError("Invalid API key")
                response.raise_for_status()
                return await response.json()
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise MyConnectionError(str(err)) from err
