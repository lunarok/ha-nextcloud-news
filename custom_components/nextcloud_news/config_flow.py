"""Config flow for the Nextcloud News integration.

Skeleton only: the connection is not checked yet. The API client and the
error handling (cannot connect, invalid auth, News missing, version too old)
come with the first functional release.
"""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_PASSWORD, CONF_URL, CONF_USERNAME
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)
import voluptuous as vol
from yarl import URL

from .const import DOMAIN

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_URL): TextSelector(TextSelectorConfig(type=TextSelectorType.URL)),
        vol.Required(CONF_USERNAME): str,
        vol.Required(CONF_PASSWORD): TextSelector(
            TextSelectorConfig(type=TextSelectorType.PASSWORD)
        ),
    }
)


def normalize_url(url: str) -> str:
    """Return the Nextcloud base URL without trailing slash or index.php."""
    parsed = URL(url.strip())
    path = parsed.path.rstrip("/")
    path = path.removesuffix("/index.php")
    return str(parsed.with_path(path or "/").with_query(None).with_fragment(None)).rstrip("/")


class NextcloudNewsConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Nextcloud News."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}
        if user_input is not None:
            url = URL(user_input[CONF_URL].strip())
            if url.scheme not in ("http", "https") or not url.host:
                errors[CONF_URL] = "invalid_url"
            else:
                base_url = normalize_url(user_input[CONF_URL])
                username = user_input[CONF_USERNAME].strip()
                await self.async_set_unique_id(f"{base_url}|{username}".lower())
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"{username} ({URL(base_url).host})",
                    data={
                        CONF_URL: base_url,
                        CONF_USERNAME: username,
                        CONF_PASSWORD: user_input[CONF_PASSWORD],
                    },
                )

        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                STEP_USER_DATA_SCHEMA,
                {k: v for k, v in (user_input or {}).items() if k != CONF_PASSWORD},
            ),
            errors=errors,
            description_placeholders={"example_url": "https://cloud.example.com"},
        )
