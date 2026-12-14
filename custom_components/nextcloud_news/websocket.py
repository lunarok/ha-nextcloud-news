"""Websocket commands used by the Nextcloud News card."""

from __future__ import annotations

from typing import Any

from homeassistant.components import websocket_api
from homeassistant.const import CONF_URL
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
import voluptuous as vol

from .api import ItemType, NextcloudNewsError
from .const import CONF_USER_ID, DOMAIN, LATEST_ITEMS
from .coordinator import Item, NextcloudNewsConfigEntry
from .users import person_names

MAX_ITEMS = 100


@callback
def async_setup_websocket(hass: HomeAssistant) -> None:
    """Register the websocket commands."""
    websocket_api.async_register_command(hass, ws_accounts)
    websocket_api.async_register_command(hass, ws_data)


def _entries(hass: HomeAssistant) -> list[NextcloudNewsConfigEntry]:
    return hass.config_entries.async_loaded_entries(DOMAIN)


def _resolve(
    hass: HomeAssistant, entry_id: str | None, user_id: str | None
) -> NextcloudNewsConfigEntry | None:
    """Return the account asked for, else the one of the user, else the only one."""
    entries = _entries(hass)
    if entry_id:
        return next((e for e in entries if e.entry_id == entry_id), None)
    for entry in entries:
        if user_id and entry.options.get(CONF_USER_ID) == user_id:
            return entry
    return entries[0] if len(entries) == 1 else None


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/accounts"})
@callback
def ws_accounts(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """List the accounts, flagging the one of the connected user."""
    persons = person_names(hass)
    accounts = [
        {
            "entry_id": entry.entry_id,
            "title": entry.title,
            "person": persons.get(entry.options.get(CONF_USER_ID) or ""),
            "is_current_user": bool(entry.options.get(CONF_USER_ID))
            and entry.options.get(CONF_USER_ID) == connection.user.id,
        }
        for entry in _entries(hass)
    ]
    connection.send_result(msg["id"], {"accounts": accounts})


def _entity_id(hass: HomeAssistant, entry: NextcloudNewsConfigEntry, key: str) -> str | None:
    return er.async_get(hass).async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_{key}")


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/data",
        vol.Optional("entry_id"): str,
        vol.Optional("max_items", default=LATEST_ITEMS): vol.All(
            int, vol.Range(min=0, max=MAX_ITEMS)
        ),
        vol.Optional("only_unread", default=True): bool,
    }
)
@websocket_api.async_response
async def ws_data(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Return the folders, feeds and latest articles of an account."""
    entry = _resolve(hass, msg.get("entry_id"), connection.user.id)
    if entry is None:
        connection.send_error(
            msg["id"],
            "no_account",
            "No Nextcloud News account for this user: choose one in the card options",
        )
        return
    coordinator = entry.runtime_data
    data = coordinator.data
    max_items: int = msg["max_items"]
    feeds_by_id = {feed.id: feed for feed in data.feeds}

    if msg["only_unread"] and max_items <= LATEST_ITEMS:
        items = data.latest_items[:max_items]
    elif max_items == 0:
        items = []
    else:
        try:
            raw = await coordinator.client.async_get_items(
                ItemType.ALL, get_read=not msg["only_unread"], batch_size=max_items
            )
        except NextcloudNewsError as err:
            connection.send_error(msg["id"], "cannot_connect", str(err))
            return
        items = [Item.from_api(item, feeds_by_id) for item in raw]

    def feed_dict(feed: Any) -> dict[str, Any]:
        return {
            "id": feed.id,
            "title": feed.title,
            "unread": feed.unread,
            "favicon": feed.favicon,
            "link": feed.link,
            "errors": feed.errors,
            "last_error": feed.last_error,
            "pinned": feed.pinned,
        }

    folders = [
        {
            "id": folder_id,
            "name": name,
            "unread": sum(f.unread for f in data.feeds if f.folder_id == folder_id),
            "feeds": [
                feed_dict(f)
                for f in sorted(data.feeds, key=lambda f: f.title.casefold())
                if f.folder_id == folder_id
            ],
        }
        for folder_id, name in sorted(data.folders.items(), key=lambda kv: kv[1].casefold())
    ]
    connection.send_result(
        msg["id"],
        {
            "entry_id": entry.entry_id,
            "title": entry.title,
            "news_url": f"{entry.data[CONF_URL]}/index.php/apps/news/",
            "unread_entity": _entity_id(hass, entry, "unread"),
            "unread": data.unread,
            "starred": data.starred,
            "feeds_in_error": len(data.feeds_in_error),
            "folders": folders,
            "feeds": [
                feed_dict(f)
                for f in sorted(data.feeds, key=lambda f: f.title.casefold())
                if f.folder_id is None
            ],
            "items": [item.as_dict() for item in items],
        },
    )
