"""Constants for Media Player Integration."""
from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "my_media_player"

# Fixed by the developer to fit the data, not a user option
DEFAULT_SCAN_INTERVAL: Final = timedelta(seconds=30)
