"""Webhook Integration.

Custom integration that receives data via webhooks.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
import logging
from typing import Any

from aiohttp import web

from homeassistant.components import webhook
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.util import dt as dt_util

from .const import DOMAIN, WEBHOOK_ID_KEY

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.BINARY_SENSOR, Platform.SENSOR]


@dataclass
class WebhookData:
    """Data received by the webhook of one config entry."""

    data: dict[str, Any] = field(default_factory=dict)
    last_update: datetime | None = None


type MyConfigEntry = ConfigEntry[WebhookData]


async def async_setup_entry(hass: HomeAssistant, entry: MyConfigEntry) -> bool:
    """Set up from config entry."""
    entry.runtime_data = WebhookData()

    async def async_handle_webhook(
        hass: HomeAssistant,
        webhook_id: str,
        request: web.Request,
    ) -> web.Response:
        """Handle incoming webhook."""
        try:
            data = await request.json()
        except ValueError:
            data = None
        if not isinstance(data, dict):
            _LOGGER.debug("Received webhook data that is not a JSON object")
            return web.Response(status=400, text="Expected a JSON object")

        entry.runtime_data.data = data
        entry.runtime_data.last_update = dt_util.utcnow()

        # Notify entities
        async_dispatcher_send(hass, f"{DOMAIN}_{entry.entry_id}_update")

        # Fire event for automations
        hass.bus.async_fire(
            f"{DOMAIN}_received",
            {
                "webhook_id": webhook_id,
                "data": data,
            },
        )
        return web.Response(text="OK")

    webhook_id = entry.data[WEBHOOK_ID_KEY]
    webhook.async_register(
        hass,
        DOMAIN,
        "My Webhook",
        webhook_id,
        async_handle_webhook,
    )
    # Also runs when the setup below fails
    entry.async_on_unload(lambda: webhook.async_unregister(hass, webhook_id))

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: MyConfigEntry) -> bool:
    """Unload config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
