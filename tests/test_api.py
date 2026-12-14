"""Tests for the Nextcloud News API client."""

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
import pytest
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.nextcloud_news.api import (
    CannotConnect,
    ItemType,
    NextcloudNewsClient,
    UnsupportedVersion,
)

from .conftest import API, API_V13, BASE_URL


@pytest.fixture
async def client(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> NextcloudNewsClient:
    return NextcloudNewsClient(async_get_clientsession(hass), BASE_URL, "alice", "app-password")


async def test_api_level_and_basic_auth(
    client: NextcloudNewsClient, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(API, json={"apiLevels": ["v1-2", "v1-3", "v2"]})
    aioclient_mock.get(f"{API_V13}/version", json={"version": "29.0.0"})
    assert await client.async_detect_api_level() == "v1-3"
    assert client.api_url == API_V13
    headers = aioclient_mock.mock_calls[0][3]
    assert headers["Authorization"] == "Basic YWxpY2U6YXBwLXBhc3N3b3Jk"


async def test_unsupported_api_level(
    client: NextcloudNewsClient, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(API, json={"apiLevels": ["v1-2"]})
    with pytest.raises(UnsupportedVersion):
        await client.async_detect_api_level()


async def test_unexpected_answers(
    client: NextcloudNewsClient, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(API, json={"apiLevels": ["v1-3"]})
    aioclient_mock.get(f"{API_V13}/feeds", json={"oops": True})
    aioclient_mock.get(f"{API_V13}/status", text="<html>proxy error</html>")
    with pytest.raises(CannotConnect):
        await client.async_get_feeds()
    with pytest.raises(CannotConnect):
        await client.async_get_status()


async def test_items_and_write_routes(
    client: NextcloudNewsClient, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(API, json={"apiLevels": ["v1-3"]})
    aioclient_mock.get(f"{API_V13}/items", json={"items": [{"id": 1}]})
    aioclient_mock.get(f"{API_V13}/items/updated", json={"items": []})
    aioclient_mock.post(f"{API_V13}/items/read/multiple")
    aioclient_mock.post(f"{API_V13}/feeds/10/read")
    aioclient_mock.post(f"{API_V13}/folders/2/read")
    aioclient_mock.post(f"{API_V13}/items/read")
    aioclient_mock.post(f"{API_V13}/items/star/multiple")

    assert await client.async_get_items(ItemType.STARRED, batch_size=5) == [{"id": 1}]
    assert await client.async_get_updated_items(1700000000) == []
    await client.async_mark_items_read([1, 2])
    await client.async_mark_items_read([])
    await client.async_mark_feed_read(10, 1200)
    await client.async_mark_folder_read(2, 1200)
    await client.async_mark_all_read(1200)
    await client.async_set_starred([1], True)

    calls = [(method, str(url), data) for method, url, data, _ in aioclient_mock.mock_calls]
    items_call = calls[1]
    assert items_call[1].startswith(f"{API_V13}/items?")
    assert "type=2" in items_call[1]
    assert "batchSize=5" in items_call[1]
    assert "getRead=false" in items_call[1]
    assert ("POST", f"{API_V13}/items/read/multiple", {"itemIds": [1, 2]}) in calls
    assert ("POST", f"{API_V13}/feeds/10/read", {"newestItemId": 1200}) in calls
    assert ("POST", f"{API_V13}/items/star/multiple", {"itemIds": [1]}) in calls
    assert len([c for c in calls if c[1].endswith("/items/read/multiple")]) == 1
