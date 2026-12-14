"""Diagnostics of Nextcloud News."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_PASSWORD, CONF_URL, CONF_USERNAME
from homeassistant.core import HomeAssistant

from .const import CONF_KEYWORDS, CONF_USER_ID
from .coordinator import NextcloudNewsConfigEntry

TO_REDACT_ENTRY = {CONF_PASSWORD, CONF_URL, CONF_USERNAME}
TO_REDACT_FEED = {"title", "url", "link", "favicon", "folder", "last_error"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: NextcloudNewsConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    coordinator = entry.runtime_data
    data = coordinator.data
    return {
        "entry": {
            "data": async_redact_data(dict(entry.data), TO_REDACT_ENTRY),
            "options": async_redact_data(dict(entry.options), {CONF_KEYWORDS, CONF_USER_ID}),
        },
        "api_level": coordinator.client.api_level,
        "last_update_success": coordinator.last_update_success,
        "news": None
        if data is None
        else {
            "version": data.version,
            "warnings": data.warnings,
            "unread": data.unread,
            "starred": data.starred,
            "newest_item_id": data.newest_item_id,
            "folders": len(data.folders),
            "feeds": [async_redact_data(asdict(feed), TO_REDACT_FEED) for feed in data.feeds],
        },
    }
