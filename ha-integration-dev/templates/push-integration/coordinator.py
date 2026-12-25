"""WebSocket coordinator for My Integration."""
from __future__ import annotations

import asyncio
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .api import MyConnectionError, MyPushClient
from .const import DOMAIN, RECONNECT_INTERVAL

_LOGGER = logging.getLogger(__name__)

type MyConfigEntry = ConfigEntry[PushCoordinator]


class PushCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """WebSocket coordinator for push updates."""

    config_entry: MyConfigEntry

    def __init__(self, hass: HomeAssistant, entry: MyConfigEntry) -> None:
        """Initialize coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=None,  # Push-based, no polling
        )
        self.data = {}
        self.client = MyPushClient(
            entry.data[CONF_HOST], async_get_clientsession(hass)
        )

    async def async_connect(self) -> None:
        """Connect to the device and listen in the background."""
        try:
            await self.client.async_connect()
        except MyConnectionError as err:
            raise ConfigEntryNotReady(
                translation_domain=DOMAIN,
                translation_key="cannot_connect",
            ) from err

        # Home Assistant cancels the task when the entry unloads
        self.config_entry.async_create_background_task(
            self.hass, self._async_listen(), f"{DOMAIN} listener"
        )

    async def _async_listen(self) -> None:
        """Receive updates and reconnect when the connection is lost."""
        try:
            while True:
                try:
                    async for message in self.client.async_messages():
                        self.async_set_updated_data({**self.data, **message})
                except MyConnectionError as err:
                    self._mark_unavailable(err)
                await self._async_reconnect()
        finally:
            await self.client.async_disconnect()

    def _mark_unavailable(self, err: Exception) -> None:
        """Mark the entities unavailable, and log it once."""
        if self.last_update_success:
            _LOGGER.info("Connection to the device lost: %s", err)
            self.last_update_success = False
            self.async_update_listeners()

    async def _async_reconnect(self) -> None:
        """Try to connect until it works."""
        while True:
            await asyncio.sleep(RECONNECT_INTERVAL)
            try:
                await self.client.async_connect()
            except MyConnectionError:
                continue
            _LOGGER.info("Connection to the device restored")
            self.async_set_updated_data(self.data)
            return
