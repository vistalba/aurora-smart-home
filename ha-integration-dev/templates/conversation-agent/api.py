"""Connection test for the LLM providers."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import aiohttp

from homeassistant.const import CONF_API_KEY

from .const import (
    CONF_API_URL,
    CONF_LLM_PROVIDER,
    PROVIDER_ANTHROPIC,
    PROVIDER_OLLAMA,
)

REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=10)


class LLMConnectionError(Exception):
    """The provider cannot be reached."""


class LLMAuthError(Exception):
    """The provider rejected the API key."""


async def async_validate_connection(
    session: aiohttp.ClientSession, data: Mapping[str, Any]
) -> None:
    """List the models of the provider, which tests the URL and the API key."""
    headers: dict[str, str] = {}
    if data[CONF_LLM_PROVIDER] == PROVIDER_OLLAMA:
        url = f"{data[CONF_API_URL]}/api/tags"
    elif data[CONF_LLM_PROVIDER] == PROVIDER_ANTHROPIC:
        url = "https://api.anthropic.com/v1/models"
        headers = {
            "x-api-key": data[CONF_API_KEY],
            "anthropic-version": "2023-06-01",
        }
    else:
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {data[CONF_API_KEY]}"}

    try:
        async with session.get(
            url, headers=headers, timeout=REQUEST_TIMEOUT
        ) as response:
            if response.status in (401, 403):
                raise LLMAuthError("Invalid API key")
            response.raise_for_status()
    except (aiohttp.ClientError, TimeoutError, ValueError) as err:
        raise LLMConnectionError(str(err)) from err
