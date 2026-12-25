"""Base entity for Webhook Integration."""
from __future__ import annotations

from homeassistant.const import CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity

from . import MyConfigEntry
from .const import DOMAIN


class WebhookEntity(Entity):
    """Entity that updates when the webhook receives data."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, entry: MyConfigEntry, key: str) -> None:
        """Initialize the entity."""
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.data[CONF_NAME],
            manufacturer="Webhook",
            model="Webhook Receiver",
        )

    async def async_added_to_hass(self) -> None:
        """Subscribe to updates, and unsubscribe when the entity is removed."""
        await super().async_added_to_hass()
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass,
                f"{DOMAIN}_{self._entry.entry_id}_update",
                self._handle_update,
            )
        )

    @callback
    def _handle_update(self) -> None:
        """Handle data update."""
        self.async_write_ha_state()
