"""Constants for My Integration."""
from datetime import timedelta
from typing import Final

DOMAIN: Final = "my_integration"
API_URL: Final = "https://api.example.com"
OAUTH2_AUTHORIZE: Final = "https://auth.example.com/oauth/authorize"
OAUTH2_TOKEN: Final = "https://auth.example.com/oauth/token"

# Fixed by the developer to fit the data, not a user option
DEFAULT_SCAN_INTERVAL: Final = timedelta(minutes=5)
