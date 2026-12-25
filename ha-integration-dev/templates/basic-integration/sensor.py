"""Sensor platform for My Integration."""
from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import MyConfigEntry
from .api import MyConnectionError
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

# Every entity asks the device itself, so send one request at a time
PARALLEL_UPDATES = 1

# Fixed by the developer to fit the data, not a user option
SCAN_INTERVAL = timedelta(minutes=1)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MyConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up sensor platform."""
    async_add_entities([MySensor(entry)], update_before_add=True)


class MySensor(SensorEntity):
    """My sensor."""

    _attr_has_entity_name = True
    _attr_translation_key = "status"

    def __init__(self, entry: MyConfigEntry) -> None:
        """Initialize sensor."""
        self._client = entry.runtime_data
        self._unavailable_logged = False
        self._attr_unique_id = f"{entry.unique_id}_status"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, str(entry.unique_id))},
            name=entry.title,
            manufacturer="Example Corp",
        )

    async def async_update(self) -> None:
        """Fetch the latest status."""
        try:
            status = await self._client.async_get_status()
        except MyConnectionError as err:
            self._attr_available = False
            if not self._unavailable_logged:
                _LOGGER.info("The device is unavailable: %s", err)
                self._unavailable_logged = True
            return

        self._attr_available = True
        self._attr_native_value = status.status
        if self._unavailable_logged:
            _LOGGER.info("The device is available again")
            self._unavailable_logged = False
