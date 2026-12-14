"""Base entity for Nextcloud News."""

from __future__ import annotations

from homeassistant.const import CONF_URL, CONF_USERNAME
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import NextcloudNewsCoordinator


class NextcloudNewsEntity(CoordinatorEntity[NextcloudNewsCoordinator]):
    """An entity of a Nextcloud News account."""

    _attr_has_entity_name = True

    def __init__(
        self, coordinator: NextcloudNewsCoordinator, description: EntityDescription
    ) -> None:
        """Initialize the entity."""
        super().__init__(coordinator)
        self.entity_description = description
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        url = entry.data[CONF_URL]
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=f"Nextcloud News ({entry.data[CONF_USERNAME]})",
            manufacturer="Nextcloud",
            model="News",
            sw_version=coordinator.data.version if coordinator.data else None,
            configuration_url=f"{url}/index.php/apps/news/",
            entry_type=DeviceEntryType.SERVICE,
        )
