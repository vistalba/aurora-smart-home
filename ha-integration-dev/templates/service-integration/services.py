"""Services for My Service Integration."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import ATTR_DEVICE_ID
from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
    callback,
)
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv

from .api import MyApiError, MyAuthError
from .const import (
    ATTR_ACTION,
    ATTR_CONFIG_ENTRY_ID,
    ATTR_DATA_TYPE,
    ATTR_PARAMETERS,
    ATTR_QUERY,
    DOMAIN,
    SERVICE_EXECUTE_ACTION,
    SERVICE_GET_DATA,
    SERVICE_QUERY_STATUS,
    _LOGGER,
)

if TYPE_CHECKING:
    from . import MyConfigEntry

# The device ID becomes part of a URL, so only accept safe characters
DEVICE_ID = vol.All(cv.string, vol.Match(r"^[a-zA-Z0-9_-]+$"))

# Service schemas
GET_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_CONFIG_ENTRY_ID): cv.string,
        vol.Required(ATTR_DEVICE_ID): DEVICE_ID,
        vol.Required(ATTR_DATA_TYPE, default="status"): vol.In(
            ["status", "history", "config"]
        ),
    }
)

QUERY_STATUS_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_CONFIG_ENTRY_ID): cv.string,
        vol.Required(ATTR_DEVICE_ID): DEVICE_ID,
        vol.Optional(ATTR_QUERY): cv.string,
    }
)

EXECUTE_ACTION_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_CONFIG_ENTRY_ID): cv.string,
        vol.Required(ATTR_DEVICE_ID): DEVICE_ID,
        vol.Required(ATTR_ACTION): vol.In(["restart", "refresh", "clear_cache"]),
        vol.Optional(ATTR_PARAMETERS): dict,
    }
)


def _async_get_entry(hass: HomeAssistant, call: ServiceCall) -> MyConfigEntry:
    """Return the loaded config entry the action targets.

    With Home Assistant 2026.3 or newer as the minimum version, use
    async_get_config_entry from homeassistant.helpers.service instead.
    """
    entry = hass.config_entries.async_get_entry(call.data[ATTR_CONFIG_ENTRY_ID])
    if entry is None or entry.domain != DOMAIN:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="entry_not_found",
        )
    if entry.state is not ConfigEntryState.LOADED:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="entry_not_loaded",
            translation_placeholders={"title": entry.title},
        )
    return entry


def _action_error(
    hass: HomeAssistant, entry: MyConfigEntry, err: MyApiError
) -> HomeAssistantError:
    """Return the error for the user, and start reauthentication if needed."""
    if isinstance(err, MyAuthError):
        entry.async_start_reauth(hass)
        return HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="invalid_auth",
        )
    return HomeAssistantError(
        translation_domain=DOMAIN,
        translation_key="cannot_connect",
    )


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    """Register the actions of the integration."""

    async def handle_get_data(call: ServiceCall) -> ServiceResponse:
        """Handle get_data action - returns data only."""
        entry = _async_get_entry(hass, call)
        device_id = call.data[ATTR_DEVICE_ID]
        data_type = call.data[ATTR_DATA_TYPE]

        try:
            data = await entry.runtime_data.async_get_data(device_id, data_type)
        except MyApiError as err:
            raise _action_error(hass, entry, err) from err

        return {
            "device_id": device_id,
            "data_type": data_type,
            "data": data,
        }

    async def handle_query_status(call: ServiceCall) -> ServiceResponse:
        """Handle query_status action - optional response."""
        entry = _async_get_entry(hass, call)
        device_id = call.data[ATTR_DEVICE_ID]
        query = call.data.get(ATTR_QUERY)

        try:
            status = await entry.runtime_data.async_query(device_id, query)
        except MyApiError as err:
            raise _action_error(hass, entry, err) from err

        # Return response only if caller expects it
        if call.return_response:
            return {
                "device_id": device_id,
                "query": query,
                "result": status,
            }
        return None

    async def handle_execute_action(call: ServiceCall) -> None:
        """Handle execute_action action - no response."""
        entry = _async_get_entry(hass, call)
        device_id = call.data[ATTR_DEVICE_ID]
        action = call.data[ATTR_ACTION]
        parameters: dict[str, Any] = call.data.get(ATTR_PARAMETERS, {})

        try:
            await entry.runtime_data.async_execute(device_id, action, parameters)
        except MyApiError as err:
            raise _action_error(hass, entry, err) from err

        _LOGGER.debug("Executed %s on device %s", action, device_id)

    # Register services with appropriate response modes

    # SupportsResponse.ONLY - Always returns data, used for queries
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_DATA,
        handle_get_data,
        schema=GET_DATA_SCHEMA,
        supports_response=SupportsResponse.ONLY,
    )

    # SupportsResponse.OPTIONAL - Returns data when requested
    hass.services.async_register(
        DOMAIN,
        SERVICE_QUERY_STATUS,
        handle_query_status,
        schema=QUERY_STATUS_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )

    # SupportsResponse.NONE (default) - Never returns data
    hass.services.async_register(
        DOMAIN,
        SERVICE_EXECUTE_ACTION,
        handle_execute_action,
        schema=EXECUTE_ACTION_SCHEMA,
        # supports_response=SupportsResponse.NONE is default
    )
