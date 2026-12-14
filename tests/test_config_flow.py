"""Tests for the Nextcloud News config flow."""

from unittest.mock import AsyncMock

from homeassistant.config_entries import SOURCE_USER
from homeassistant.const import CONF_PASSWORD, CONF_URL, CONF_USERNAME, CONF_VERIFY_SSL
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers.selector import SelectSelector
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.nextcloud_news.config_flow import normalize_url
from custom_components.nextcloud_news.const import (
    CONF_ERROR_THRESHOLD,
    CONF_FOLDER_SENSORS,
    CONF_KEYWORD_NOTIFY,
    CONF_KEYWORDS,
    CONF_SCAN_INTERVAL,
    CONF_THRESHOLD,
    CONF_TOP_FEEDS,
    CONF_USER_ID,
    DOMAIN,
)

from .conftest import API, API_V13, BASE_URL, ENTRY_DATA

USER_INPUT = {
    CONF_URL: "https://cloud.example.com/index.php/",
    CONF_USERNAME: " alice ",
    CONF_PASSWORD: "app-password",
    CONF_VERIFY_SSL: True,
}


@pytest.mark.usefixtures("news_api")
async def test_user_flow_creates_entry(hass: HomeAssistant, mock_setup_entry: AsyncMock) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"
    assert result["errors"] == {}
    assert result["description_placeholders"]["example_url"] == "https://cloud.example.com"

    result = await hass.config_entries.flow.async_configure(result["flow_id"], USER_INPUT)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "alice (cloud.example.com)"
    assert result["data"] == ENTRY_DATA
    assert result["result"].unique_id == "https://cloud.example.com|alice"
    assert len(mock_setup_entry.mock_calls) == 1


@pytest.mark.parametrize(
    ("route", "kwargs", "error"),
    [
        (API, {"status": 401}, "invalid_auth"),
        (API, {"status": 404}, "news_not_found"),
        (API, {"status": 502}, "cannot_connect"),
        (API, {"text": "<html>login</html>"}, "cannot_connect"),
        (API, {"exc": TimeoutError()}, "cannot_connect"),
        (API, {"json": {"apiLevels": ["v1-2"]}}, "unsupported_version"),
        (
            f"{API_V13}/status",
            {"json": {"version": "12.0.0", "warnings": {}}},
            "unsupported_version",
        ),
    ],
)
async def test_user_flow_errors(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    mock_setup_entry: AsyncMock,
    route: str,
    kwargs: dict,
    error: str,
) -> None:
    # The first matching mock answers: the failing route comes first.
    aioclient_mock.get(route, **kwargs)
    aioclient_mock.get(API, json={"apiLevels": ["v1-2", "v1-3"]})
    aioclient_mock.get(f"{API_V13}/status", json={"version": "29.0.0", "warnings": {}})

    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], USER_INPUT)
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": error}
    assert mock_setup_entry.call_count == 0

    aioclient_mock.clear_requests()
    aioclient_mock.get(API, json={"apiLevels": ["v1-2", "v1-3"]})
    aioclient_mock.get(f"{API_V13}/status", json={"version": "29.0.0", "warnings": {}})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], USER_INPUT)
    assert result["type"] is FlowResultType.CREATE_ENTRY


async def test_user_flow_unknown_error(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, mock_setup_entry: AsyncMock
) -> None:
    aioclient_mock.get(API, exc=ValueError("boom"))
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], USER_INPUT)
    assert result["errors"] == {"base": "unknown"}


async def test_user_flow_invalid_url(hass: HomeAssistant, mock_setup_entry: AsyncMock) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {**USER_INPUT, CONF_URL: "cloud.example.com"}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_URL: "invalid_url"}


@pytest.mark.usefixtures("news_api", "mock_setup_entry")
async def test_user_flow_already_configured(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry
) -> None:
    mock_config_entry.add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {**USER_INPUT, CONF_URL: "https://Cloud.example.com", CONF_USERNAME: "Alice"},
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


@pytest.mark.usefixtures("news_api", "mock_setup_entry")
async def test_reauth(hass: HomeAssistant, mock_config_entry: MockConfigEntry) -> None:
    mock_config_entry.add_to_hass(hass)
    result = await mock_config_entry.start_reauth_flow(hass)
    assert result["step_id"] == "reauth_confirm"
    assert result["description_placeholders"][CONF_USERNAME] == "alice"
    assert result["description_placeholders"][CONF_URL] == BASE_URL

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_PASSWORD: "new-password"}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    assert mock_config_entry.data[CONF_PASSWORD] == "new-password"


@pytest.mark.usefixtures("mock_setup_entry")
async def test_reauth_refused(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(API, status=401)
    mock_config_entry.add_to_hass(hass)
    result = await mock_config_entry.start_reauth_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_PASSWORD: "still-wrong"}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "invalid_auth"}
    assert mock_config_entry.data[CONF_PASSWORD] == "app-password"


@pytest.mark.usefixtures("mock_setup_entry")
async def test_reconfigure(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry, aioclient_mock: AiohttpClientMocker
) -> None:
    new_api = "https://cloud.example.com/nextcloud/index.php/apps/news/api"
    aioclient_mock.get(new_api, json={"apiLevels": ["v1-3"]})
    aioclient_mock.get(f"{new_api}/v1-3/status", json={"version": "29.0.0", "warnings": {}})
    mock_config_entry.add_to_hass(hass)

    result = await mock_config_entry.start_reconfigure_flow(hass)
    assert result["step_id"] == "reconfigure"

    # Another user is another account.
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {**USER_INPUT, CONF_USERNAME: "bob"}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "wrong_account"

    result = await mock_config_entry.start_reconfigure_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {**USER_INPUT, CONF_URL: "https://cloud.example.com/nextcloud/", CONF_PASSWORD: "pw2"},
    )
    # The URL is part of the unique ID: a new path is a new account too.
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "wrong_account"


@pytest.mark.usefixtures("news_api", "mock_setup_entry")
async def test_reconfigure_password_and_ssl(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry
) -> None:
    mock_config_entry.add_to_hass(hass)
    result = await mock_config_entry.start_reconfigure_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {**USER_INPUT, CONF_PASSWORD: "pw2", CONF_VERIFY_SSL: False}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert mock_config_entry.data == {**ENTRY_DATA, CONF_PASSWORD: "pw2", CONF_VERIFY_SSL: False}


@pytest.mark.usefixtures("mock_setup_entry")
async def test_options(hass: HomeAssistant, mock_config_entry: MockConfigEntry) -> None:
    mock_config_entry.add_to_hass(hass)
    result = await hass.config_entries.options.async_init(mock_config_entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            CONF_SCAN_INTERVAL: 30.0,
            CONF_TOP_FEEDS: 3.0,
            CONF_THRESHOLD: 10.0,
            CONF_FOLDER_SENSORS: True,
            CONF_KEYWORDS: "  linux, Météo \n",
            CONF_KEYWORD_NOTIFY: False,
            CONF_ERROR_THRESHOLD: 5.0,
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert mock_config_entry.options == {
        CONF_SCAN_INTERVAL: 30,
        CONF_TOP_FEEDS: 3,
        CONF_THRESHOLD: 10,
        CONF_ERROR_THRESHOLD: 5,
        CONF_USER_ID: "",
        CONF_FOLDER_SENSORS: True,
        CONF_KEYWORDS: "linux, Météo",
        CONF_KEYWORD_NOTIFY: False,
    }


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://cloud.example.com", "https://cloud.example.com"),
        ("https://cloud.example.com/", "https://cloud.example.com"),
        ("https://cloud.example.com/index.php", "https://cloud.example.com"),
        ("https://cloud.example.com/index.php/apps/news/", "https://cloud.example.com"),
        ("https://example.com/nextcloud/index.php/", "https://example.com/nextcloud"),
        (" http://192.0.2.10:8080/?x=1#y ", "http://192.0.2.10:8080"),
    ],
)
def test_normalize_url(url: str, expected: str) -> None:
    assert normalize_url(url) == expected


async def _user_options(hass: HomeAssistant, schema) -> list[dict]:
    selector = next(v for k, v in schema.schema.items() if k == CONF_USER_ID)
    assert isinstance(selector, SelectSelector)
    return selector.config["options"]


@pytest.mark.usefixtures("news_api")
async def test_user_flow_links_a_person(
    hass: HomeAssistant, mock_setup_entry: AsyncMock, hass_admin_user
) -> None:
    hass.states.async_set(
        "person.alice", "home", {"user_id": hass_admin_user.id, "friendly_name": "Alice"}
    )
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    options = await _user_options(hass, result["data_schema"])
    assert {"value": hass_admin_user.id, "label": "Alice"} in options
    assert options[0]["value"] == ""

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {**USER_INPUT, CONF_USER_ID: hass_admin_user.id}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"] == ENTRY_DATA
    assert result["options"] == {CONF_USER_ID: hass_admin_user.id}

    # The same person cannot be linked to a second account.
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {**USER_INPUT, CONF_USERNAME: "bob", CONF_USER_ID: hass_admin_user.id},
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_USER_ID: "user_already_linked"}


@pytest.mark.usefixtures("mock_setup_entry")
async def test_options_user_already_linked(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry, hass_admin_user
) -> None:
    MockConfigEntry(
        domain=DOMAIN, unique_id="other", options={CONF_USER_ID: hass_admin_user.id}
    ).add_to_hass(hass)
    mock_config_entry.add_to_hass(hass)
    result = await hass.config_entries.options.async_init(mock_config_entry.entry_id)
    user_input = {
        CONF_USER_ID: hass_admin_user.id,
        CONF_SCAN_INTERVAL: 15,
        CONF_TOP_FEEDS: 5,
        CONF_THRESHOLD: 50,
    }
    result = await hass.config_entries.options.async_configure(result["flow_id"], user_input)
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_USER_ID: "user_already_linked"}
