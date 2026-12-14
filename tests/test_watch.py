"""Tests of the folder sensors, the keywords and the repair issues."""

from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er, issue_registry as ir
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_capture_events
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.nextcloud_news.const import (
    CONF_ERROR_THRESHOLD,
    CONF_FOLDER_SENSORS,
    CONF_KEYWORD_NOTIFY,
    CONF_KEYWORDS,
    DOMAIN,
    EVENT_KEYWORD_FOUND,
)
from custom_components.nextcloud_news.coordinator import find_keyword, issue_id, parse_keywords

from .conftest import API, API_V13, load_fixture

TECH = "sensor.nextcloud_news_alice_tech_unread"
NEWS = "sensor.nextcloud_news_alice_news_unread"


def _mock_api(
    aioclient_mock: AiohttpClientMocker,
    feeds: dict[str, Any] | None = None,
    folders: dict[str, Any] | None = None,
    items: dict[str, Any] | None = None,
) -> None:
    aioclient_mock.clear_requests()
    aioclient_mock.get(API, json=load_fixture("api.json"))
    aioclient_mock.get(f"{API_V13}/status", json=load_fixture("status.json"))
    aioclient_mock.get(f"{API_V13}/feeds", json=feeds or load_fixture("feeds.json"))
    aioclient_mock.get(f"{API_V13}/folders", json=folders or load_fixture("folders.json"))
    aioclient_mock.get(f"{API_V13}/items", json=items or load_fixture("items.json"))


async def _setup(hass: HomeAssistant, entry: MockConfigEntry, **options: Any) -> MockConfigEntry:
    entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(entry, options=options)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


@pytest.mark.usefixtures("init_integration")
async def test_no_folder_sensors_by_default(hass: HomeAssistant) -> None:
    assert hass.states.get(TECH) is None


@pytest.mark.usefixtures("news_api")
async def test_folder_sensors(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    entity_registry: er.EntityRegistry,
) -> None:
    entry = await _setup(hass, mock_config_entry, **{CONF_FOLDER_SENSORS: True})

    tech = hass.states.get(TECH)
    assert tech.state == "6"
    assert tech.attributes["folder_id"] == 1
    assert [feed["title"] for feed in tech.attributes["feeds"]] == ["Example Blog", "Linux Weekly"]
    assert hass.states.get(NEWS).state == "5"

    # A folder is added, another one is deleted.
    feeds = load_fixture("feeds.json")
    feeds["feeds"][0]["folderId"] = 3
    _mock_api(
        aioclient_mock,
        feeds=feeds,
        folders={"folders": [{"id": 1, "name": "Tech"}, {"id": 3, "name": "Science"}]},
    )
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()

    assert hass.states.get("sensor.nextcloud_news_alice_science_unread").state == "5"
    assert hass.states.get(NEWS) is None
    assert (
        entity_registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_folder_2") is None
    )

    # Disabling the option removes the folder sensors.
    result = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(result["flow_id"], {})
    await hass.async_block_till_done()
    assert hass.states.get(TECH) is None
    assert (
        entity_registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_folder_1") is None
    )


def test_parse_and_find_keywords() -> None:
    keywords = parse_keywords(" Linux, météo\nHome Assistant;linux ,, ")
    assert keywords == ["Linux", "météo", "Home Assistant"]
    assert find_keyword(keywords, "Bulletin METEO du jour") == "météo"
    assert find_keyword(keywords, "New home assistant release") == "Home Assistant"
    assert find_keyword(keywords, "Linuxfr news") is None
    assert find_keyword([], "Linux") is None


async def _new_article(
    hass: HomeAssistant, entry: MockConfigEntry, aioclient_mock: AiohttpClientMocker, title: str
) -> None:
    feeds = load_fixture("feeds.json")
    feeds["newestItemId"] = 1300
    items = load_fixture("items.json")
    items["items"].insert(0, {**items["items"][0], "id": 1300, "title": title, "feedId": 12})
    _mock_api(aioclient_mock, feeds=feeds, items=items)
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()


@pytest.mark.usefixtures("news_api")
async def test_keyword_event_and_notification(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry, aioclient_mock: AiohttpClientMocker
) -> None:
    entry = await _setup(hass, mock_config_entry, **{CONF_KEYWORDS: "kernel, Météo"})
    found = async_capture_events(hass, EVENT_KEYWORD_FOUND)

    await _new_article(hass, entry, aioclient_mock, "Linux kernel 7.0 is out")

    assert len(found) == 1
    assert found[0].data["keyword"] == "kernel"
    assert found[0].data["item"]["title"] == "Linux kernel 7.0 is out"
    assert found[0].data["config_entry_id"] == entry.entry_id
    notifications = hass.data["persistent_notification"]
    notification = notifications[f"{DOMAIN}_keywords_{entry.entry_id}"]
    assert "1 article" in notification["title"]
    assert "**kernel**" in notification["message"]
    assert "Linux Weekly" in notification["message"]


@pytest.mark.usefixtures("news_api")
async def test_keyword_without_notification(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry, aioclient_mock: AiohttpClientMocker
) -> None:
    entry = await _setup(
        hass, mock_config_entry, **{CONF_KEYWORDS: "kernel", CONF_KEYWORD_NOTIFY: False}
    )
    found = async_capture_events(hass, EVENT_KEYWORD_FOUND)

    await _new_article(hass, entry, aioclient_mock, "Kernel news")
    await _new_article(hass, entry, aioclient_mock, "Nothing to see")

    assert len(found) == 1
    assert f"{DOMAIN}_keywords_{entry.entry_id}" not in hass.data.get("persistent_notification", {})


async def test_feed_error_issue(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    issue_registry: ir.IssueRegistry,
) -> None:
    entry = init_integration
    issue = issue_registry.async_get_issue(DOMAIN, issue_id(entry.entry_id, 13))
    assert issue is not None
    assert issue.translation_key == "feed_error"
    assert issue.translation_placeholders["title"] == "Broken Feed"
    assert issue.translation_placeholders["errors"] == "12"
    assert issue.learn_more_url == "https://cloud.example.com/index.php/apps/news/feed/13"

    # The feed recovers: the issue goes away.
    feeds = load_fixture("feeds.json")
    feeds["feeds"][3]["updateErrorCount"] = 0
    _mock_api(aioclient_mock, feeds=feeds)
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert issue_registry.async_get_issue(DOMAIN, issue_id(entry.entry_id, 13)) is None


@pytest.mark.usefixtures("news_api")
async def test_error_threshold_and_remove_entry(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry, issue_registry: ir.IssueRegistry
) -> None:
    entry = await _setup(hass, mock_config_entry, **{CONF_ERROR_THRESHOLD: 20})
    assert issue_registry.async_get_issue(DOMAIN, issue_id(entry.entry_id, 13)) is None

    hass.config_entries.async_update_entry(entry, options={CONF_ERROR_THRESHOLD: 5})
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert issue_registry.async_get_issue(DOMAIN, issue_id(entry.entry_id, 13)) is not None

    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert issue_registry.async_get_issue(DOMAIN, issue_id(entry.entry_id, 13)) is None
