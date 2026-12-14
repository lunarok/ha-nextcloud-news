"""Link a Nextcloud News account to a Home Assistant user (and its person)."""

from __future__ import annotations

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import CONF_USER_ID, DOMAIN, NO_USER


@callback
def person_names(hass: HomeAssistant) -> dict[str, str]:
    """Return the person name of each user that has a person."""
    names: dict[str, str] = {}
    for state in hass.states.async_all("person"):
        if user_id := state.attributes.get("user_id"):
            names[user_id] = state.attributes.get("friendly_name") or state.name
    return names


async def async_user_selector(hass: HomeAssistant) -> SelectSelector:
    """Return a selector of the Home Assistant users, named after their person."""
    persons = person_names(hass)
    options = [SelectOptionDict(value=NO_USER, label="—")]
    users = [
        user
        for user in await hass.auth.async_get_users()
        if not user.system_generated and user.is_active
    ]
    options.extend(
        SelectOptionDict(value=user.id, label=persons.get(user.id) or user.name or user.id)
        for user in sorted(users, key=lambda u: (persons.get(u.id) or u.name or "").casefold())
    )
    return SelectSelector(SelectSelectorConfig(options=options, mode=SelectSelectorMode.DROPDOWN))


@callback
def user_linked_elsewhere(hass: HomeAssistant, user_id: str, entry_id: str | None) -> bool:
    """Tell whether another account is already linked to this user."""
    if not user_id:
        return False
    return any(
        entry.options.get(CONF_USER_ID) == user_id
        for entry in hass.config_entries.async_entries(DOMAIN)
        if entry.entry_id != entry_id
    )


@callback
def entry_id_for_user(hass: HomeAssistant, user_id: str | None) -> str | None:
    """Return the loaded account linked to a user, if any."""
    if not user_id:
        return None
    for entry in hass.config_entries.async_loaded_entries(DOMAIN):
        if entry.options.get(CONF_USER_ID) == user_id:
            return entry.entry_id
    return None
