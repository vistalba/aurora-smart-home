"""Binary sensor platform for My Smart Hub."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import HubDevice
from .coordinator import MyHubConfigEntry, MyHubCoordinator
from .entity import MyHubEntity

# The coordinator fetches the data, so updates need no limit
PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class MyHubBinarySensorEntityDescription(BinarySensorEntityDescription):
    """Describes My Hub binary sensor entity."""

    value_fn: Callable[[HubDevice], bool]
    exists_fn: Callable[[HubDevice], bool] = lambda _: True


BINARY_SENSOR_DESCRIPTIONS: tuple[MyHubBinarySensorEntityDescription, ...] = (
    MyHubBinarySensorEntityDescription(
        key="motion",
        device_class=BinarySensorDeviceClass.MOTION,
        value_fn=lambda device: device.sensors.get("motion", False),
        exists_fn=lambda device: "motion" in device.sensors,
    ),
    MyHubBinarySensorEntityDescription(
        key="door",
        device_class=BinarySensorDeviceClass.DOOR,
        value_fn=lambda device: device.sensors.get("door", False),
        exists_fn=lambda device: "door" in device.sensors,
    ),
    MyHubBinarySensorEntityDescription(
        key="online",
        translation_key="online",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        value_fn=lambda device: device.online,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MyHubConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up binary sensor platform."""
    coordinator = entry.runtime_data

    @callback
    def async_add_devices(device_ids: set[str]) -> None:
        """Add the entities of devices that are new."""
        async_add_entities(
            MyHubBinarySensor(coordinator, device_id, description)
            for device_id in device_ids
            for description in BINARY_SENSOR_DESCRIPTIONS
            if description.exists_fn(coordinator.data[device_id])
        )

    coordinator.async_add_device_listener(async_add_devices)


class MyHubBinarySensor(MyHubEntity, BinarySensorEntity):
    """Binary sensor entity for My Smart Hub."""

    entity_description: MyHubBinarySensorEntityDescription

    def __init__(
        self,
        coordinator: MyHubCoordinator,
        device_id: str,
        description: MyHubBinarySensorEntityDescription,
    ) -> None:
        """Initialize binary sensor."""
        super().__init__(coordinator, device_id)
        self.entity_description = description
        self._attr_unique_id = f"{device_id}_{description.key}"

    @property
    def is_on(self) -> bool:
        """Return binary sensor state."""
        return self.entity_description.value_fn(self.device)
