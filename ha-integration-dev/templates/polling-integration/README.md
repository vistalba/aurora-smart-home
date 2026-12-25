# Polling Integration Template

Template for integrations that poll a cloud or local API at regular intervals using DataUpdateCoordinator.

## Features

- **DataUpdateCoordinator**: Centralized data fetching with automatic refresh
- **Error Handling**: Entities become unavailable, the lost connection is logged once
- **Reauthentication**: Asks for a new API key when the old one stops working
- **Async/Await**: Proper async API calls

## Files

| File | Purpose |
|------|---------|
| `__init__.py` | Integration setup, coordinator initialization |
| `api.py` | API client, replace it with your library |
| `config_flow.py` | Setup and reauthentication |
| `coordinator.py` | DataUpdateCoordinator with polling logic |
| `sensor.py` | Example sensor |
| `const.py` | Constants, update interval |
| `manifest.json` | Integration metadata with requirements |
| `strings.json` | UI texts, entity names and error messages |
| `translations/en.json` | English texts Home Assistant loads at runtime, same content as `strings.json` |

## Customization Steps

### 1. Choose the Update Interval

In `const.py`:
```python
DEFAULT_SCAN_INTERVAL: Final = timedelta(seconds=60)
```

Choose an interval that fits the data. Do not add it to the config flow or options flow. Users who need another one can call `homeassistant.update_entity` from an automation.

### 2. Implement API Call

In `api.py`, change the endpoints. Raise `MyConnectionError` and `MyAuthError`. The coordinator turns them into the right Home Assistant exceptions:

```python
try:
    return await self.client.async_get_status()
except MyAuthError as err:
    raise ConfigEntryAuthFailed(...) from err  # Starts the reauth flow
except MyConnectionError as err:
    raise UpdateFailed(...) from err  # Retries, logs once
```

### 3. Add More Sensors

For several sensors, use descriptions in `sensor.py`:
```python
SENSOR_DESCRIPTIONS = (
    # Named after the device class, which Home Assistant already translates
    SensorEntityDescription(
        key="temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    # Other names come from entity.sensor.filter_life.name in strings.json
    SensorEntityDescription(
        key="filter_life",
        translation_key="filter_life",
        native_unit_of_measurement=PERCENTAGE,
    ),
)
```

### 4. Rate Limits

Do not sleep in the coordinator. Raise `UpdateFailed` and let the next update try again. Since Home Assistant 2025.12, `UpdateFailed(..., retry_after=60)` delays it.

## When to Use This Template

- Cloud APIs with polling endpoints
- Local devices without push notifications
- Any API that requires periodic fetching

## Quality Scale

See `references/quality-scale.md` for the rules. Tests, documentation, brand images and `codeowners` are yours to add. The manifest uses `"quality_scale": "custom"`, as for every custom integration.

## Resources

- [DataUpdateCoordinator Documentation](https://developers.home-assistant.io/docs/integration_fetching_data)
- [Entity Registry](https://developers.home-assistant.io/docs/entity_registry_index)
