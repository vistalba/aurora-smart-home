"""Config flow for LLM Conversation Agent.
"""
from __future__ import annotations

from collections.abc import Mapping
import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import CONF_API_KEY, CONF_MODEL
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import LLMAuthError, LLMConnectionError, async_validate_connection
from .const import (
    CONF_API_URL,
    CONF_LLM_PROVIDER,
    CONF_MAX_HISTORY,
    CONF_TEMPERATURE,
    DEFAULT_MAX_HISTORY,
    DEFAULT_MODEL_ANTHROPIC,
    DEFAULT_MODEL_OLLAMA,
    DEFAULT_MODEL_OPENAI,
    DEFAULT_OLLAMA_URL,
    DEFAULT_TEMPERATURE,
    DOMAIN,
    PROVIDER_ANTHROPIC,
    PROVIDER_OLLAMA,
    PROVIDER_OPENAI,
)

_LOGGER = logging.getLogger(__name__)

PASSWORD_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))


class LLMConversationConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for LLM Conversation Agent."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize config flow."""
        self._provider: str | None = None

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle initial step - select provider."""
        errors: dict[str, str] = {}

        if user_input is not None:
            self._provider = user_input[CONF_LLM_PROVIDER]

            if self._provider == PROVIDER_OLLAMA:
                return await self.async_step_ollama()
            elif self._provider == PROVIDER_OPENAI:
                return await self.async_step_openai()
            elif self._provider == PROVIDER_ANTHROPIC:
                return await self.async_step_anthropic()

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_LLM_PROVIDER, default=PROVIDER_OLLAMA): vol.In(
                        {
                            PROVIDER_OLLAMA: "Ollama (Local)",
                            PROVIDER_OPENAI: "OpenAI",
                            PROVIDER_ANTHROPIC: "Anthropic Claude",
                        }
                    ),
                }
            ),
            errors=errors,
        )

    async def _async_validate(
        self, data: Mapping[str, Any], errors: dict[str, str]
    ) -> bool:
        """Test the connection, fill the errors when it fails."""
        try:
            await async_validate_connection(
                async_get_clientsession(self.hass), data
            )
        except LLMAuthError:
            errors["base"] = "invalid_auth"
        except LLMConnectionError:
            errors["base"] = "cannot_connect"
        except Exception:
            _LOGGER.exception("Unexpected exception")
            errors["base"] = "unknown"
        else:
            return True
        return False

    async def async_step_ollama(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Configure Ollama."""
        return await self._async_step_provider(
            "ollama",
            user_input,
            title="LLM Assistant (Ollama)",
            schema=vol.Schema(
                {
                    vol.Required(CONF_API_URL, default=DEFAULT_OLLAMA_URL): str,
                    vol.Required(CONF_MODEL, default=DEFAULT_MODEL_OLLAMA): str,
                }
            ),
        )

    async def async_step_openai(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Configure OpenAI."""
        return await self._async_step_provider(
            "openai",
            user_input,
            title="LLM Assistant (OpenAI)",
            schema=vol.Schema(
                {
                    vol.Required(CONF_API_KEY): PASSWORD_SELECTOR,
                    vol.Required(CONF_MODEL, default=DEFAULT_MODEL_OPENAI): str,
                }
            ),
        )

    async def async_step_anthropic(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Configure Anthropic."""
        return await self._async_step_provider(
            "anthropic",
            user_input,
            title="LLM Assistant (Anthropic)",
            schema=vol.Schema(
                {
                    vol.Required(CONF_API_KEY): PASSWORD_SELECTOR,
                    vol.Required(CONF_MODEL, default=DEFAULT_MODEL_ANTHROPIC): str,
                }
            ),
        )

    async def _async_step_provider(
        self,
        provider: str,
        user_input: dict[str, Any] | None,
        *,
        title: str,
        schema: vol.Schema,
    ) -> ConfigFlowResult:
        """Test the input of a provider step and create the entry."""
        errors: dict[str, str] = {}

        if user_input is not None:
            data = {CONF_LLM_PROVIDER: provider, **user_input}
            # Providers have no stable ID, so compare the data instead
            self._async_abort_entries_match(data)
            if await self._async_validate(data, errors):
                return self.async_create_entry(title=title, data=data)

        return self.async_show_form(
            step_id=provider,
            data_schema=self.add_suggested_values_to_schema(schema, user_input),
            errors=errors,
        )

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Start reauthentication after ConfigEntryAuthFailed."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for a new API key."""
        errors: dict[str, str] = {}

        if user_input is not None:
            entry = self._get_reauth_entry()
            if await self._async_validate({**entry.data, **user_input}, errors):
                return self.async_update_reload_and_abort(
                    entry, data_updates=user_input
                )

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_API_KEY): PASSWORD_SELECTOR}),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Get options flow."""
        return LLMConversationOptionsFlow()


class LLMConversationOptionsFlow(OptionsFlow):
    """Handle options flow."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_TEMPERATURE,
                        default=self.config_entry.options.get(
                            CONF_TEMPERATURE, DEFAULT_TEMPERATURE
                        ),
                    ): vol.All(vol.Coerce(float), vol.Range(min=0.0, max=2.0)),
                    vol.Optional(
                        CONF_MAX_HISTORY,
                        default=self.config_entry.options.get(
                            CONF_MAX_HISTORY, DEFAULT_MAX_HISTORY
                        ),
                    ): vol.All(vol.Coerce(int), vol.Range(min=1, max=50)),
                }
            ),
        )
