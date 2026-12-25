"""Binary Sensor platform for Webhook Integration."""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.util import dt as dt_util

from . import MyConfigEntry
from .const import WEBHOOK_ID_KEY
from .entity import WebhookEntity

# The webhook pushes the data, so updates need no limit
PARALLEL_UPDATES = 0

# Consider webhook "connected" if received data in last 5 minutes
TIMEOUT = timedelta(minutes=5)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MyConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up binary sensors from config entry."""
    async_add_entities([WebhookConnectivitySensor(entry)])


class WebhookConnectivitySensor(WebhookEntity, BinarySensorEntity):
    """Binary sensor for webhook connectivity."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_translation_key = "connected"

    def __init__(self, entry: MyConfigEntry) -> None:
        """Initialize sensor."""
        super().__init__(entry, "connectivity")

    @property
    def is_on(self) -> bool:
        """Return True if webhook recently received data."""
        last_update = self._entry.runtime_data.last_update
        return last_update is not None and dt_util.utcnow() - last_update < TIMEOUT

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra attributes."""
        last_update = self._entry.runtime_data.last_update
        return {
            "webhook_url": f"/api/webhook/{self._entry.data[WEBHOOK_ID_KEY]}",
            "last_update": last_update.isoformat() if last_update else None,
        }

    async def async_added_to_hass(self) -> None:
        """When entity is added to hass."""
        await super().async_added_to_hass()
        # Periodically check connectivity status
        self.async_on_remove(
            async_track_time_interval(
                self.hass, self._check_connectivity, timedelta(seconds=60)
            )
        )

    @callback
    def _check_connectivity(self, _: datetime) -> None:
        """Check if still connected."""
        self.async_write_ha_state()
