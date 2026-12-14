"""Common fixtures for the Nextcloud News tests."""

from collections.abc import Generator
import json
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, patch

from homeassistant.const import CONF_PASSWORD, CONF_URL, CONF_USERNAME, CONF_VERIFY_SSL
from homeassistant.core import HomeAssistant
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.nextcloud_news.const import DOMAIN

FIXTURES = Path(__file__).parent / "fixtures"
BASE_URL = "https://cloud.example.com"
API = f"{BASE_URL}/index.php/apps/news/api"
API_V13 = f"{API}/v1-3"

ENTRY_DATA = {
    CONF_URL: BASE_URL,
    CONF_USERNAME: "alice",
    CONF_PASSWORD: "app-password",
    CONF_VERIFY_SSL: True,
}


def load_fixture(name: str) -> Any:
    """Load a JSON fixture."""
    return json.loads((FIXTURES / name).read_text("utf-8"))


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations: None) -> None:
    """Let Home Assistant load the integration from custom_components."""


@pytest.fixture
def mock_setup_entry() -> Generator[AsyncMock]:
    """Do not set up the entry created by the config flow."""
    with patch("custom_components.nextcloud_news.async_setup_entry", return_value=True) as mock:
        yield mock


@pytest.fixture
def mock_config_entry() -> MockConfigEntry:
    """Return the config entry of a test account."""
    return MockConfigEntry(
        domain=DOMAIN,
        title="alice (cloud.example.com)",
        unique_id=f"{BASE_URL}|alice",
        data=ENTRY_DATA,
    )


@pytest.fixture
def news_api(aioclient_mock: AiohttpClientMocker) -> AiohttpClientMocker:
    """Answer the News API routes with the fixtures."""
    aioclient_mock.get(API, json=load_fixture("api.json"))
    aioclient_mock.get(f"{API_V13}/status", json=load_fixture("status.json"))
    aioclient_mock.get(f"{API_V13}/feeds", json=load_fixture("feeds.json"))
    aioclient_mock.get(f"{API_V13}/folders", json=load_fixture("folders.json"))
    aioclient_mock.get(f"{API_V13}/items", json=load_fixture("items.json"))
    return aioclient_mock


@pytest.fixture
async def init_integration(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry, news_api: AiohttpClientMocker
) -> MockConfigEntry:
    """Set up the integration with the fixtures."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()
    return mock_config_entry
