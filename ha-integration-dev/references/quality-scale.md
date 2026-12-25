# Integration Quality Scale

The Integration Quality Scale belongs to Home Assistant, not to HACS and not to this skill.

> **The official documentation is the source of truth:**
> https://contributors.home-assistant.io/core/quality-scale/
>
> - [Rules](https://contributors.home-assistant.io/core/quality-scale/rules/)
> - [Tiers](https://contributors.home-assistant.io/core/quality-scale/tiers/)
> - [`quality_scale.yaml`](https://contributors.home-assistant.io/core/quality-scale/quality-scale-file/)
>
> This file is only a summary, last compared on 2026-12-25. Rules change. When this file and the official pages disagree, follow the official pages. Before you check an integration against a tier, open the current rules list, and open the page of a rule when you are unsure about it. If you cannot reach the pages, say so and name the date above.

## Custom Integrations: Always `custom`

The core team grants Bronze, Silver, Gold and Platinum, after a review, to integrations that are part of Home Assistant Core. Everything this skill creates under `custom_components/` is a custom integration, so:

- **Always write `"quality_scale": "custom"` in `manifest.json`.** Never write `bronze`, `silver`, `gold` or `platinum`. Home Assistant reports every custom integration as `custom`, whatever its manifest says.
- **Never claim a tier** in the README, a badge, release notes or the final report. Do not write "Bronze certified", "Silver integration" or similar.
- **You may say which rules it follows**, for example "Follows the rules of the Bronze tier, checked against the official rules on YYYY-MM-DD. Not an official rating."
- Do not ship a `quality_scale.yaml`. Hassfest only reads it for core integrations. Create it when the integration is prepared for core.

## How to Use the Rules

1. **Bronze rules are the baseline** for every new integration.
2. **Silver rules are the default too** where they concern code: unloading, availability, logging, `PARALLEL_UPDATES`, action errors and reauthentication.
3. **Gold and Platinum rules** are for integrations that need them or when the user asks. Two of them always apply here: `entity-translations` (see Output Language in `SKILL.md`) and `inject-websession`.
4. A rule can be exempt, but only for a reason listed under "Exceptions" on its official page. Name the rule and the reason in the final report.
5. In the final report, list the rules that are still open. Tests and documentation rules count: do not report a tier as followed while its tests are missing.

## Rules

Each rule has a page at `https://contributors.home-assistant.io/core/quality-scale/<rule>/`.

### Bronze (20 rules)

| Rule | Requirement |
|------|-------------|
| `action-setup` | Actions are registered when the integration loads, not per config entry. |
| `appropriate-polling` | A polling integration uses an interval that fits its data. |
| `brands` | The integration has a logo and icon in the brands repository. |
| `common-modules` | The coordinator lives in `coordinator.py` and the base entity in `entity.py`. |
| `config-flow` | The integration is set up from the UI, with a clear config flow that stores its data in the right place. |
| `config-flow-test-coverage` | The config flow has full test coverage, including recovery from errors. |
| `dependency-transparency` | Dependencies are open source, on PyPI, and built and published in public CI. |
| `docs-actions` | The documentation describes the actions of the integration. |
| `docs-conditions` | The documentation describes the conditions of the integration. |
| `docs-high-level-description` | The documentation describes what the integration connects to. |
| `docs-installation-instructions` | The documentation has step-by-step setup instructions, with prerequisites. |
| `docs-removal-instructions` | The documentation explains how to remove the integration. |
| `docs-triggers` | The documentation describes the triggers of the integration. |
| `entity-event-setup` | Entities subscribe in `async_added_to_hass` and unsubscribe when removed. |
| `entity-unique-id` | Every entity has a unique ID, so users can customize it. |
| `has-entity-name` | Entities set `has_entity_name` to True, and are named in context of their device. |
| `runtime-data` | Runtime data is stored in `ConfigEntry.runtime_data`, with a typed config entry. |
| `test-before-configure` | The config flow tests the connection before it creates the entry. |
| `test-before-setup` | Setup checks that it works, and raises the right exception when it does not. |
| `unique-config-entry` | The same device or service cannot be set up twice. |

### Silver (10 rules)

| Rule | Requirement |
|------|-------------|
| `action-exceptions` | Actions raise `ServiceValidationError` or `HomeAssistantError` when they fail. |
| `config-entry-unloading` | The integration can be unloaded and reloaded without a restart. |
| `docs-configuration-parameters` | The documentation describes every option of the options flow. |
| `docs-installation-parameters` | The documentation describes every field asked for during setup. |
| `entity-unavailable` | Entities become unavailable when the device or service cannot be reached. |
| `integration-owner` | The integration has at least one integration owner. |
| `log-when-unavailable` | The integration logs a lost connection once, and once when it comes back. |
| `parallel-updates` | Every entity platform sets `PARALLEL_UPDATES`. |
| `reauthentication-flow` | The integration asks for new credentials when the old ones stop working. |
| `test-coverage` | The tests cover more than 95% of every module of the integration. |

### Gold (21 rules)

| Rule | Requirement |
|------|-------------|
| `devices` | Entities are grouped in devices, with complete device information. |
| `diagnostics` | Users can download diagnostics, with sensitive data redacted. |
| `discovery` | Devices are discovered, so users do not have to look them up. |
| `discovery-update-info` | Discovery updates the address of a known device when it changes. |
| `docs-data-update` | The documentation explains how and how often data is updated. |
| `docs-examples` | The documentation gives automation examples or blueprints. |
| `docs-known-limitations` | The documentation lists the known limitations. |
| `docs-supported-devices` | The documentation lists known supported and unsupported devices. |
| `docs-supported-functions` | The documentation describes the entities and functionality it provides. |
| `docs-troubleshooting` | The documentation helps users solve common problems themselves. |
| `docs-use-cases` | The documentation shows what you can do with the integration. |
| `dynamic-devices` | Devices that appear after setup are added without a reload. |
| `entity-category` | Configuration and diagnostic entities have an entity category. |
| `entity-device-class` | Entities use a device class wherever one fits. |
| `entity-disabled-by-default` | Entities that few users need are disabled by default. |
| `entity-translations` | Entity names come from `strings.json`, so they can be translated. |
| `exception-translations` | Errors shown to users come from `strings.json`, so they can be translated. |
| `icon-translations` | Entity icons are defined in `icons.json`. |
| `reconfiguration-flow` | Users can change the setup of an entry without removing it. |
| `repair-issues` | The integration raises repair issues for problems users can fix. |
| `stale-devices` | Devices that are gone are removed, or can be removed by the user. |

### Platinum (3 rules)

| Rule | Requirement |
|------|-------------|
| `async-dependency` | The library of the integration uses asyncio. |
| `inject-websession` | The library accepts the web session of Home Assistant. |
| `strict-typing` | The integration is fully typed and checked with strict mypy settings. |

## Code Patterns

The templates in `templates/` and `assets/templates/` follow these patterns.

### `action-setup`, `action-exceptions`

Register actions in `async_setup`, never in `async_setup_entry`, and never remove them on unload. The actions then exist even if the device is offline. Put them in `services.py`.

```python
# __init__.py
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the actions."""
    async_setup_services(hass)
    return True


# services.py
@callback
def async_setup_services(hass: HomeAssistant) -> None:
    """Register the actions of the integration."""

    async def handle_refresh(call: ServiceCall) -> None:
        """Refresh the data of one config entry."""
        entry = hass.config_entries.async_get_entry(call.data["config_entry_id"])
        if entry is None or entry.domain != DOMAIN:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="entry_not_found"
            )
        if entry.state is not ConfigEntryState.LOADED:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="entry_not_loaded"
            )
        try:
            await entry.runtime_data.client.async_refresh()
        except MyConnectionError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="cannot_connect"
            ) from err

    hass.services.async_register(
        DOMAIN,
        "refresh",
        handle_refresh,
        schema=vol.Schema({vol.Required("config_entry_id"): cv.string}),
    )
```

`ServiceValidationError` means the user can fix the input. `HomeAssistantError` means the action failed. Since Home Assistant 2026.3, `async_get_config_entry` from `homeassistant.helpers.service` does the three entry checks.

### `runtime-data`

```python
type MyConfigEntry = ConfigEntry[MyCoordinator]

entry.runtime_data = coordinator  # Never hass.data[DOMAIN]
```

Use a dataclass as the type when more than one object must be stored. To go through all entries, use `hass.config_entries.async_loaded_entries(DOMAIN)`.

### `appropriate-polling`

The interval is a constant that you choose to fit the data. Never add a scan interval field to the config flow or options flow. Users who need another interval can disable polling for the entry and call `homeassistant.update_entity` from an automation.

### `parallel-updates`

Set it in every platform module.

```python
PARALLEL_UPDATES = 0  # Read-only platform with a coordinator
PARALLEL_UPDATES = 1  # Platform with actions, or entities that poll by themselves
```

### `test-before-configure`, `unique-config-entry`

```python
try:
    info = await client.async_get_info()
except MyAuthError:
    errors["base"] = "invalid_auth"
except MyConnectionError:
    errors["base"] = "cannot_connect"
except Exception:
    _LOGGER.exception("Unexpected exception")
    errors["base"] = "unknown"
else:
    await self.async_set_unique_id(info.serial)
    self._abort_if_unique_id_configured()
    return self.async_create_entry(title=info.name, data=user_input)
```

Never use an IP address or hostname as unique ID. Without a stable ID, call `self._async_abort_entries_match({CONF_HOST: user_input[CONF_HOST]})` instead.

### `test-before-setup`, `entity-unavailable`, `log-when-unavailable`

With a coordinator, `await coordinator.async_config_entry_first_refresh()` and `raise UpdateFailed(...) from err` cover all three. The coordinator logs the lost connection once. Do not log the error yourself before you raise it. In an `available` override, always include `super().available`.

### `reauthentication-flow`

Raise `ConfigEntryAuthFailed` when the credentials stop working, and implement `async_step_reauth` and `async_step_reauth_confirm`. See `templates/polling-integration/config_flow.py` for an API key and `templates/oauth-integration/config_flow.py` for OAuth2. Integrations without credentials do not need it.

### `dynamic-devices`, `stale-devices`

See `templates/multi-device-hub/coordinator.py`: `async_add_device_listener` adds new devices without a reload, `_remove_stale_devices` removes devices the hub no longer lists.

### `inject-websession`

Pass `async_get_clientsession(hass)` into the client. Never create an `aiohttp.ClientSession()`. When a client needs its own cookies, use `async_create_clientsession(hass)`.

## Which Rules the Templates Leave Open

The templates are starting points. For every integration, still work through:

- **Tests:** `config-flow-test-coverage` (100 % of `config_flow.py`) and `test-coverage` (more than 95 %). See `references/testing.md`.
- **Documentation:** the `docs-*` rules, in the README of the custom integration.
- **`brands`:** icon and logo.
- **`integration-owner`:** replace the placeholder in `codeowners`.
- **Gold rules** such as `diagnostics`, `discovery` and `reconfiguration-flow`, where a template does not include them.
