"""Minimal asynchronous client for the Nextcloud News external API v1-3.

API v1-3 exists since News 15 (2020). v1-2 uses other HTTP methods and bodies
for the write routes, so it is not supported.
"""

from __future__ import annotations

import asyncio
import base64
from dataclasses import dataclass, field
from enum import IntEnum
import logging
from typing import Any

from aiohttp import ClientError, ClientResponse, ClientSession, ClientTimeout

_LOGGER = logging.getLogger(__name__)

API_ROOT = "/index.php/apps/news/api"
SUPPORTED_API_LEVELS = ("v1-3",)
REQUEST_TIMEOUT = ClientTimeout(total=30)


class NextcloudNewsError(Exception):
    """Base error of the client."""


class CannotConnect(NextcloudNewsError):
    """The server cannot be reached or answered with an unexpected error."""


class InvalidAuth(NextcloudNewsError):
    """The credentials were refused."""


class NewsNotFound(NextcloudNewsError):
    """The News app is not installed or not enabled for this user."""


class UnsupportedVersion(NextcloudNewsError):
    """The News app has no API level this client supports."""


class ItemType(IntEnum):
    """Item selection of the /items route."""

    FEED = 0
    FOLDER = 1
    STARRED = 2
    ALL = 3


@dataclass(slots=True)
class NewsStatus:
    """Version and warnings of the News app."""

    version: str
    warnings: dict[str, bool] = field(default_factory=dict)


@dataclass(slots=True)
class NewsFeeds:
    """Answer of the /feeds route."""

    feeds: list[dict[str, Any]]
    starred_count: int
    newest_item_id: int | None


class NextcloudNewsClient:
    """Client for one Nextcloud account."""

    def __init__(self, session: ClientSession, url: str, username: str, password: str) -> None:
        """Initialize the client. `url` is the Nextcloud base URL, without index.php."""
        self._session = session
        self._root = url.rstrip("/") + API_ROOT
        token = base64.b64encode(f"{username}:{password}".encode()).decode()
        self._headers = {
            "Accept": "application/json",
            "Authorization": f"Basic {token}",
            "OCS-APIRequest": "true",
        }
        self.api_level: str | None = None

    @property
    def api_url(self) -> str:
        """Return the base URL of the selected API level."""
        return f"{self._root}/{self.api_level or SUPPORTED_API_LEVELS[-1]}"

    async def _request(
        self,
        method: str,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> Any:
        """Send a request and return the decoded JSON answer (None when empty)."""
        try:
            async with self._session.request(
                method,
                url,
                params=params,
                json=json,
                timeout=REQUEST_TIMEOUT,
                headers=self._headers,
            ) as resp:
                return await self._decode(resp)
        except TimeoutError as err:
            raise CannotConnect(f"Timeout while requesting {method} {url}") from err
        except ClientError as err:
            raise CannotConnect(f"Error while requesting {method} {url}: {err}") from err

    @staticmethod
    async def _decode(resp: ClientResponse) -> Any:
        if resp.status in (401, 403):
            raise InvalidAuth(f"HTTP {resp.status}")
        if resp.status == 404:
            raise NewsNotFound(f"HTTP 404 for {resp.url.path}")
        if resp.status >= 400:
            raise CannotConnect(f"HTTP {resp.status} for {resp.url.path}")
        text = await resp.text()
        if not text.strip():
            return None
        try:
            return await resp.json(content_type=None)
        except ValueError as err:
            # A login page or a proxy error page instead of JSON.
            raise CannotConnect(f"Answer is not JSON for {resp.url.path}") from err

    async def async_detect_api_level(self) -> str:
        """Find the best API level supported by both the server and this client."""
        data = await self._request("GET", self._root)
        levels = data.get("apiLevels", []) if isinstance(data, dict) else []
        for level in SUPPORTED_API_LEVELS:
            if level in levels:
                self.api_level = level
                return level
        raise UnsupportedVersion(f"No supported API level in {levels}")

    async def _api(self, method: str, path: str, **kwargs: Any) -> Any:
        if self.api_level is None:
            await self.async_detect_api_level()
        return await self._request(method, f"{self.api_url}{path}", **kwargs)

    async def async_get_status(self) -> NewsStatus:
        """Return the version and warnings of the News app."""
        data = await self._api("GET", "/status")
        if not isinstance(data, dict) or "version" not in data:
            raise CannotConnect("Unexpected answer from /status")
        warnings = data.get("warnings") or {}
        return NewsStatus(
            version=str(data["version"]),
            warnings={k: bool(v) for k, v in warnings.items()}
            if isinstance(warnings, dict)
            else {},
        )

    async def async_get_feeds(self) -> NewsFeeds:
        """Return all feeds."""
        data = await self._api("GET", "/feeds")
        if not isinstance(data, dict) or not isinstance(data.get("feeds"), list):
            raise CannotConnect("Unexpected answer from /feeds")
        return NewsFeeds(
            feeds=data["feeds"],
            starred_count=int(data.get("starredCount") or 0),
            newest_item_id=data.get("newestItemId"),
        )

    async def async_get_folders(self) -> list[dict[str, Any]]:
        """Return all folders."""
        data = await self._api("GET", "/folders")
        if not isinstance(data, dict) or not isinstance(data.get("folders"), list):
            raise CannotConnect("Unexpected answer from /folders")
        return data["folders"]

    async def async_get_items(
        self,
        item_type: ItemType = ItemType.ALL,
        *,
        item_id: int = 0,
        get_read: bool = False,
        batch_size: int = 20,
        offset: int = 0,
        oldest_first: bool = False,
    ) -> list[dict[str, Any]]:
        """Return items, newest first by default."""
        data = await self._api(
            "GET",
            "/items",
            params={
                "type": int(item_type),
                "id": item_id,
                "getRead": str(get_read).lower(),
                "batchSize": batch_size,
                "offset": offset,
                "oldestFirst": str(oldest_first).lower(),
            },
        )
        if not isinstance(data, dict) or not isinstance(data.get("items"), list):
            raise CannotConnect("Unexpected answer from /items")
        return data["items"]

    async def async_get_updated_items(
        self, last_modified: int, item_type: ItemType = ItemType.ALL, item_id: int = 0
    ) -> list[dict[str, Any]]:
        """Return items changed since a timestamp (seconds)."""
        data = await self._api(
            "GET",
            "/items/updated",
            params={"lastModified": last_modified, "type": int(item_type), "id": item_id},
        )
        if not isinstance(data, dict) or not isinstance(data.get("items"), list):
            raise CannotConnect("Unexpected answer from /items/updated")
        return data["items"]

    async def async_mark_items_read(self, item_ids: list[int]) -> None:
        """Mark items as read."""
        if item_ids:
            await self._api("POST", "/items/read/multiple", json={"itemIds": item_ids})

    async def async_mark_feed_read(self, feed_id: int, newest_item_id: int) -> None:
        """Mark all items of a feed as read."""
        await self._api("POST", f"/feeds/{feed_id}/read", json={"newestItemId": newest_item_id})

    async def async_mark_folder_read(self, folder_id: int, newest_item_id: int) -> None:
        """Mark all items of a folder as read."""
        await self._api("POST", f"/folders/{folder_id}/read", json={"newestItemId": newest_item_id})

    async def async_mark_all_read(self, newest_item_id: int) -> None:
        """Mark all items as read."""
        await self._api("POST", "/items/read", json={"newestItemId": newest_item_id})

    async def async_rename_feed(self, feed_id: int, title: str) -> None:
        """Rename a feed in Nextcloud News."""
        await self._api("POST", f"/feeds/{feed_id}/rename", json={"feedTitle": title})

    async def async_set_starred(self, item_ids: list[int], starred: bool) -> None:
        """Star or unstar items."""
        if not item_ids:
            return
        action = "star" if starred else "unstar"
        await self._api("POST", f"/items/{action}/multiple", json={"itemIds": item_ids})


async def async_fetch_all(
    client: NextcloudNewsClient, latest_items: int
) -> tuple[NewsStatus, NewsFeeds, list[dict[str, Any]], list[dict[str, Any]]]:
    """Fetch status, feeds, folders and the latest unread items concurrently."""
    if client.api_level is None:
        await client.async_detect_api_level()
    status, feeds, folders, items = await asyncio.gather(
        client.async_get_status(),
        client.async_get_feeds(),
        client.async_get_folders(),
        client.async_get_items(ItemType.ALL, get_read=False, batch_size=latest_items),
    )
    return status, feeds, folders, items
