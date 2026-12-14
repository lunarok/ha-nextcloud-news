"""Constants for the Nextcloud News integration."""

from typing import Final

DOMAIN: Final = "nextcloud_news"

CONF_SCAN_INTERVAL: Final = "scan_interval"
CONF_TOP_FEEDS: Final = "top_feeds"
CONF_THRESHOLD: Final = "threshold"

DEFAULT_SCAN_INTERVAL: Final = 15  # minutes
DEFAULT_TOP_FEEDS: Final = 5
DEFAULT_THRESHOLD: Final = 50

MIN_SCAN_INTERVAL: Final = 1
MAX_SCAN_INTERVAL: Final = 1440


# The "summary" attribute joins the top feeds like the former REST sensors did.
SUMMARY_SEPARATOR: Final = " · "

# API v1-3 is the gate; this only refuses versions that are far too old.
MIN_NEWS_VERSION: Final = "15.0.0"
