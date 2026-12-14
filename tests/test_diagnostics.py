"""Tests for the Nextcloud News diagnostics."""

from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.nextcloud_news.diagnostics import async_get_config_entry_diagnostics


async def test_diagnostics_redact_secrets(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    diag = await async_get_config_entry_diagnostics(hass, init_integration)
    text = str(diag)
    for secret in (
        "app-password",
        "alice",
        "cloud.example.com",
        "Example News",
        "news.example.com",
    ):
        assert secret not in text
    assert diag["api_level"] == "v1-3"
    assert diag["news"]["version"] == "29.0.0"
    assert diag["news"]["unread"] == 12
    assert diag["news"]["feeds"][3]["errors"] == 12


async def test_diagnostics_redact_keywords(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    hass.config_entries.async_update_entry(
        init_integration, options={**init_integration.options, "keywords": "private topic"}
    )
    diag = await async_get_config_entry_diagnostics(hass, init_integration)
    assert "private topic" not in str(diag)
    assert diag["entry"]["options"]["keywords"] == "**REDACTED**"
