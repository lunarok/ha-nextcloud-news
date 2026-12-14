"""Data update coordinator for Nextcloud News."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import (
    CannotConnect,
    InvalidAuth,
    NewsNotFound,
    NextcloudNewsClient,
    NextcloudNewsError,
    async_fetch_all,
)
from .const import (
    CONF_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    EVENT_FEED_ERROR,
    EVENT_NEW_ITEMS,
    LATEST_ITEMS,
)

_LOGGER = logging.getLogger(__name__)

type NextcloudNewsConfigEntry = ConfigEntry[NextcloudNewsCoordinator]


def clean_title(title: str) -> str:
    """Return a feed title without the repetition some feeds produce.

    Some sites put their name twice in their feed ("SiteSite" or "Site Site"):
    show it once.
    """
    text = " ".join(title.split())
    size = len(text)
    for middle in (size // 2, (size - 1) // 2):
        first, second = text[:middle].strip(), text[middle:].strip()
        if first and first == second:
            return first
    return text


@dataclass(slots=True, frozen=True)
class Feed:
    """A feed, with the name of its folder."""

    id: int
    title: str
    url: str | None
    link: str | None
    favicon: str | None
    folder_id: int | None
    folder: str | None
    unread: int
    errors: int
    last_error: str | None
    pinned: bool
    ordering: int

    @classmethod
    def from_api(cls, data: dict[str, Any], folders: dict[int, str]) -> Feed:
        """Build a feed from the /feeds answer."""
        folder_id = data.get("folderId") or None
        return cls(
            id=int(data["id"]),
            title=clean_title(str(data.get("title") or data.get("url") or data["id"])),
            url=data.get("url"),
            link=data.get("link"),
            favicon=data.get("faviconLink"),
            folder_id=folder_id,
            folder=folders.get(folder_id) if folder_id else None,
            unread=int(data.get("unreadCount") or 0),
            errors=int(data.get("updateErrorCount") or 0),
            last_error=data.get("lastUpdateError") or None,
            pinned=bool(data.get("pinned")),
            ordering=int(data.get("ordering") or 0),
        )


@dataclass(slots=True, frozen=True)
class Item:
    """An article."""

    id: int
    title: str
    url: str | None
    author: str | None
    published: datetime | None
    feed_id: int
    feed: str | None
    folder: str | None
    unread: bool
    starred: bool

    @classmethod
    def from_api(cls, data: dict[str, Any], feeds: dict[int, Feed]) -> Item:
        """Build an item from the /items answer."""
        feed = feeds.get(int(data.get("feedId") or 0))
        pub = data.get("pubDate")
        return cls(
            id=int(data["id"]),
            title=str(data.get("title") or data.get("url") or data["id"]),
            url=data.get("url") or None,
            author=data.get("author") or None,
            published=dt_util.utc_from_timestamp(int(pub)) if pub else None,
            feed_id=int(data.get("feedId") or 0),
            feed=feed.title if feed else None,
            folder=feed.folder if feed else None,
            unread=bool(data.get("unread")),
            starred=bool(data.get("starred")),
        )

    def as_dict(self) -> dict[str, Any]:
        """Return the item for an action response or an event."""
        return {
            "id": self.id,
            "title": self.title,
            "url": self.url,
            "author": self.author,
            "published": self.published.isoformat() if self.published else None,
            "feed_id": self.feed_id,
            "feed": self.feed,
            "folder": self.folder,
            "unread": self.unread,
            "starred": self.starred,
        }


@dataclass(slots=True, frozen=True)
class NewsData:
    """Everything the entities need, from one update."""

    version: str
    warnings: dict[str, bool]
    feeds: list[Feed]
    folders: dict[int, str]
    starred: int
    newest_item_id: int | None
    latest_items: list[Item] = field(default_factory=list)
    unread: int = field(init=False)

    def __post_init__(self) -> None:
        """Compute the total of unread articles."""
        object.__setattr__(self, "unread", sum(feed.unread for feed in self.feeds))

    @property
    def busiest_feeds(self) -> list[Feed]:
        """Feeds with unread articles, most unread first."""
        return sorted(
            (feed for feed in self.feeds if feed.unread > 0),
            key=lambda feed: (-feed.unread, feed.title.casefold()),
        )

    @property
    def feeds_in_error(self) -> list[Feed]:
        """Feeds whose last updates failed, most errors first."""
        return sorted(
            (feed for feed in self.feeds if feed.errors > 0),
            key=lambda feed: (-feed.errors, feed.title.casefold()),
        )


class NextcloudNewsCoordinator(DataUpdateCoordinator[NewsData]):
    """Fetch the feeds, folders and status of one account."""

    config_entry: NextcloudNewsConfigEntry

    def __init__(
        self, hass: HomeAssistant, entry: NextcloudNewsConfigEntry, client: NextcloudNewsClient
    ) -> None:
        """Initialize the coordinator."""
        minutes = entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(minutes=minutes),
        )
        self.client = client

    async def _async_update_data(self) -> NewsData:
        """Fetch the data."""
        try:
            status, feeds, folders, items = await async_fetch_all(self.client, LATEST_ITEMS)
        except InvalidAuth as err:
            raise ConfigEntryAuthFailed(
                translation_domain=DOMAIN, translation_key="invalid_auth"
            ) from err
        except NewsNotFound as err:
            raise UpdateFailed(translation_domain=DOMAIN, translation_key="news_not_found") from err
        except CannotConnect as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="cannot_connect",
                translation_placeholders={"error": str(err)},
            ) from err
        except NextcloudNewsError as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="unexpected_error",
                translation_placeholders={"error": str(err)},
            ) from err

        folder_names = {int(f["id"]): str(f.get("name") or f["id"]) for f in folders}
        feed_list = [Feed.from_api(feed, folder_names) for feed in feeds.feeds]
        feeds_by_id = {feed.id: feed for feed in feed_list}
        data = NewsData(
            version=status.version,
            warnings=status.warnings,
            feeds=feed_list,
            folders=folder_names,
            starred=feeds.starred_count,
            newest_item_id=feeds.newest_item_id,
            latest_items=[Item.from_api(item, feeds_by_id) for item in items],
        )
        if self.data is not None:
            self._fire_events(self.data, data)
        return data

    def _fire_events(self, old: NewsData, new: NewsData) -> None:
        """Fire events for new unread items and for feeds that start failing."""
        entry_id = self.config_entry.entry_id
        if old.newest_item_id is not None:
            fresh = [
                item for item in new.latest_items if item.unread and item.id > old.newest_item_id
            ]
            if fresh:
                self.hass.bus.async_fire(
                    EVENT_NEW_ITEMS,
                    {
                        "config_entry_id": entry_id,
                        "count": len(fresh),
                        "feeds": sorted({item.feed for item in fresh if item.feed}),
                        "items": [item.as_dict() for item in fresh],
                    },
                )
        old_errors = {feed.id: feed.errors for feed in old.feeds}
        for feed in new.feeds:
            if feed.errors > 0 and old_errors.get(feed.id, 0) == 0:
                self.hass.bus.async_fire(
                    EVENT_FEED_ERROR,
                    {
                        "config_entry_id": entry_id,
                        "feed_id": feed.id,
                        "title": feed.title,
                        "url": feed.url,
                        "errors": feed.errors,
                        "last_error": feed.last_error,
                    },
                )

    def find_feed(self, value: str | int) -> Feed | None:
        """Find a feed by ID or by title (case insensitive)."""
        return _find(self.data.feeds if self.data else [], value, lambda f: f.title)

    def find_folder(self, value: str | int) -> tuple[int, str] | None:
        """Find a folder by ID or by name (case insensitive)."""
        folders = list(self.data.folders.items()) if self.data else []
        found = _find([_Folder(id=i, title=n) for i, n in folders], value, lambda f: f.title)
        return (found.id, found.title) if found else None


@dataclass(slots=True, frozen=True)
class _Folder:
    id: int
    title: str


def _find(objects: list[Any], value: str | int, title: Any) -> Any:
    text = str(value).strip()
    if text.isdigit():
        for obj in objects:
            if obj.id == int(text):
                return obj
    for obj in objects:
        if title(obj).casefold() == text.casefold():
            return obj
    return None
