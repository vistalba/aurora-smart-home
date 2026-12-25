"""DataUpdateCoordinator for Media Player Integration."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import MyConnectionError, MyMediaPlayerClient
from .const import DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)

type MyConfigEntry = ConfigEntry[MediaPlayerCoordinator]


class MediaPlayerCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator for fetching media player data."""

    config_entry: MyConfigEntry

    def __init__(self, hass: HomeAssistant, entry: MyConfigEntry) -> None:
        """Initialize coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=DEFAULT_SCAN_INTERVAL,
        )
        self.client = MyMediaPlayerClient(
            entry.data[CONF_HOST], async_get_clientsession(hass)
        )
        self.info: dict[str, Any] = {}

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch data from device."""
        try:
            if not self.info:
                self.info = await self.client.async_get_info()
            return await self.client.async_get_status()
        except MyConnectionError as err:
            # The coordinator logs this once, and marks the entity unavailable
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="cannot_connect",
            ) from err

    async def async_send_command(self, command: str, **kwargs: Any) -> None:
        """Send command to device, and tell the user when it fails."""
        try:
            await self.client.async_send_command(command, **kwargs)
        except MyConnectionError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="command_failed",
            ) from err
        await self.async_request_refresh()
