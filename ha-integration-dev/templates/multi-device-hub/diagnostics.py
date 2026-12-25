"""Diagnostics for My Smart Hub."""
from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_API_KEY, CONF_HOST
from homeassistant.core import HomeAssistant

from .coordinator import MyHubConfigEntry

TO_REDACT = {CONF_API_KEY, CONF_HOST, "id", "unique_id"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: MyHubConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for config entry."""
    coordinator = entry.runtime_data

    # Serialize devices
    devices_data = {}
    for device_id, device in coordinator.data.items():
        devices_data[device_id] = {
            "name": device.name,
            "model": device.model,
            "firmware": device.firmware,
            "online": device.online,
            "sensors": device.sensors,
            "switches": device.switches,
        }

    return {
        "entry": async_redact_data(entry.as_dict(), TO_REDACT),
        "hub_info": async_redact_data(coordinator.hub_info, TO_REDACT),
        "devices": devices_data,
        "last_update_success": coordinator.last_update_success,
    }
