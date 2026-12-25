"""My Integration with push updates."""
from __future__ import annotations

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .coordinator import MyConfigEntry, PushCoordinator

PLATFORMS: list[Platform] = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: MyConfigEntry) -> bool:
    """Set up My Integration from a config entry."""
    coordinator = PushCoordinator(hass, entry)
    # Raises ConfigEntryNotReady when the device cannot be reached
    await coordinator.async_connect()

    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: MyConfigEntry) -> bool:
    """Unload a config entry."""
    # The coordinator registered its own cleanup with entry.async_on_unload
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
