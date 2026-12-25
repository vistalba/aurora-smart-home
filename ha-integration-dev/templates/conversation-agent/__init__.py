"""LLM Conversation Agent Integration.

This template demonstrates:
- Conversation entity for Assist
- LLM integration (Ollama, OpenAI, Anthropic)
- Conversation history management
- Home Assistant context injection
"""
from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import LLMAuthError, LLMConnectionError, async_validate_connection
from .const import DOMAIN
from .conversation_agent import LLMConversationAgent

PLATFORMS: list[Platform] = [Platform.CONVERSATION]

type MyConfigEntry = ConfigEntry[LLMConversationAgent]


async def async_setup_entry(hass: HomeAssistant, entry: MyConfigEntry) -> bool:
    """Set up LLM Conversation Agent from a config entry."""
    try:
        await async_validate_connection(async_get_clientsession(hass), entry.data)
    except LLMAuthError as err:
        raise ConfigEntryAuthFailed(
            translation_domain=DOMAIN,
            translation_key="invalid_auth",
        ) from err
    except LLMConnectionError as err:
        raise ConfigEntryNotReady(
            translation_domain=DOMAIN,
            translation_key="cannot_connect",
        ) from err

    # The entity in conversation.py makes the agent available to Assist
    entry.runtime_data = LLMConversationAgent(hass, entry)

    # Set up platforms
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: MyConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
