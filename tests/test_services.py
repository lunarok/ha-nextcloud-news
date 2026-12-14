"""Tests for the Nextcloud News actions and events."""

from typing import Any

from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_capture_events
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.nextcloud_news.const import (
    CONF_USER_ID,
    DOMAIN,
    EVENT_FEED_ERROR,
    EVENT_NEW_ITEMS,
)

from .conftest import API, API_V13, load_fixture


def _posts(aioclient_mock: AiohttpClientMocker) -> list[tuple[str, Any]]:
    return [
        (str(url).removeprefix(API_V13), data)
        for method, url, data, _ in aioclient_mock.mock_calls
        if method == "POST"
    ]


def _mock_writes(aioclient_mock: AiohttpClientMocker) -> None:
    for path in (
        "/items/read/multiple",
        "/feeds/10/read",
        "/folders/1/read",
        "/items/read",
        "/items/star/multiple",
        "/items/unstar/multiple",
        "/feeds/12/rename",
    ):
        aioclient_mock.post(f"{API_V13}{path}")


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        ({"item_ids": [1200, 1150]}, ("/items/read/multiple", {"itemIds": [1200, 1150]})),
        ({"feed": "example news"}, ("/feeds/10/read", {"newestItemId": 1200})),
        ({"feed": 10}, ("/feeds/10/read", {"newestItemId": 1200})),
        ({"folder": "Tech"}, ("/folders/1/read", {"newestItemId": 1200})),
        ({"all": True}, ("/items/read", {"newestItemId": 1200})),
    ],
)
async def test_mark_read(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    data: dict[str, Any],
    expected: tuple[str, Any],
) -> None:
    _mock_writes(aioclient_mock)
    await hass.services.async_call(DOMAIN, "mark_read", data, blocking=True)
    assert _posts(aioclient_mock) == [expected]


@pytest.mark.usefixtures("init_integration")
async def test_mark_read_errors(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    with pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call(DOMAIN, "mark_read", {}, blocking=True)
    assert err.value.translation_key == "mark_read_target_required"

    with pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call(DOMAIN, "mark_read", {"feed": "Nope"}, blocking=True)
    assert err.value.translation_key == "feed_not_found"

    with pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call(DOMAIN, "mark_read", {"folder": 99}, blocking=True)
    assert err.value.translation_key == "folder_not_found"

    aioclient_mock.post(f"{API_V13}/items/read", status=500)
    with pytest.raises(HomeAssistantError) as err:
        await hass.services.async_call(DOMAIN, "mark_read", {"all": True}, blocking=True)
    assert err.value.translation_key == "action_failed"


@pytest.mark.usefixtures("init_integration")
async def test_star_and_unstar(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    _mock_writes(aioclient_mock)
    await hass.services.async_call(DOMAIN, "star", {"item_ids": 1200}, blocking=True)
    await hass.services.async_call(DOMAIN, "unstar", {"item_ids": [1150]}, blocking=True)
    assert _posts(aioclient_mock) == [
        ("/items/star/multiple", {"itemIds": [1200]}),
        ("/items/unstar/multiple", {"itemIds": [1150]}),
    ]


@pytest.mark.usefixtures("init_integration")
async def test_get_items(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    response = await hass.services.async_call(
        DOMAIN, "get_items", {"limit": 5}, blocking=True, return_response=True
    )
    assert response["count"] == 2
    assert response["items"][0] == {
        "id": 1200,
        "title": "Newest article",
        "url": "https://news.example.com/a/1200",
        "author": "Jane Doe",
        "published": "2025-12-14T08:13:20+00:00",
        "feed_id": 10,
        "feed": "Example News",
        "folder": "News",
        "unread": True,
        "starred": False,
    }
    url = str(aioclient_mock.mock_calls[-1][1])
    assert "type=3" in url
    assert "getRead=false" in url
    assert "batchSize=5" in url

    response = await hass.services.async_call(
        DOMAIN,
        "get_items",
        {"since": "2025-12-14 00:00:00+00:00"},
        blocking=True,
        return_response=True,
    )
    assert [item["id"] for item in response["items"]] == [1200]

    await hass.services.async_call(
        DOMAIN,
        "get_items",
        {"type": "feed", "feed": "Example Blog", "only_unread": False},
        blocking=True,
        return_response=True,
    )
    url = str(aioclient_mock.mock_calls[-1][1])
    assert "type=0" in url
    assert "id=11" in url
    assert "getRead=true" in url

    await hass.services.async_call(
        DOMAIN, "get_items", {"type": "starred"}, blocking=True, return_response=True
    )
    assert "type=2" in str(aioclient_mock.mock_calls[-1][1])

    with pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call(
            DOMAIN, "get_items", {"type": "folder"}, blocking=True, return_response=True
        )
    assert err.value.translation_key == "folder_required"


async def test_refresh_and_events(
    hass: HomeAssistant, init_integration: MockConfigEntry, aioclient_mock: AiohttpClientMocker
) -> None:
    new_items = async_capture_events(hass, EVENT_NEW_ITEMS)
    feed_errors = async_capture_events(hass, EVENT_FEED_ERROR)

    feeds = load_fixture("feeds.json")
    feeds["newestItemId"] = 1300
    feeds["feeds"][1]["updateErrorCount"] = 1
    feeds["feeds"][1]["lastUpdateError"] = "HTTP 500"
    items = load_fixture("items.json")
    items["items"].insert(0, {**items["items"][0], "id": 1300, "title": "Brand new", "feedId": 11})
    aioclient_mock.clear_requests()
    aioclient_mock.get(API, json=load_fixture("api.json"))
    aioclient_mock.get(f"{API_V13}/status", json=load_fixture("status.json"))
    aioclient_mock.get(f"{API_V13}/feeds", json=feeds)
    aioclient_mock.get(f"{API_V13}/folders", json=load_fixture("folders.json"))
    aioclient_mock.get(f"{API_V13}/items", json=items)

    await hass.services.async_call(DOMAIN, "refresh", {}, blocking=True)
    await hass.async_block_till_done()

    assert len(new_items) == 1
    assert new_items[0].data["count"] == 1
    assert new_items[0].data["feeds"] == ["Example Blog"]
    assert new_items[0].data["items"][0]["title"] == "Brand new"
    assert new_items[0].data["config_entry_id"] == init_integration.entry_id

    assert len(feed_errors) == 1
    assert feed_errors[0].data["title"] == "Example Blog"
    assert feed_errors[0].data["last_error"] == "HTTP 500"

    # Same data again: no new event.
    await hass.services.async_call(
        DOMAIN, "refresh", {"config_entry_id": init_integration.entry_id}, blocking=True
    )
    await hass.async_block_till_done()
    assert len(new_items) == 1
    assert len(feed_errors) == 1
    assert hass.states.get("sensor.nextcloud_news_alice_latest_article").state == "Brand new"


@pytest.mark.usefixtures("init_integration")
async def test_rename_feed(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    _mock_writes(aioclient_mock)
    await hass.services.async_call(
        DOMAIN, "rename_feed", {"feed": "Linux Weekly", "title": " LWN "}, blocking=True
    )
    assert _posts(aioclient_mock) == [("/feeds/12/rename", {"feedTitle": "LWN"})]


async def test_actions_use_the_account_of_the_caller(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    hass_admin_user,
) -> None:
    other_api = "https://cloud2.example.com/index.php/apps/news/api"
    aioclient_mock.get(other_api, json=load_fixture("api.json"))
    for route in ("status", "feeds", "folders", "items"):
        aioclient_mock.get(f"{other_api}/v1-3/{route}", json=load_fixture(f"{route}.json"))
    other = MockConfigEntry(
        domain=DOMAIN,
        unique_id="https://cloud2.example.com|bob",
        data={**init_integration.data, "url": "https://cloud2.example.com", "username": "bob"},
    )
    other.add_to_hass(hass)
    assert await hass.config_entries.async_setup(other.entry_id)
    await hass.async_block_till_done()
    _mock_writes(aioclient_mock)

    # Two accounts and no link: the account must be given.
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(DOMAIN, "mark_read", {"all": True}, blocking=True)

    hass.config_entries.async_update_entry(
        init_integration, options={CONF_USER_ID: hass_admin_user.id}
    )
    await hass.services.async_call(
        DOMAIN,
        "mark_read",
        {"all": True},
        blocking=True,
        context=Context(user_id=hass_admin_user.id),
    )
    posts = [str(url) for method, url, _, _ in aioclient_mock.mock_calls if method == "POST"]
    assert posts == [f"{API_V13}/items/read"]
