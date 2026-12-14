"""Tests for the websocket commands and the card registration."""

from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.nextcloud_news.const import CONF_USER_ID
from custom_components.nextcloud_news.frontend import CARD_FILE, WWW

from .conftest import API_V13, load_fixture


async def test_accounts_and_data(
    hass: HomeAssistant, init_integration: MockConfigEntry, hass_ws_client, hass_admin_user
) -> None:
    hass.states.async_set(
        "person.alice", "home", {"user_id": hass_admin_user.id, "friendly_name": "Alice"}
    )
    hass.config_entries.async_update_entry(
        init_integration, options={CONF_USER_ID: hass_admin_user.id}
    )
    client = await hass_ws_client(hass)

    await client.send_json_auto_id({"type": "nextcloud_news/accounts"})
    msg = await client.receive_json()
    assert msg["success"]
    assert msg["result"]["accounts"] == [
        {
            "entry_id": init_integration.entry_id,
            "title": "alice (cloud.example.com)",
            "person": "Alice",
            "is_current_user": True,
        }
    ]

    await client.send_json_auto_id({"type": "nextcloud_news/data", "max_items": 1})
    msg = await client.receive_json()
    assert msg["success"]
    data = msg["result"]
    assert data["entry_id"] == init_integration.entry_id
    assert data["news_url"] == "https://cloud.example.com/index.php/apps/news/"
    assert data["unread_entity"] == "sensor.nextcloud_news_alice_unread_articles"
    assert data["unread"] == 12
    assert data["starred"] == 3
    assert data["feeds_in_error"] == 1
    assert [f["name"] for f in data["folders"]] == ["News", "Tech"]
    assert [f["title"] for f in data["folders"][1]["feeds"]] == ["Example Blog", "Linux Weekly"]
    assert data["folders"][1]["unread"] == 6
    assert [f["title"] for f in data["feeds"]] == ["Broken Feed", "Quiet Feed"]
    assert [i["id"] for i in data["items"]] == [1200]


async def test_data_with_read_items(
    hass: HomeAssistant, init_integration: MockConfigEntry, hass_ws_client, aioclient_mock
) -> None:
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {
            "type": "nextcloud_news/data",
            "entry_id": init_integration.entry_id,
            "max_items": 50,
            "only_unread": False,
        }
    )
    msg = await client.receive_json()
    assert msg["success"]
    url = str(aioclient_mock.mock_calls[-1][1])
    assert url.startswith(f"{API_V13}/items?")
    assert "getRead=true" in url
    assert "batchSize=50" in url


async def test_no_account_for_the_user(
    hass: HomeAssistant, init_integration: MockConfigEntry, hass_ws_client, aioclient_mock
) -> None:
    # A second loaded account and no link: the card must be told to choose.
    other_api = "https://cloud2.example.com/index.php/apps/news/api"
    aioclient_mock.get(other_api, json=load_fixture("api.json"))
    for route in ("status", "feeds", "folders", "items"):
        aioclient_mock.get(f"{other_api}/v1-3/{route}", json=load_fixture(f"{route}.json"))
    other = MockConfigEntry(
        domain="nextcloud_news",
        unique_id="https://cloud2.example.com|bob",
        data={**init_integration.data, "url": "https://cloud2.example.com", "username": "bob"},
    )
    other.add_to_hass(hass)
    assert await hass.config_entries.async_setup(other.entry_id)

    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "nextcloud_news/data"})
    msg = await client.receive_json()
    assert not msg["success"]
    assert msg["error"]["code"] == "no_account"


def test_card_is_shipped() -> None:
    card = WWW / CARD_FILE
    assert card.is_file()
    assert "nextcloud-news-card" in card.read_text("utf-8")
