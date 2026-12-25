"""My Smart Hub integration."""
from __future__ import annotations

from homeassistant.const import CONF_API_KEY, CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import MyHubClient
from .const import DOMAIN, PLATFORMS
from .coordinator import MyHubConfigEntry, MyHubCoordinator


async def async_setup_entry(hass: HomeAssistant, entry: MyHubConfigEntry) -> bool:
    """Set up My Smart Hub from config entry."""
    client = MyHubClient(
        entry.data[CONF_HOST],
        entry.data[CONF_API_KEY],
        async_get_clientsession(hass),
    )

    # Raises ConfigEntryNotReady or ConfigEntryAuthFailed when the update fails
    coordinator = MyHubCoordinator(hass, client, entry)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator

    # Register hub device (parent of all child devices)
    device_registry = dr.async_get(hass)
    device_registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, entry.entry_id)},
        name=coordinator.hub_info.get("name", "My Hub"),
        manufacturer="My Hub Manufacturer",
        model=coordinator.hub_info.get("model", "Hub"),
        sw_version=coordinator.hub_info.get("firmware"),
        configuration_url=f"http://{entry.data[CONF_HOST]}",
    )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: MyHubConfigEntry) -> bool:
    """Unload config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
