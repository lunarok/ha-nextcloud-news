"""Tests for the Nextcloud News sensors and binary sensors."""

from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.nextcloud_news.const import (
    CONF_SCAN_INTERVAL,
    CONF_THRESHOLD,
    CONF_TOP_FEEDS,
)
from custom_components.nextcloud_news.coordinator import clean_title

from .conftest import API, API_V13, load_fixture


@pytest.mark.usefixtures("init_integration")
async def test_sensors(hass: HomeAssistant) -> None:
    unread = hass.states.get("sensor.nextcloud_news_alice_unread_articles")
    assert unread.state == "12"
    assert unread.attributes["unit_of_measurement"] == "articles"
    assert unread.attributes["state_class"] == "measurement"

    busiest = hass.states.get("sensor.nextcloud_news_alice_busiest_feeds")
    assert busiest.state == "Example News"
    assert busiest.attributes["summary"] == (
        "Example News (5) · Example Blog (3) · Linux Weekly (3) · Broken Feed (1)"
    )
    assert busiest.attributes["feeds"][0] == {
        "title": "Example News",
        "unread": 5,
        "url": "https://news.example.com/",
        "favicon": "https://news.example.com/favicon.ico",
        "folder": "News",
    }
    assert busiest.attributes["feeds"][3]["url"] == "https://broken.example.com/feed"
    assert busiest.attributes["feeds"][3]["folder"] is None
    assert len(busiest.attributes["feeds"]) == 4

    assert hass.states.get("sensor.nextcloud_news_alice_starred_articles").state == "3"
    latest = hass.states.get("sensor.nextcloud_news_alice_latest_article")
    assert latest.state == "Newest article"
    assert latest.attributes["feed"] == "Example News"
    assert latest.attributes["url"] == "https://news.example.com/a/1200"
    assert latest.attributes["published"] == "2025-12-14T08:13:20+00:00"
    assert latest.attributes["id"] == 1200
    assert hass.states.get("sensor.nextcloud_news_alice_feeds").state == "5"


@pytest.mark.parametrize(
    ("title", "expected"),
    [
        ("Journal du GeekJournal du Geek", "Journal du Geek"),
        ("Korben Korben", "Korben"),
        ("  Example   News ", "Example News"),
        ("AA", "A"),
        ("Bob", "Bob"),
        ("abcab", "abcab"),
    ],
)
def test_clean_title(title: str, expected: str) -> None:
    assert clean_title(title) == expected


@pytest.mark.usefixtures("init_integration")
async def test_binary_sensors(hass: HomeAssistant) -> None:
    above = hass.states.get("binary_sensor.nextcloud_news_alice_above_threshold")
    assert above.state == STATE_OFF
    assert above.attributes["threshold"] == 50

    errors = hass.states.get("binary_sensor.nextcloud_news_alice_feeds_in_error")
    assert errors.state == STATE_ON
    assert errors.attributes["device_class"] == "problem"
    assert errors.attributes["feeds"] == [
        {
            "title": "Broken Feed",
            "errors": 12,
            "last_error": "cURL error 6: Could not resolve host",
            "url": "https://broken.example.com/feed",
        }
    ]

    health = hass.states.get("binary_sensor.nextcloud_news_alice_news_health")
    assert health.state == STATE_OFF
    assert health.attributes["cron_misconfigured"] is False


async def test_options_change_threshold_and_summary(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    result = await hass.config_entries.options.async_init(init_integration.entry_id)
    await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_SCAN_INTERVAL: 15, CONF_THRESHOLD: 10, CONF_TOP_FEEDS: 2}
    )
    await hass.async_block_till_done()
    assert hass.states.get("binary_sensor.nextcloud_news_alice_above_threshold").state == STATE_ON
    busiest = hass.states.get("sensor.nextcloud_news_alice_busiest_feeds")
    assert busiest.attributes["summary"] == "Example News (5) · Example Blog (3)"


async def test_version_sensor_disabled_by_default(
    hass: HomeAssistant, init_integration: MockConfigEntry, entity_registry: er.EntityRegistry
) -> None:
    entry = entity_registry.async_get("sensor.nextcloud_news_alice_news_version")
    assert entry is not None
    assert entry.disabled_by is er.RegistryEntryDisabler.INTEGRATION


async def test_no_unread_and_unavailable(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    feeds = load_fixture("feeds.json")
    for feed in feeds["feeds"]:
        feed["unreadCount"] = 0
    aioclient_mock.clear_requests()
    aioclient_mock.get(API, json=load_fixture("api.json"))
    aioclient_mock.get(f"{API_V13}/status", json=load_fixture("status.json"))
    aioclient_mock.get(f"{API_V13}/feeds", json=feeds)
    aioclient_mock.get(f"{API_V13}/folders", json=load_fixture("folders.json"))
    aioclient_mock.get(f"{API_V13}/items", json={"items": []})
    await init_integration.runtime_data.async_refresh()
    await hass.async_block_till_done()

    assert hass.states.get("sensor.nextcloud_news_alice_unread_articles").state == "0"
    busiest = hass.states.get("sensor.nextcloud_news_alice_busiest_feeds")
    assert busiest.state == "unknown"
    assert busiest.attributes["feeds"] == []
    assert busiest.attributes["summary"] == ""
    assert hass.states.get("sensor.nextcloud_news_alice_latest_article").state == "unknown"

    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{API_V13}/status", status=500)
    aioclient_mock.get(f"{API_V13}/feeds", status=500)
    aioclient_mock.get(f"{API_V13}/folders", status=500)
    aioclient_mock.get(f"{API_V13}/items", status=500)
    await init_integration.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.get("sensor.nextcloud_news_alice_unread_articles").state == STATE_UNAVAILABLE
