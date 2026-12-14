"""Data update coordinator for Nextcloud News."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import (
    CannotConnect,
    InvalidAuth,
    NewsNotFound,
    NextcloudNewsClient,
    NextcloudNewsError,
    async_fetch_all,
)
from .const import CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)

type NextcloudNewsConfigEntry = ConfigEntry[NextcloudNewsCoordinator]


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
            title=str(data.get("title") or data.get("url") or data["id"]),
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
class NewsData:
    """Everything the entities need, from one update."""

    version: str
    warnings: dict[str, bool]
    feeds: list[Feed]
    folders: dict[int, str]
    starred: int
    newest_item_id: int | None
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
            status, feeds, folders = await async_fetch_all(self.client)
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
        return NewsData(
            version=status.version,
            warnings=status.warnings,
            feeds=[Feed.from_api(feed, folder_names) for feed in feeds.feeds],
            folders=folder_names,
            starred=feeds.starred_count,
            newest_item_id=feeds.newest_item_id,
        )
