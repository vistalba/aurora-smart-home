# Push Integration Template

Template for integrations that receive real-time updates via WebSocket.

## Features

- **WebSocket Support**: Real-time bidirectional communication
- **Auto-Reconnect**: Handles connection drops gracefully
- **CoordinatorEntity**: Automatic entity state updates
- **Availability**: Entities are unavailable while the connection is down, logged once

## Files

| File | Purpose |
|------|---------|
| `__init__.py` | Integration setup, first connection |
| `api.py` | WebSocket client |
| `config_flow.py` | Setup with connection test |
| `coordinator.py` | Listens and reconnects in the background |
| `sensor.py` | Example sensor |
| `const.py` | Constants, reconnect interval |
| `manifest.json` | Integration metadata |
| `strings.json` | UI texts, entity names and error messages |
| `translations/en.json` | English texts Home Assistant loads at runtime, same content as `strings.json` |

## Customization Steps

### 1. Adapt the Client

In `api.py`, change the URL and the messages to your device. `async_connect` must raise `MyConnectionError` when the device cannot be reached, and `async_messages` when the connection is lost. The client uses `ws_connect` of the shared session, so no extra library is needed.

### 2. Handle Incoming Messages

In `coordinator.py`, pass each message to the entities:
```python
self.async_set_updated_data(message)
```

### 3. Implement Authentication

When the device needs credentials, send them in `async_connect` and raise an authentication error of your own. Turn it into `ConfigEntryAuthFailed` in the coordinator, and add `async_step_reauth` as in the polling-integration template.

### 4. Reconnect

The coordinator reconnects every `RECONNECT_INTERVAL` seconds in a background task of the entry, which ends when the entry is unloaded. It logs the lost connection once, and once when it is back.

## Patterns

### WebSocket Only

For devices/APIs that only support WebSocket:
```python
# No update_interval in coordinator
# All updates come from WebSocket
```

### WebSocket + Polling Fallback

For reliability:
```python
# Set update_interval as fallback
update_interval=timedelta(minutes=5)

# Primary updates from WebSocket
# Polling only if WebSocket fails
```

### Event-Based Updates

For APIs that send events:
```python
async def _handle_event(self, event):
    self.hass.bus.async_fire(
        f"{DOMAIN}_event",
        {"type": event["type"], "data": event["data"]}
    )
```

## When to Use This Template

- APIs with WebSocket endpoints
- Real-time device updates
- Low-latency requirements

## Quality Scale

See `references/quality-scale.md` for the rules. Tests, documentation, brand images and `codeowners` are yours to add. The manifest uses `"quality_scale": "custom"`, as for every custom integration.

## Resources

- [aiohttp WebSocket](https://docs.aiohttp.org/en/stable/client_quickstart.html#websockets)
