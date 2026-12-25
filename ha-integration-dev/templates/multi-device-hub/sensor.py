"""Sensor platform for My Smart Hub."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE, EntityCategory, UnitOfTemperature
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.typing import StateType

from .api import HubDevice
from .coordinator import MyHubConfigEntry, MyHubCoordinator
from .entity import MyHubEntity

# The coordinator fetches the data, so updates need no limit
PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class MyHubSensorEntityDescription(SensorEntityDescription):
    """Describes My Hub sensor entity."""

    value_fn: Callable[[HubDevice], StateType]
    exists_fn: Callable[[HubDevice], bool] = lambda _: True


# These are named after their device class, which Home Assistant translates.
# Set translation_key when no device class fits.
SENSOR_DESCRIPTIONS: tuple[MyHubSensorEntityDescription, ...] = (
    MyHubSensorEntityDescription(
        key="temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        value_fn=lambda device: device.sensors.get("temperature"),
        exists_fn=lambda device: "temperature" in device.sensors,
    ),
    MyHubSensorEntityDescription(
        key="humidity",
        device_class=SensorDeviceClass.HUMIDITY,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=PERCENTAGE,
        value_fn=lambda device: device.sensors.get("humidity"),
        exists_fn=lambda device: "humidity" in device.sensors,
    ),
    MyHubSensorEntityDescription(
        key="battery",
        entity_category=EntityCategory.DIAGNOSTIC,
        device_class=SensorDeviceClass.BATTERY,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=PERCENTAGE,
        value_fn=lambda device: device.sensors.get("battery"),
        exists_fn=lambda device: "battery" in device.sensors,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MyHubConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up sensor platform."""
    coordinator = entry.runtime_data

    @callback
    def async_add_devices(device_ids: set[str]) -> None:
        """Add the entities of devices that are new."""
        async_add_entities(
            MyHubSensor(coordinator, device_id, description)
            for device_id in device_ids
            for description in SENSOR_DESCRIPTIONS
            if description.exists_fn(coordinator.data[device_id])
        )

    coordinator.async_add_device_listener(async_add_devices)


class MyHubSensor(MyHubEntity, SensorEntity):
    """Sensor entity for My Smart Hub."""

    entity_description: MyHubSensorEntityDescription

    def __init__(
        self,
        coordinator: MyHubCoordinator,
        device_id: str,
        description: MyHubSensorEntityDescription,
    ) -> None:
        """Initialize sensor."""
        super().__init__(coordinator, device_id)
        self.entity_description = description
        self._attr_unique_id = f"{device_id}_{description.key}"

    @property
    def native_value(self) -> StateType:
        """Return sensor value."""
        return self.entity_description.value_fn(self.device)
