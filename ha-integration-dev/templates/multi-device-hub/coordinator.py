"""DataUpdateCoordinator for My Smart Hub."""
from __future__ import annotations

from collections.abc import Callable
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import HubDevice, MyHubApiError, MyHubAuthError, MyHubClient
from .const import _LOGGER, DEFAULT_SCAN_INTERVAL, DOMAIN

type MyHubConfigEntry = ConfigEntry[MyHubCoordinator]


class MyHubCoordinator(DataUpdateCoordinator[dict[str, HubDevice]]):
    """Coordinator for My Smart Hub."""

    config_entry: MyHubConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        client: MyHubClient,
        entry: MyHubConfigEntry,
    ) -> None:
        """Initialize coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=DEFAULT_SCAN_INTERVAL,
        )
        self.client = client
        self.hub_info: dict[str, Any] = {}

    async def _async_update_data(self) -> dict[str, HubDevice]:
        """Fetch data from API."""
        try:
            # Get hub info (less frequently if needed)
            if not self.hub_info:
                self.hub_info = await self.client.async_get_hub_info()

            devices = await self.client.async_get_devices()
        except MyHubAuthError as err:
            # Starts the reauthentication flow
            raise ConfigEntryAuthFailed(
                translation_domain=DOMAIN,
                translation_key="invalid_auth",
            ) from err
        except MyHubApiError as err:
            # The coordinator logs this once, and marks the entities unavailable
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="cannot_connect",
            ) from err

        data = {device.id: device for device in devices}
        self._remove_stale_devices(set(data))
        return data

    @callback
    def _remove_stale_devices(self, current: set[str]) -> None:
        """Remove devices the hub no longer lists.

        The hub returns the full list, so a missing device is really gone.
        """
        device_registry = dr.async_get(self.hass)
        keep = {(DOMAIN, device_id) for device_id in current}
        keep.add((DOMAIN, self.config_entry.entry_id))  # The hub itself
        for device in dr.async_entries_for_config_entry(
            device_registry, self.config_entry.entry_id
        ):
            if not device.identifiers & keep:
                device_registry.async_update_device(
                    device.id, remove_config_entry_id=self.config_entry.entry_id
                )

    @callback
    def async_add_device_listener(
        self, async_add_devices: Callable[[set[str]], None]
    ) -> None:
        """Call async_add_devices for current devices and for each new one."""
        known: set[str] = set()

        @callback
        def _async_check_devices() -> None:
            nonlocal known
            current = set(self.data)
            new = current - known
            # Forget removed devices, so they are added again when they return
            known = current
            if new:
                async_add_devices(new)

        _async_check_devices()
        self.config_entry.async_on_unload(
            self.async_add_listener(_async_check_devices)
        )
