# Multi-Device Hub Template

Template for integrations that manage a hub with multiple child devices (like Philips Hue, SmartThings, etc.).

## Features

- **Device Registry**: Parent/child device relationships
- **One Coordinator**: Fetches all devices of the hub in one update
- **EntityDescription Pattern**: DRY sensor/switch definitions
- **Dynamic Devices**: New devices appear without a reload, removed devices disappear
- **Reauthentication and Reconfiguration**: Change credentials or address without removing the entry
- **Diagnostics**: Debug information with redaction

## Files

| File | Purpose |
|------|---------|
| `__init__.py` | Hub setup and hub device |
| `api.py` | Hub API client |
| `config_flow.py` | Setup, reauthentication and reconfiguration |
| `coordinator.py` | Fetches all devices, adds new and removes stale ones |
| `entity.py` | Base entity with device_info |
| `sensor.py` | Sensor entities with descriptions |
| `binary_sensor.py` | Binary sensor entities |
| `switch.py` | Switch entities |
| `diagnostics.py` | Debug data with redaction |
| `manifest.json` | Integration metadata |
| `strings.json` | UI strings |
| `translations/en.json` | English texts Home Assistant loads at runtime, same content as `strings.json` |

## Customization Steps

### 1. Implement Hub API

In `api.py`, adapt `async_get_hub_info`, `async_get_devices` and the commands to your hub. The hub information must contain a stable ID, such as a serial number. It becomes the unique ID of the entry.

### 2. Adjust the Coordinator

`coordinator.py` fetches all devices at once. Set `DEFAULT_SCAN_INTERVAL` in `const.py` to fit your hub. It is not a user option.

### 3. Configure Device Info

In `entity.py`:
```python
@property
def device_info(self):
    return DeviceInfo(
        identifiers={(DOMAIN, self._device_id)},
        name=self._device.name,
        manufacturer=self._device.manufacturer,
        model=self._device.model,
        sw_version=self._device.firmware,
        via_device=(DOMAIN, self._hub_id),  # Parent hub
    )
```

### 4. Add Entity Descriptions

In `sensor.py`:
```python
SENSOR_DESCRIPTIONS: tuple[SensorEntityDescription, ...] = (
    # Named after the device class, which Home Assistant already translates
    SensorEntityDescription(
        key="battery",
        device_class=SensorDeviceClass.BATTERY,
        native_unit_of_measurement=PERCENTAGE,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    # Other names come from entity.sensor.uptime.name in strings.json
    SensorEntityDescription(
        key="uptime",
        translation_key="uptime",
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    # More sensors...
)
```

### 5. New and Removed Devices

Platforms do not list the devices themselves. They pass a callback to the coordinator, which calls it for the devices known at setup and for every new one:

```python
@callback
def _add_devices(device_ids: set[str]) -> None:
    async_add_entities(
        MySensor(coordinator, device_id, description)
        for device_id in device_ids
        for description in SENSOR_DESCRIPTIONS
    )

coordinator.async_add_device_listener(_add_devices)
```

The coordinator removes devices from the device registry when the hub no longer lists them.

## Architecture Patterns

### Single Coordinator for All (This Template)

Best when the hub returns all data at once:
```
Hub ─── Hub Coordinator ─┬─ Device A Entities
                         ├─ Device B Entities
                         └─ Device C Entities
```

### Coordinator Per Device

Only when every device needs its own request. See `references/multi-coordinator.md`:
```
Hub ─┬─ Device A Coordinator
     ├─ Device B Coordinator
     └─ Device C Coordinator
```

## When to Use This Template

- Smart home hubs (Hue, SmartThings, Tuya)
- Network equipment (routers, switches)
- Multi-zone systems (HVAC, audio)
- Any system with parent/child relationship

## Quality Scale

See `references/quality-scale.md` for the rules. Tests, documentation, brand images and `codeowners` are yours to add. The manifest uses `"quality_scale": "custom"`, as for every custom integration.

## Resources

- [Device Registry](https://developers.home-assistant.io/docs/device_registry_index)
- [Entity Descriptions](https://developers.home-assistant.io/docs/core/entity/#entity-descriptions)
- [Diagnostics](https://developers.home-assistant.io/docs/core/entity/diagnostics)
