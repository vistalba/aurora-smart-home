# Basic Integration Template

Minimal starter template for a Home Assistant custom integration with config flow.

## Features

- **Config Flow**: User-facing setup wizard
- **Single Sensor**: Basic entity implementation
- **Connection Test**: The config flow and the setup check that the device answers
- **Clean Structure**: Follows HA conventions

## Files

| File | Purpose |
|------|---------|
| `__init__.py` | Integration setup and config entry handling |
| `api.py` | Client for the device, replace it with your library |
| `config_flow.py` | User setup wizard with validation |
| `const.py` | Constants and domain definition |
| `sensor.py` | Basic sensor entity |
| `manifest.json` | Integration metadata |
| `strings.json` | UI labels for config flow |
| `translations/en.json` | English texts Home Assistant loads at runtime, same content as `strings.json` |

## Customization Steps

### 1. Update Domain Name

In `const.py`:
```python
DOMAIN = "your_integration_name"
```

Update the folder name and all imports to match.

### 2. Add Your API Client

Replace the client in `api.py`, or use a library from PyPI and pin it in `manifest.json`. Keep the exceptions and pass in the session of Home Assistant:

```python
client = MyClient(entry.data[CONF_HOST], async_get_clientsession(hass))
```

`__init__.py` stores the client in `entry.runtime_data`, where the platforms read it.

### 3. Customize Config Flow Validation

`config_flow.py` calls the client before it creates the entry. Use the serial number of the device as unique ID, never the host.

### 4. Add Your Sensor Logic

In `sensor.py`, read your value in `async_update`, and adjust `SCAN_INTERVAL` to how often the data changes. The interval is not a user option.

## When to Use This Template

- Starting your first integration
- Simple API with one or few sensors
- Learning Home Assistant integration patterns

## Next Steps

Once working, consider:
- Adding `DataUpdateCoordinator` (see polling-integration template)
- Adding more entity types
- Adding `async_step_reauth` when the device uses credentials (see polling-integration template)
- Adding diagnostics

## Quality Scale

See `references/quality-scale.md` for the rules. Tests, documentation, brand images and `codeowners` are yours to add. The manifest uses `"quality_scale": "custom"`, as for every custom integration.

## Resources

- [Home Assistant Developer Docs](https://developers.home-assistant.io/)
- [Config Flow Documentation](https://developers.home-assistant.io/docs/config_entries_config_flow_handler)
