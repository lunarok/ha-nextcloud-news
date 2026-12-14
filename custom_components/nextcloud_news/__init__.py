"""The Nextcloud News integration.

This is the project skeleton: the config entry is accepted and unloaded,
but no API client, coordinator or platform is set up yet.
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

PLATFORMS: list[Platform] = []

type NextcloudNewsConfigEntry = ConfigEntry[None]


async def async_setup_entry(hass: HomeAssistant, entry: NextcloudNewsConfigEntry) -> bool:
    """Set up Nextcloud News from a config entry."""
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: NextcloudNewsConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
