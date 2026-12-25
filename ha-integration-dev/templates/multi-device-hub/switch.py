"""Switch platform for My Smart Hub."""
from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.switch import (
    SwitchDeviceClass,
    SwitchEntity,
    SwitchEntityDescription,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import HubDevice, MyHubApiError
from .const import DOMAIN
from .coordinator import MyHubConfigEntry, MyHubCoordinator
from .entity import MyHubEntity

# One command at a time, adjust it to what the hub accepts
PARALLEL_UPDATES = 1


@dataclass(frozen=True, kw_only=True)
class MyHubSwitchEntityDescription(SwitchEntityDescription):
    """Describes My Hub switch entity."""

    switch_key: str
    exists_fn: Callable[[HubDevice], bool] = lambda _: True


SWITCH_DESCRIPTIONS: tuple[MyHubSwitchEntityDescription, ...] = (
    MyHubSwitchEntityDescription(
        key="power",
        translation_key="power",
        switch_key="power",
        device_class=SwitchDeviceClass.OUTLET,
        exists_fn=lambda device: "power" in device.switches,
    ),
    MyHubSwitchEntityDescription(
        key="night_light",
        translation_key="night_light",
        switch_key="night_light",
        exists_fn=lambda device: "night_light" in device.switches,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MyHubConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up switch platform."""
    coordinator = entry.runtime_data

    @callback
    def async_add_devices(device_ids: set[str]) -> None:
        """Add the entities of devices that are new."""
        async_add_entities(
            MyHubSwitch(coordinator, device_id, description)
            for device_id in device_ids
            for description in SWITCH_DESCRIPTIONS
            if description.exists_fn(coordinator.data[device_id])
        )

    coordinator.async_add_device_listener(async_add_devices)


class MyHubSwitch(MyHubEntity, SwitchEntity):
    """Switch entity for My Smart Hub."""

    entity_description: MyHubSwitchEntityDescription

    def __init__(
        self,
        coordinator: MyHubCoordinator,
        device_id: str,
        description: MyHubSwitchEntityDescription,
    ) -> None:
        """Initialize switch."""
        super().__init__(coordinator, device_id)
        self.entity_description = description
        self._attr_unique_id = f"{device_id}_{description.key}"

    @property
    def is_on(self) -> bool:
        """Return switch state."""
        return self.device.switches.get(self.entity_description.switch_key, False)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on switch."""
        await self._async_send(self.coordinator.client.async_turn_on)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off switch."""
        await self._async_send(self.coordinator.client.async_turn_off)

    async def _async_send(
        self, command: Callable[[str, str], Awaitable[None]]
    ) -> None:
        """Send a command, and tell the user when it fails."""
        try:
            await command(self._device_id, self.entity_description.switch_key)
        except MyHubApiError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="command_failed",
            ) from err
        await self.coordinator.async_request_refresh()
