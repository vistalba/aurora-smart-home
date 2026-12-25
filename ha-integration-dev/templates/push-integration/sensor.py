"""Sensor platform for My Integration."""
from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import MyConfigEntry, PushCoordinator

# The device pushes the data, so updates need no limit
PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MyConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up sensor platform."""
    async_add_entities([MyTemperatureSensor(entry.runtime_data)])


class MyTemperatureSensor(CoordinatorEntity[PushCoordinator], SensorEntity):
    """Temperature sensor."""

    # Named after the device class, which Home Assistant already translates
    _attr_has_entity_name = True
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS

    def __init__(self, coordinator: PushCoordinator) -> None:
        """Initialize sensor."""
        super().__init__(coordinator)
        entry = coordinator.config_entry
        # Prefer the serial number of the device if there is one
        self._attr_unique_id = f"{entry.entry_id}_temperature"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="Example Corp",
        )

    @property
    def native_value(self) -> float | None:
        """Return the state, unknown until the device sent a value."""
        return self.coordinator.data.get("temperature")
