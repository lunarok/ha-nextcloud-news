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

# Latest unread items read at each update (latest article sensor, new items event).
LATEST_ITEMS: Final = 20

EVENT_NEW_ITEMS: Final = f"{DOMAIN}_new_items"
EVENT_FEED_ERROR: Final = f"{DOMAIN}_feed_error"

SERVICE_MARK_READ: Final = "mark_read"
SERVICE_GET_ITEMS: Final = "get_items"
SERVICE_STAR: Final = "star"
SERVICE_UNSTAR: Final = "unstar"
SERVICE_REFRESH: Final = "refresh"

# Home Assistant user linked to the account (option). The card and the actions
# use the account of the user who calls them.
CONF_USER_ID: Final = "user_id"
NO_USER: Final = ""

SERVICE_RENAME_FEED: Final = "rename_feed"

CONF_FOLDER_SENSORS: Final = "folder_sensors"
CONF_KEYWORDS: Final = "keywords"
CONF_KEYWORD_NOTIFY: Final = "keyword_notify"
CONF_ERROR_THRESHOLD: Final = "error_threshold"

DEFAULT_FOLDER_SENSORS: Final = False
DEFAULT_KEYWORDS: Final = ""
DEFAULT_KEYWORD_NOTIFY: Final = True
# A feed that fails this many updates in a row gets a repair issue.
DEFAULT_ERROR_THRESHOLD: Final = 10

EVENT_KEYWORD_FOUND: Final = f"{DOMAIN}_keyword_found"
