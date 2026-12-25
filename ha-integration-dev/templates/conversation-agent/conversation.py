"""Conversation platform for LLM Conversation Agent.

This provides the ConversationEntity that appears in the Assist pipeline.
"""
from __future__ import annotations

from homeassistant.components.conversation import (
    ConversationEntity,
    ConversationInput,
    ConversationResult,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import MyConfigEntry
from .const import DOMAIN

# The provider handles parallel conversations, so they need no limit
PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: MyConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up conversation entity."""
    async_add_entities([LLMConversationEntity(config_entry)])


class LLMConversationEntity(ConversationEntity):
    """Entity representation for the LLM conversation agent."""

    _attr_has_entity_name = True
    _attr_name = None

    def __init__(self, config_entry: MyConfigEntry) -> None:
        """Initialize the entity."""
        self._config_entry = config_entry
        self._attr_unique_id = config_entry.entry_id

        provider = config_entry.data.get("llm_provider", "unknown")
        model = config_entry.data.get("model", "unknown")

        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, config_entry.entry_id)},
            name=f"LLM Assistant ({provider.title()})",
            manufacturer=provider.title(),
            model=model,
            entry_type=DeviceEntryType.SERVICE,
        )

    @property
    def supported_languages(self) -> list[str]:
        """Return supported languages."""
        return ["*"]  # All languages via LLM

    async def async_process(self, user_input: ConversationInput) -> ConversationResult:
        """Let the agent answer."""
        return await self._config_entry.runtime_data.async_process(user_input)
