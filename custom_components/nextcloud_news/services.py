"""Actions of Nextcloud News."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv, service
from homeassistant.util import dt as dt_util
import voluptuous as vol

from .api import ItemType, NextcloudNewsError
from .const import (
    DOMAIN,
    SERVICE_GET_ITEMS,
    SERVICE_MARK_READ,
    SERVICE_REFRESH,
    SERVICE_RENAME_FEED,
    SERVICE_STAR,
    SERVICE_UNSTAR,
)
from .coordinator import Item, NextcloudNewsConfigEntry, NextcloudNewsCoordinator
from .users import entry_id_for_user

ATTR_CONFIG_ENTRY_ID = "config_entry_id"
ATTR_FEED = "feed"
ATTR_FOLDER = "folder"
ATTR_ITEM_IDS = "item_ids"
ATTR_ALL = "all"
ATTR_TYPE = "type"
ATTR_LIMIT = "limit"
ATTR_SINCE = "since"
ATTR_ONLY_UNREAD = "only_unread"
ATTR_TITLE = "title"

ITEM_TYPES = ["unread", "starred", "all", "feed", "folder"]
MAX_LIMIT = 200

_ENTRY = {vol.Optional(ATTR_CONFIG_ENTRY_ID): cv.string}
_ID_OR_NAME = vol.Any(cv.positive_int, cv.string)

MARK_READ_SCHEMA = vol.Schema(
    {
        **_ENTRY,
        vol.Exclusive(ATTR_FEED, "target"): _ID_OR_NAME,
        vol.Exclusive(ATTR_FOLDER, "target"): _ID_OR_NAME,
        vol.Exclusive(ATTR_ITEM_IDS, "target"): vol.All(cv.ensure_list, [cv.positive_int]),
        vol.Exclusive(ATTR_ALL, "target"): cv.boolean,
    }
)
STAR_SCHEMA = vol.Schema(
    {**_ENTRY, vol.Required(ATTR_ITEM_IDS): vol.All(cv.ensure_list, [cv.positive_int])}
)
GET_ITEMS_SCHEMA = vol.Schema(
    {
        **_ENTRY,
        vol.Optional(ATTR_TYPE, default="unread"): vol.In(ITEM_TYPES),
        vol.Optional(ATTR_FEED): _ID_OR_NAME,
        vol.Optional(ATTR_FOLDER): _ID_OR_NAME,
        vol.Optional(ATTR_LIMIT, default=20): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=MAX_LIMIT)
        ),
        vol.Optional(ATTR_SINCE): cv.datetime,
        vol.Optional(ATTR_ONLY_UNREAD, default=True): cv.boolean,
    }
)
REFRESH_SCHEMA = vol.Schema(_ENTRY)
RENAME_FEED_SCHEMA = vol.Schema(
    {
        **_ENTRY,
        vol.Required(ATTR_FEED): _ID_OR_NAME,
        vol.Required(ATTR_TITLE): vol.All(cv.string, vol.Strip, vol.Length(min=1, max=255)),
    }
)


def _coordinator(call: ServiceCall) -> NextcloudNewsCoordinator:
    """Return the account of the call.

    Without config_entry_id: the account linked to the calling user, else the
    only account.
    """
    entry_id = call.data.get(ATTR_CONFIG_ENTRY_ID) or entry_id_for_user(
        call.hass, call.context.user_id
    )
    entry: NextcloudNewsConfigEntry = service.async_get_config_entry(call.hass, DOMAIN, entry_id)
    return entry.runtime_data


def _feed_id(coordinator: NextcloudNewsCoordinator, value: str | int) -> int:
    feed = coordinator.find_feed(value)
    if feed is None:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="feed_not_found",
            translation_placeholders={"feed": str(value)},
        )
    return feed.id


def _folder_id(coordinator: NextcloudNewsCoordinator, value: str | int) -> int:
    folder = coordinator.find_folder(value)
    if folder is None:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="folder_not_found",
            translation_placeholders={"folder": str(value)},
        )
    return folder[0]


def _action_failed(err: NextcloudNewsError) -> HomeAssistantError:
    return HomeAssistantError(
        translation_domain=DOMAIN,
        translation_key="action_failed",
        translation_placeholders={"error": str(err)},
    )


async def _async_mark_read(call: ServiceCall) -> None:
    coordinator = _coordinator(call)
    client = coordinator.client
    data = call.data
    newest = coordinator.data.newest_item_id if coordinator.data else None
    try:
        if ATTR_ITEM_IDS in data:
            await client.async_mark_items_read(data[ATTR_ITEM_IDS])
        elif ATTR_FEED in data:
            feed_id = _feed_id(coordinator, data[ATTR_FEED])
            if newest is not None:
                await client.async_mark_feed_read(feed_id, newest)
        elif ATTR_FOLDER in data:
            folder_id = _folder_id(coordinator, data[ATTR_FOLDER])
            if newest is not None:
                await client.async_mark_folder_read(folder_id, newest)
        elif data.get(ATTR_ALL):
            if newest is not None:
                await client.async_mark_all_read(newest)
        else:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="mark_read_target_required"
            )
    except NextcloudNewsError as err:
        raise _action_failed(err) from err
    await coordinator.async_request_refresh()


async def _async_set_starred(call: ServiceCall, starred: bool) -> None:
    coordinator = _coordinator(call)
    try:
        await coordinator.client.async_set_starred(call.data[ATTR_ITEM_IDS], starred)
    except NextcloudNewsError as err:
        raise _action_failed(err) from err
    await coordinator.async_request_refresh()


async def _async_star(call: ServiceCall) -> None:
    await _async_set_starred(call, True)


async def _async_unstar(call: ServiceCall) -> None:
    await _async_set_starred(call, False)


async def _async_get_items(call: ServiceCall) -> ServiceResponse:
    coordinator = _coordinator(call)
    data = call.data
    kind: str = data[ATTR_TYPE]
    only_unread: bool = data[ATTR_ONLY_UNREAD]
    item_id = 0
    if kind == "unread":
        item_type, get_read = ItemType.ALL, False
    elif kind == "starred":
        item_type, get_read = ItemType.STARRED, True
    elif kind == "all":
        item_type, get_read = ItemType.ALL, not only_unread
    elif kind == "feed":
        if ATTR_FEED not in data:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="feed_required")
        item_type, get_read = ItemType.FEED, not only_unread
        item_id = _feed_id(coordinator, data[ATTR_FEED])
    else:
        if ATTR_FOLDER not in data:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="folder_required"
            )
        item_type, get_read = ItemType.FOLDER, not only_unread
        item_id = _folder_id(coordinator, data[ATTR_FOLDER])

    try:
        raw = await coordinator.client.async_get_items(
            item_type, item_id=item_id, get_read=get_read, batch_size=data[ATTR_LIMIT]
        )
    except NextcloudNewsError as err:
        raise _action_failed(err) from err

    feeds = {feed.id: feed for feed in coordinator.data.feeds} if coordinator.data else {}
    items = [Item.from_api(item, feeds) for item in raw]
    if (since := data.get(ATTR_SINCE)) is not None:
        since = _aware(since)
        items = [item for item in items if item.published and item.published >= since]
    return {"count": len(items), "items": [item.as_dict() for item in items]}


def _aware(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=dt_util.get_default_time_zone())
    return value


async def _async_rename_feed(call: ServiceCall) -> None:
    coordinator = _coordinator(call)
    feed_id = _feed_id(coordinator, call.data[ATTR_FEED])
    try:
        await coordinator.client.async_rename_feed(feed_id, call.data[ATTR_TITLE])
    except NextcloudNewsError as err:
        raise _action_failed(err) from err
    await coordinator.async_refresh()


async def _async_refresh(call: ServiceCall) -> None:
    if call.data.get(ATTR_CONFIG_ENTRY_ID) is None:
        coordinators: list[Any] = [
            entry.runtime_data for entry in call.hass.config_entries.async_loaded_entries(DOMAIN)
        ]
    else:
        coordinators = [_coordinator(call)]
    for coordinator in coordinators:
        await coordinator.async_refresh()


def async_setup_services(hass: HomeAssistant) -> None:
    """Register the actions."""
    hass.services.async_register(DOMAIN, SERVICE_MARK_READ, _async_mark_read, MARK_READ_SCHEMA)
    hass.services.async_register(DOMAIN, SERVICE_STAR, _async_star, STAR_SCHEMA)
    hass.services.async_register(DOMAIN, SERVICE_UNSTAR, _async_unstar, STAR_SCHEMA)
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_ITEMS,
        _async_get_items,
        GET_ITEMS_SCHEMA,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(DOMAIN, SERVICE_REFRESH, _async_refresh, REFRESH_SCHEMA)
    hass.services.async_register(
        DOMAIN, SERVICE_RENAME_FEED, _async_rename_feed, RENAME_FEED_SCHEMA
    )
