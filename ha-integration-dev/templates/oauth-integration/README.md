# OAuth2 Integration Template

Template for integrations that authenticate with cloud services using OAuth2.

## Features

- **OAuth2 Flow**: Standard authorization code flow
- **Application Credentials**: Secure client_id/secret storage
- **Token Refresh**: Automatic access token refresh
- **Reauth Support**: Handle expired/revoked tokens

## Files

| File | Purpose |
|------|---------|
| `__init__.py` | Integration setup, checks the token |
| `api.py` | API client, refreshes the token before every request |
| `coordinator.py` | Polls the API |
| `sensor.py` | Example sensor |
| `config_flow.py` | OAuth2 flow handler with reauthentication |
| `application_credentials.py` | OAuth2 provider configuration |
| `const.py` | API and OAuth URLs, polling interval |
| `manifest.json` | Integration metadata |
| `strings.json` | UI texts, entity names and error messages |
| `translations/en.json` | English texts Home Assistant loads at runtime, same content as `strings.json` |

## Customization Steps

### 1. Configure OAuth Endpoints

In `const.py`:
```python
API_URL: Final = "https://api.example.com"
OAUTH2_AUTHORIZE: Final = "https://auth.example.com/oauth/authorize"
OAUTH2_TOKEN: Final = "https://auth.example.com/oauth/token"
```

Set the scopes in `extra_authorize_data` in `config_flow.py`.

### 2. Set Up Application Credentials

`application_credentials.py` returns the two URLs as `AuthorizationServer`. Users enter their own client ID and secret in Home Assistant, so never ship them in the code. Update the links in `async_get_description_placeholders`.

### 3. Adapt the API Client

In `api.py`, change `async_get_user` and `async_get_status` to your endpoints. The user response must contain a stable account ID, which becomes the unique ID of the entry. The client uses the shared session of Home Assistant.

### 4. Token Refresh

`OAuth2Session` refreshes the token by itself. When the provider rejects the refresh, the template raises `ConfigEntryAuthFailed`, and Home Assistant asks the user to sign in again.

## OAuth2 Patterns

### Standard OAuth2 (Authorization Code)

Most common pattern for web services:
1. User clicks "Link Account"
2. Redirect to provider's authorize URL
3. User logs in and approves
4. Callback with authorization code
5. Exchange code for tokens

### PKCE (Proof Key for Code Exchange)

Do not build the code challenge yourself. Return a `LocalOAuth2ImplementationWithPkce` from `async_get_auth_implementation` in `application_credentials.py`, in place of `async_get_authorization_server`.

### Reauth Flow

`async_step_reauth` in `config_flow.py` runs when tokens are revoked. It checks that the user signs in with the same account.

## Registering with Provider

Most OAuth providers require app registration:
1. Create developer account
2. Register your application
3. Get client_id and client_secret
4. Configure redirect URI: `https://my.home-assistant.io/redirect/oauth`

## When to Use This Template

- Cloud services requiring user authorization
- Google, Microsoft, Spotify-style APIs
- Any service with "Login with X" buttons

## Quality Scale

See `references/quality-scale.md` for the rules. Tests, documentation, brand images and `codeowners` are yours to add. The manifest uses `"quality_scale": "custom"`, as for every custom integration.

## Resources

- [Home Assistant OAuth2 Documentation](https://developers.home-assistant.io/docs/config_entries_config_flow_handler#oauth2)
- [Application Credentials](https://developers.home-assistant.io/docs/config_entries_config_flow_handler#application-credentials)
