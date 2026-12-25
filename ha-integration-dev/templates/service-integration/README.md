# Service Integration Template

Template for integrations that expose custom services for advanced functionality.

## Features

- **Custom Services**: Actions beyond entity control
- **Response Data**: Services that return information
- **Schema Validation**: Voluptuous input validation
- **Always Available**: Services are registered once and check the config entry
- **Service Descriptions**: YAML-based UI documentation

## Files

| File | Purpose |
|------|---------|
| `__init__.py` | Service registration in `async_setup`, entry setup |
| `api.py` | API client, replace it with your library |
| `config_flow.py` | Setup and reauthentication |
| `services.py` | Service handlers and schemas |
| `services.yaml` | Service descriptions for UI |
| `const.py` | Service names and constants |
| `manifest.json` | Integration metadata |
| `strings.json` | UI strings and service labels |
| `translations/en.json` | English texts Home Assistant loads at runtime, same content as `strings.json` |

## Customization Steps

### 1. Define Service Schema

In `services.py`. Every service has a `config_entry_id`, so it knows which account to use:
```python
SERVICE_SET_MODE_SCHEMA = vol.Schema({
    vol.Required(ATTR_CONFIG_ENTRY_ID): cv.string,
    vol.Required("mode"): vol.In(["auto", "manual", "eco"]),
})
```

### 2. Implement Service Handler

In `async_setup_services` in `services.py`:
```python
async def handle_set_mode(call: ServiceCall) -> None:
    """Handle the set_mode service call."""
    # Raises ServiceValidationError when the entry is missing or not loaded
    entry = _async_get_entry(hass, call)
    try:
        await entry.runtime_data.async_set_mode(call.data["mode"])
    except MyConnectionError as err:
        raise HomeAssistantError(
            translation_domain=DOMAIN, translation_key="cannot_connect"
        ) from err
```

### 3. Register Services

Also in `async_setup_services`, which `async_setup` in `__init__.py` calls. Never register services in `async_setup_entry`, and do not remove them on unload:
```python
hass.services.async_register(
    DOMAIN, SERVICE_SET_MODE, handle_set_mode, schema=SERVICE_SET_MODE_SCHEMA
)
```

### 4. Add Service Descriptions

In `services.yaml`:
```yaml
set_mode:
  name: Set Mode
  description: Set the operating mode for a device.
  fields:
    config_entry_id:
      name: Account
      description: The account to use.
      required: true
      selector:
        config_entry:
          integration: your_integration
    mode:
      name: Mode
      description: The mode to set.
      required: true
      example: "auto"
      selector:
        select:
          options:
            - auto
            - manual
            - eco
```

## Service Patterns

### Basic Service (No Response)

```python
hass.services.async_register(
    DOMAIN,
    "restart_device",
    handle_restart,
    schema=RESTART_SCHEMA,
)
```

### Service with Response Data

```python
from homeassistant.core import SupportsResponse

hass.services.async_register(
    DOMAIN,
    "get_diagnostics",
    handle_get_diagnostics,
    schema=DIAGNOSTICS_SCHEMA,
    supports_response=SupportsResponse.ONLY,
)

async def handle_get_diagnostics(call):
    return {
        "status": "ok",
        "uptime": 12345,
        "errors": [],
    }
```

### Entity-Targeted Service

For services on entities, let Home Assistant resolve the target. In `async_setup`:

```python
from homeassistant.helpers import service

service.async_register_platform_entity_service(
    hass,
    DOMAIN,
    "set_brightness",
    entity_domain=LIGHT_DOMAIN,
    schema={vol.Required("brightness"): vol.All(vol.Coerce(int), vol.Range(min=0, max=100))},
    func="async_set_brightness_percent",
)
```

This needs Home Assistant 2025.10.

## When to Use This Template

- Complex operations beyond entity states
- Bulk operations on multiple devices
- Query operations returning data
- Integration-wide settings

## Quality Scale

See `references/quality-scale.md` for the rules. Tests, documentation, brand images and `codeowners` are yours to add. The manifest uses `"quality_scale": "custom"`, as for every custom integration.

## Resources

- [Service Documentation](https://developers.home-assistant.io/docs/dev_101_services)
- [Service Responses](https://developers.home-assistant.io/docs/core/entity/integration/#service-responses)
- [Voluptuous Schema](https://github.com/alecthomas/voluptuous)
