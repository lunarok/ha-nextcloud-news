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
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CONF_TOP_FEEDS, DEFAULT_TOP_FEEDS, SUMMARY_SEPARATOR
from .coordinator import NewsData, NextcloudNewsConfigEntry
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
