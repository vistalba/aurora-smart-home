"""Constants for My Smart Hub integration."""
from __future__ import annotations

from datetime import timedelta
from logging import getLogger

DOMAIN = "my_hub"
_LOGGER = getLogger(__name__)

# Fixed by the developer to fit the data, not a user option
DEFAULT_SCAN_INTERVAL = timedelta(seconds=30)

# Platforms
PLATFORMS = ["binary_sensor", "sensor", "switch"]
