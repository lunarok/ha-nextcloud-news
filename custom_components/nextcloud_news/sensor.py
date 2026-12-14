"""Sensors of Nextcloud News."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import (
    CONF_FOLDER_SENSORS,
    CONF_TOP_FEEDS,
    DEFAULT_FOLDER_SENSORS,
    DEFAULT_TOP_FEEDS,
    SUMMARY_SEPARATOR,
)
from .coordinator import NewsData, NextcloudNewsConfigEntry, NextcloudNewsCoordinator
from .entity import NextcloudNewsEntity

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class NewsSensorEntityDescription(SensorEntityDescription):
    """Describe a Nextcloud News sensor."""

    value_fn: Callable[[NewsData], Any]
    attributes_fn: Callable[[NewsData, int], dict[str, Any]] | None = None
    unrecorded_attributes: frozenset[str] = frozenset()


def _feed_attributes(data: NewsData, top: int) -> dict[str, Any]:
    feeds = data.busiest_feeds
    return {
        "feeds": [
            {
                "title": feed.title,
                "unread": feed.unread,
                "url": feed.link or feed.url,
                "favicon": feed.favicon,
                "folder": feed.folder,
            }
            for feed in feeds
        ],
        "summary": SUMMARY_SEPARATOR.join(f"{f.title} ({f.unread})" for f in feeds[:top]),
    }


def _latest_attributes(data: NewsData, top: int) -> dict[str, Any]:
    if not data.latest_items:
        return {}
    item = data.latest_items[0]
    return {
        "id": item.id,
        "feed": item.feed,
        "url": item.url,
        "author": item.author,
        "published": item.published.isoformat() if item.published else None,
    }


SENSORS: tuple[NewsSensorEntityDescription, ...] = (
    NewsSensorEntityDescription(
        key="unread",
        translation_key="unread",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.unread,
    ),
    NewsSensorEntityDescription(
        key="busiest_feeds",
        translation_key="busiest_feeds",
        value_fn=lambda data: data.busiest_feeds[0].title if data.busiest_feeds else None,
        attributes_fn=_feed_attributes,
        unrecorded_attributes=frozenset({"feeds", "summary"}),
    ),
    NewsSensorEntityDescription(
        key="latest_article",
        translation_key="latest_article",
        value_fn=lambda data: data.latest_items[0].title[:255] if data.latest_items else None,
        attributes_fn=_latest_attributes,
    ),
    NewsSensorEntityDescription(
        key="starred",
        translation_key="starred",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.starred,
    ),
    NewsSensorEntityDescription(
        key="feeds",
        translation_key="feeds",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda data: len(data.feeds),
    ),
    NewsSensorEntityDescription(
        key="news_version",
        translation_key="news_version",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda data: data.version,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: NextcloudNewsConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensors."""
    coordinator = entry.runtime_data
    async_add_entities(NewsSensor(coordinator, description) for description in SENSORS)

    registry = er.async_get(hass)
    prefix = f"{entry.entry_id}_{FOLDER_KEY}_"
    if not entry.options.get(CONF_FOLDER_SENSORS, DEFAULT_FOLDER_SENSORS):
        _remove_folder_entities(registry, entry.entry_id, prefix, keep=set())
        return

    added: set[int] = set()

    @callback
    def _sync_folders() -> None:
        folders = coordinator.data.folders if coordinator.data else {}
        new = [folder_id for folder_id in folders if folder_id not in added]
        if new:
            added.update(new)
            async_add_entities(FolderSensor(coordinator, folder_id) for folder_id in new)
        gone = added - folders.keys()
        if gone:
            added.difference_update(gone)
        _remove_folder_entities(
            registry, entry.entry_id, prefix, keep={f"{prefix}{i}" for i in folders}
        )

    _sync_folders()
    entry.async_on_unload(coordinator.async_add_listener(_sync_folders))


def _remove_folder_entities(
    registry: er.EntityRegistry, entry_id: str, prefix: str, keep: set[str]
) -> None:
    """Remove the folder sensors of deleted folders (or all, when disabled)."""
    for entity in er.async_entries_for_config_entry(registry, entry_id):
        if (
            entity.domain == "sensor"
            and entity.unique_id.startswith(prefix)
            and entity.unique_id not in keep
        ):
            registry.async_remove(entity.entity_id)


class NewsSensor(NextcloudNewsEntity, SensorEntity):
    """A Nextcloud News sensor."""

    entity_description: NewsSensorEntityDescription

    def __init__(self, coordinator, description: NewsSensorEntityDescription) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, description)
        self._unrecorded_attributes = description.unrecorded_attributes

    @property
    def native_value(self) -> Any:
        """Return the state."""
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return the attributes."""
        if self.entity_description.attributes_fn is None:
            return None
        top = self.coordinator.config_entry.options.get(CONF_TOP_FEEDS, DEFAULT_TOP_FEEDS)
        return self.entity_description.attributes_fn(self.coordinator.data, top)


FOLDER_KEY = "folder"


class FolderSensor(NextcloudNewsEntity, SensorEntity):
    """Unread articles of one folder."""

    _attr_translation_key = "folder_unread"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _unrecorded_attributes = frozenset({"feeds"})

    def __init__(self, coordinator: NextcloudNewsCoordinator, folder_id: int) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, SensorEntityDescription(key=f"{FOLDER_KEY}_{folder_id}"))
        self.folder_id = folder_id
        self._attr_translation_placeholders = {"folder": self._folder_name}

    @property
    def _folder_name(self) -> str:
        data = self.coordinator.data
        return data.folders.get(self.folder_id, str(self.folder_id)) if data else ""

    @property
    def available(self) -> bool:
        """Return False once the folder is gone."""
        data = self.coordinator.data
        return super().available and data is not None and self.folder_id in data.folders

    @property
    def native_value(self) -> int | None:
        """Return the unread articles of the folder."""
        if not self.available:
            return None
        return sum(
            feed.unread for feed in self.coordinator.data.feeds if feed.folder_id == self.folder_id
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return the feeds of the folder with unread articles."""
        if not self.available:
            return None
        return {
            "folder_id": self.folder_id,
            "feeds": [
                {"title": feed.title, "unread": feed.unread}
                for feed in self.coordinator.data.busiest_feeds
                if feed.folder_id == self.folder_id
            ],
        }
