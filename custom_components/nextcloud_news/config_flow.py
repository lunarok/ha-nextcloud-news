"""Config flow for the Nextcloud News integration."""

from __future__ import annotations

from collections.abc import Mapping
import logging
from typing import Any

from awesomeversion import AwesomeVersion, AwesomeVersionException
from homeassistant.config_entries import (
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.const import CONF_PASSWORD, CONF_URL, CONF_USERNAME, CONF_VERIFY_SSL
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    BooleanSelector,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)
import voluptuous as vol
from yarl import URL

from .api import (
    CannotConnect,
    InvalidAuth,
    NewsNotFound,
    NewsStatus,
    NextcloudNewsClient,
    UnsupportedVersion,
)
from .const import (
    CONF_ERROR_THRESHOLD,
    CONF_FOLDER_SENSORS,
    CONF_KEYWORD_NOTIFY,
    CONF_KEYWORDS,
    CONF_SCAN_INTERVAL,
    CONF_THRESHOLD,
    CONF_TOP_FEEDS,
    CONF_USER_ID,
    DEFAULT_ERROR_THRESHOLD,
    DEFAULT_FOLDER_SENSORS,
    DEFAULT_KEYWORD_NOTIFY,
    DEFAULT_KEYWORDS,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_THRESHOLD,
    DEFAULT_TOP_FEEDS,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_NEWS_VERSION,
    MIN_SCAN_INTERVAL,
    NO_USER,
)
from .coordinator import NextcloudNewsConfigEntry
from .users import async_user_selector, user_linked_elsewhere

_LOGGER = logging.getLogger(__name__)

PLACEHOLDERS = {
    "example_url": "https://cloud.example.com",
    "min_version": MIN_NEWS_VERSION,
}

URL_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.URL))
PASSWORD_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_URL): URL_SELECTOR,
        vol.Required(CONF_USERNAME): str,
        vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR,
        vol.Required(CONF_VERIFY_SSL, default=True): bool,
    }
)
STEP_REAUTH_DATA_SCHEMA = vol.Schema({vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR})


def normalize_url(url: str) -> str:
    """Return the Nextcloud base URL without trailing slash or index.php."""
    parsed = URL(url.strip())
    path = parsed.path.rstrip("/")
    for suffix in ("/apps/news", "/index.php"):
        path = path.removesuffix(suffix)
    return str(parsed.with_path(path or "/").with_query(None).with_fragment(None)).rstrip("/")


def make_unique_id(url: str, username: str) -> str:
    """Return the unique ID of an account."""
    return f"{normalize_url(url)}|{username.strip()}".lower()


async def validate_input(hass: HomeAssistant, data: Mapping[str, Any]) -> NewsStatus:
    """Check the connection. Raise an API error or return the News status."""
    client = NextcloudNewsClient(
        async_get_clientsession(hass, verify_ssl=data.get(CONF_VERIFY_SSL, True)),
        data[CONF_URL],
        data[CONF_USERNAME],
        data[CONF_PASSWORD],
    )
    await client.async_detect_api_level()
    status = await client.async_get_status()
    try:
        too_old = AwesomeVersion(status.version) < AwesomeVersion(MIN_NEWS_VERSION)
    except AwesomeVersionException:
        too_old = False
    if too_old:
        raise UnsupportedVersion(status.version)
    return status


async def async_check(hass: HomeAssistant, data: Mapping[str, Any]) -> dict[str, str]:
    """Return the form errors of a connection check (empty when it works)."""
    try:
        await validate_input(hass, data)
    except InvalidAuth:
        return {"base": "invalid_auth"}
    except NewsNotFound:
        return {"base": "news_not_found"}
    except UnsupportedVersion:
        return {"base": "unsupported_version"}
    except CannotConnect:
        return {"base": "cannot_connect"}
    except Exception:
        _LOGGER.exception("Unexpected error while checking the Nextcloud News account")
        return {"base": "unknown"}
    return {}


def clean_input(user_input: dict[str, Any]) -> dict[str, Any] | None:
    """Normalize the URL and username, or return None if the URL is invalid."""
    url = URL(user_input[CONF_URL].strip())
    if url.scheme not in ("http", "https") or not url.host:
        return None
    return {
        **user_input,
        CONF_URL: normalize_url(user_input[CONF_URL]),
        CONF_USERNAME: user_input[CONF_USERNAME].strip(),
    }


def entry_title(data: Mapping[str, Any]) -> str:
    """Return the title of an entry."""
    return f"{data[CONF_USERNAME]} ({URL(data[CONF_URL]).host})"


class NextcloudNewsConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Nextcloud News."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: NextcloudNewsConfigEntry) -> OptionsFlowHandler:
        """Return the options flow."""
        return OptionsFlowHandler()

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Add an account."""
        errors: dict[str, str] = {}
        if user_input is not None:
            user_input = dict(user_input)
            user_id = user_input.pop(CONF_USER_ID, NO_USER)
            data = clean_input(user_input)
            if data is None:
                errors[CONF_URL] = "invalid_url"
            elif user_linked_elsewhere(self.hass, user_id, None):
                errors[CONF_USER_ID] = "user_already_linked"
            else:
                await self.async_set_unique_id(make_unique_id(data[CONF_URL], data[CONF_USERNAME]))
                self._abort_if_unique_id_configured()
                errors = await async_check(self.hass, data)
                if not errors:
                    return self.async_create_entry(
                        title=entry_title(data), data=data, options={CONF_USER_ID: user_id}
                    )

        schema = STEP_USER_DATA_SCHEMA.extend(
            {vol.Optional(CONF_USER_ID, default=NO_USER): await async_user_selector(self.hass)}
        )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                schema,
                {k: v for k, v in (user_input or {}).items() if k != CONF_PASSWORD},
            ),
            errors=errors,
            description_placeholders=PLACEHOLDERS,
        )

    async def async_step_reauth(self, entry_data: Mapping[str, Any]) -> ConfigFlowResult:
        """Start a reauthentication when the password is refused."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for a new app password."""
        entry = self._get_reauth_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            data = {**entry.data, CONF_PASSWORD: user_input[CONF_PASSWORD]}
            errors = await async_check(self.hass, data)
            if not errors:
                return self.async_update_reload_and_abort(entry, data=data)

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=STEP_REAUTH_DATA_SCHEMA,
            errors=errors,
            description_placeholders={
                CONF_USERNAME: entry.data[CONF_USERNAME],
                CONF_URL: entry.data[CONF_URL],
            },
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Change the URL, password or certificate check of an account."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            data = clean_input(user_input)
            if data is None:
                errors[CONF_URL] = "invalid_url"
            else:
                await self.async_set_unique_id(make_unique_id(data[CONF_URL], data[CONF_USERNAME]))
                self._abort_if_unique_id_mismatch(reason="wrong_account")
                errors = await async_check(self.hass, data)
                if not errors:
                    return self.async_update_reload_and_abort(
                        entry, data=data, title=entry_title(data)
                    )

        suggested = {k: v for k, v in (user_input or entry.data).items() if k != CONF_PASSWORD}
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(STEP_USER_DATA_SCHEMA, suggested),
            errors=errors,
            description_placeholders=PLACEHOLDERS,
        )


INT_OPTIONS = {CONF_SCAN_INTERVAL, CONF_TOP_FEEDS, CONF_THRESHOLD, CONF_ERROR_THRESHOLD}


class OptionsFlowHandler(OptionsFlowWithReload):
    """Options of a Nextcloud News account."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Manage the options."""
        errors: dict[str, str] = {}
        if user_input is not None:
            user_id = user_input.get(CONF_USER_ID, NO_USER)
            if user_linked_elsewhere(self.hass, user_id, self.config_entry.entry_id):
                errors[CONF_USER_ID] = "user_already_linked"
            else:
                options = {
                    **{k: int(v) for k, v in user_input.items() if k in INT_OPTIONS},
                    CONF_USER_ID: user_id,
                    CONF_FOLDER_SENSORS: bool(user_input.get(CONF_FOLDER_SENSORS, False)),
                    CONF_KEYWORDS: user_input.get(CONF_KEYWORDS, "").strip(),
                    CONF_KEYWORD_NOTIFY: bool(user_input.get(CONF_KEYWORD_NOTIFY, True)),
                }
                return self.async_create_entry(data=options)

        schema = vol.Schema(
            {
                vol.Optional(CONF_USER_ID, default=NO_USER): await async_user_selector(self.hass),
                vol.Required(CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL): NumberSelector(
                    NumberSelectorConfig(
                        min=MIN_SCAN_INTERVAL,
                        max=MAX_SCAN_INTERVAL,
                        step=1,
                        mode=NumberSelectorMode.BOX,
                        unit_of_measurement="min",
                    )
                ),
                vol.Required(CONF_TOP_FEEDS, default=DEFAULT_TOP_FEEDS): NumberSelector(
                    NumberSelectorConfig(min=1, max=50, step=1, mode=NumberSelectorMode.BOX)
                ),
                vol.Required(CONF_THRESHOLD, default=DEFAULT_THRESHOLD): NumberSelector(
                    NumberSelectorConfig(min=0, max=100000, step=1, mode=NumberSelectorMode.BOX)
                ),
                vol.Required(
                    CONF_FOLDER_SENSORS, default=DEFAULT_FOLDER_SENSORS
                ): BooleanSelector(),
                vol.Optional(CONF_KEYWORDS, default=DEFAULT_KEYWORDS): TextSelector(
                    TextSelectorConfig(multiline=True)
                ),
                vol.Required(
                    CONF_KEYWORD_NOTIFY, default=DEFAULT_KEYWORD_NOTIFY
                ): BooleanSelector(),
                vol.Required(CONF_ERROR_THRESHOLD, default=DEFAULT_ERROR_THRESHOLD): NumberSelector(
                    NumberSelectorConfig(min=1, max=1000, step=1, mode=NumberSelectorMode.BOX)
                ),
            }
        )
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                schema, user_input or self.config_entry.options
            ),
            errors=errors,
        )
