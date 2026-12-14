"""Serve the Nextcloud News card and load it in the Home Assistant frontend.

The card is built with esbuild into ``www/nextcloud-news-card.js`` and shipped
with the integration, so nobody has to add a Lovelace resource by hand.
"""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path

from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

WWW = Path(__file__).parent / "www"
CARD_FILE = "nextcloud-news-card.js"
DATA_REGISTERED = f"{DOMAIN}_frontend"


def _file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


async def async_register_frontend(hass: HomeAssistant) -> None:
    """Serve ``www/`` under a versioned path and add the card to every frontend page."""
    if hass.data.get(DATA_REGISTERED):
        return
    card = WWW / CARD_FILE
    if not card.is_file():
        _LOGGER.warning("Nextcloud News card not found at %s", card)
        return
    version = await hass.async_add_executor_job(_file_hash, card)
    # The hash in the path makes browsers load the new card after each update.
    static_url = f"/{DOMAIN}_static/{version}"
    await hass.http.async_register_static_paths(
        [StaticPathConfig(static_url, str(WWW), cache_headers=True)]
    )
    hass.data[DATA_REGISTERED] = True
    if "frontend" not in hass.config.components:
        return
    # Imported here: frontend is an after-dependency, absent in some setups.
    from homeassistant.components.frontend import add_extra_js_url  # noqa: PLC0415

    add_extra_js_url(hass, f"{static_url}/{CARD_FILE}")
