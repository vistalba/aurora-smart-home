"""Sensor platform for Webhook Integration."""
from __future__ import annotations

from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.typing import StateType

from . import MyConfigEntry
from .entity import WebhookEntity

# The webhook pushes the data, so updates need no limit
PARALLEL_UPDATES = 0

# The keys are read from the webhook data
SENSOR_DESCRIPTIONS: tuple[SensorEntityDescription, ...] = (
    SensorEntityDescription(
        key="value",
        translation_key="value",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="status",
        translation_key="status",
    ),
    SensorEntityDescription(
        key="count",
        translation_key="count",
        state_class=SensorStateClass.MEASUREMENT,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MyConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up sensors from config entry."""
    async_add_entities(
        WebhookSensor(entry, description) for description in SENSOR_DESCRIPTIONS
    )


class WebhookSensor(WebhookEntity, SensorEntity):
    """Sensor entity for webhook data."""

    def __init__(
        self, entry: MyConfigEntry, description: SensorEntityDescription
    ) -> None:
        """Initialize sensor."""
        super().__init__(entry, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> StateType:
        """Return sensor value, unknown until the webhook received it."""
        return self._entry.runtime_data.data.get(self.entity_description.key)
