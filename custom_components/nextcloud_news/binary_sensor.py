"""Binary sensors of Nextcloud News."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CONF_THRESHOLD, DEFAULT_THRESHOLD
from .coordinator import NewsData, NextcloudNewsConfigEntry
from .entity import NextcloudNewsEntity

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class NewsBinarySensorEntityDescription(BinarySensorEntityDescription):
    """Describe a Nextcloud News binary sensor."""

    is_on_fn: Callable[[NewsData, dict[str, Any]], bool]
    attributes_fn: Callable[[NewsData, dict[str, Any]], dict[str, Any]] | None = None


def _threshold(options: dict[str, Any]) -> int:
    return int(options.get(CONF_THRESHOLD, DEFAULT_THRESHOLD))


BINARY_SENSORS: tuple[NewsBinarySensorEntityDescription, ...] = (
    NewsBinarySensorEntityDescription(
        key="above_threshold",
        translation_key="above_threshold",
        is_on_fn=lambda data, options: data.unread > _threshold(options),
        attributes_fn=lambda data, options: {"threshold": _threshold(options)},
    ),
    NewsBinarySensorEntityDescription(
        key="feeds_in_error",
        translation_key="feeds_in_error",
        device_class=BinarySensorDeviceClass.PROBLEM,
        is_on_fn=lambda data, options: bool(data.feeds_in_error),
        attributes_fn=lambda data, options: {
            "feeds": [
                {
                    "title": feed.title,
                    "errors": feed.errors,
                    "last_error": feed.last_error,
                    "url": feed.url,
                }
                for feed in data.feeds_in_error
            ]
        },
    ),
    NewsBinarySensorEntityDescription(
        key="news_health",
        translation_key="news_health",
        device_class=BinarySensorDeviceClass.PROBLEM,
        entity_category=EntityCategory.DIAGNOSTIC,
        is_on_fn=lambda data, options: any(data.warnings.values()),
        attributes_fn=lambda data, options: {
            "cron_misconfigured": data.warnings.get("improperlyConfiguredCron", False),
            "db_charset_incorrect": data.warnings.get("incorrectDbCharset", False),
        },
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: NextcloudNewsConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the binary sensors."""
    coordinator = entry.runtime_data
    async_add_entities(NewsBinarySensor(coordinator, description) for description in BINARY_SENSORS)


class NewsBinarySensor(NextcloudNewsEntity, BinarySensorEntity):
    """A Nextcloud News binary sensor."""

    entity_description: NewsBinarySensorEntityDescription
    _unrecorded_attributes = frozenset({"feeds"})

    @property
    def is_on(self) -> bool:
        """Return the state."""
        return self.entity_description.is_on_fn(
            self.coordinator.data, self.coordinator.config_entry.options
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return the attributes."""
        if self.entity_description.attributes_fn is None:
            return None
        return self.entity_description.attributes_fn(
            self.coordinator.data, self.coordinator.config_entry.options
        )
