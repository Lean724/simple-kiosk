"""Config flow and options flow for Simple Kiosk."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import selector

from .const import (
    CONF_APPLY_TO_ALL_DASHBOARDS,
    CONF_BROWSER_FULLSCREEN,
    CONF_DASHBOARDS,
    CONF_EXCLUDE_ADMINS,
    CONF_HIDE_HEADER,
    CONF_HIDE_NOTIFICATIONS,
    CONF_HIDE_SIDEBAR,
    CONF_NAME,
    CONF_REMOVE_PADDING,
    CONF_TARGET_USERS,
    CONF_WAKE_LOCK,
    DEFAULT_NAME,
    DEFAULT_OPTIONS,
    DOMAIN,
    resolve_profile_config,
)


def get_dashboard_options(hass: HomeAssistant) -> list[selector.SelectOptionDict]:
    """Return selectable Lovelace dashboards registered in Home Assistant."""
    panels = hass.data.get("frontend_panels", {}) or {}
    options_map: dict[str, str] = {}

    for url_path, panel in panels.items():
        component_name = getattr(panel, "component_name", None)
        if component_name != "lovelace" and url_path != "lovelace":
            continue
        title = getattr(panel, "sidebar_title", None) or url_path
        label = f"{title} ({url_path})" if title != url_path else str(url_path)
        options_map[str(url_path)] = label

    if "lovelace" not in options_map:
        options_map["lovelace"] = "Overview (lovelace)"

    return [
        selector.SelectOptionDict(value=path, label=label)
        for path, label in sorted(options_map.items(), key=lambda item: item[1].lower())
    ]


async def async_get_user_options(
    hass: HomeAssistant,
) -> list[selector.SelectOptionDict]:
    """Return selectable non-system Home Assistant users."""
    users = await hass.auth.async_get_users()
    options: list[selector.SelectOptionDict] = []

    for user in users:
        if getattr(user, "system_generated", False):
            continue
        if not getattr(user, "is_active", True):
            continue
        name = getattr(user, "name", None) or user.id
        role = "Admin" if getattr(user, "is_admin", False) else "User"
        options.append(
            selector.SelectOptionDict(value=user.id, label=f"{name} ({role})")
        )

    options.sort(key=lambda item: item["label"].lower())
    return options


def validate_profile_input(user_input: dict[str, Any]) -> dict[str, str]:
    """Validate user input for profile creation or options update."""
    errors: dict[str, str] = {}
    apply_all = bool(user_input.get(CONF_APPLY_TO_ALL_DASHBOARDS, False))
    dashboards = user_input.get(CONF_DASHBOARDS) or []

    if not apply_all and len(dashboards) == 0:
        errors[CONF_DASHBOARDS] = "no_dashboards_selected"

    return errors


def _build_profile_schema(
    defaults: dict[str, Any],
    dashboard_options: list[selector.SelectOptionDict],
    user_options: list[selector.SelectOptionDict],
    include_name: bool,
) -> vol.Schema:
    """Build the Voluptuous schema for ConfigFlow and OptionsFlow."""
    fields: dict[Any, Any] = {}

    if include_name:
        fields[vol.Required(CONF_NAME, default=defaults.get(CONF_NAME, DEFAULT_NAME))] = (
            selector.TextSelector()
        )

    fields[
        vol.Required(
            CONF_APPLY_TO_ALL_DASHBOARDS,
            default=bool(defaults.get(CONF_APPLY_TO_ALL_DASHBOARDS, False)),
        )
    ] = selector.BooleanSelector()

    fields[
        vol.Optional(
            CONF_DASHBOARDS,
            description={"suggested_value": list(defaults.get(CONF_DASHBOARDS, []))},
        )
    ] = selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=dashboard_options,
            multiple=True,
            custom_value=True,
            mode=selector.SelectSelectorMode.DROPDOWN,
        )
    )

    fields[
        vol.Required(
            CONF_EXCLUDE_ADMINS,
            default=bool(defaults.get(CONF_EXCLUDE_ADMINS, True)),
        )
    ] = selector.BooleanSelector()

    fields[
        vol.Optional(
            CONF_TARGET_USERS,
            description={"suggested_value": list(defaults.get(CONF_TARGET_USERS, []))},
        )
    ] = selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=user_options,
            multiple=True,
            mode=selector.SelectSelectorMode.DROPDOWN,
        )
    )

    fields[
        vol.Required(
            CONF_HIDE_HEADER,
            default=bool(defaults.get(CONF_HIDE_HEADER, True)),
        )
    ] = selector.BooleanSelector()

    fields[
        vol.Required(
            CONF_HIDE_SIDEBAR,
            default=bool(defaults.get(CONF_HIDE_SIDEBAR, True)),
        )
    ] = selector.BooleanSelector()

    fields[
        vol.Required(
            CONF_REMOVE_PADDING,
            default=bool(defaults.get(CONF_REMOVE_PADDING, True)),
        )
    ] = selector.BooleanSelector()

    fields[
        vol.Required(
            CONF_HIDE_NOTIFICATIONS,
            default=bool(defaults.get(CONF_HIDE_NOTIFICATIONS, False)),
        )
    ] = selector.BooleanSelector()

    fields[
        vol.Required(
            CONF_BROWSER_FULLSCREEN,
            default=bool(defaults.get(CONF_BROWSER_FULLSCREEN, False)),
        )
    ] = selector.BooleanSelector()

    fields[
        vol.Required(
            CONF_WAKE_LOCK,
            default=bool(defaults.get(CONF_WAKE_LOCK, False)),
        )
    ] = selector.BooleanSelector()

    return vol.Schema(fields)


def _normalize_submitted_options(user_input: dict[str, Any]) -> dict[str, Any]:
    """Ensure cleared optional lists are persisted explicitly as empty lists."""
    normalized = dict(user_input)
    normalized[CONF_DASHBOARDS] = list(user_input.get(CONF_DASHBOARDS) or [])
    normalized[CONF_TARGET_USERS] = list(user_input.get(CONF_TARGET_USERS) or [])
    return normalized


class SimpleKioskConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Simple Kiosk."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}
        dashboard_options = get_dashboard_options(self.hass)
        user_options = await async_get_user_options(self.hass)

        if user_input is not None:
            normalized = _normalize_submitted_options(user_input)
            errors = validate_profile_input(normalized)
            if not errors:
                title = str(normalized.get(CONF_NAME, DEFAULT_NAME)).strip() or DEFAULT_NAME
                normalized[CONF_NAME] = title
                return self.async_create_entry(title=title, data=normalized)
            defaults = normalized
        else:
            defaults = {CONF_NAME: DEFAULT_NAME, **DEFAULT_OPTIONS}

        return self.async_show_form(
            step_id="user",
            data_schema=_build_profile_schema(
                defaults, dashboard_options, user_options, include_name=True
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        """Return the options flow handler."""
        return SimpleKioskOptionsFlowHandler(config_entry)


class SimpleKioskOptionsFlowHandler(config_entries.OptionsFlow):
    """Handle options flow safely across HA 2024.1 - 2026.x+."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Initialize options flow."""
        if not hasattr(config_entries.OptionsFlow, "config_entry"):
            self.config_entry = config_entry
        self._entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Manage the Simple Kiosk profile options."""
        entry = getattr(self, "config_entry", self._entry)
        errors: dict[str, str] = {}
        dashboard_options = get_dashboard_options(self.hass)
        user_options = await async_get_user_options(self.hass)

        if user_input is not None:
            normalized = _normalize_submitted_options(user_input)
            errors = validate_profile_input(normalized)
            if not errors:
                return self.async_create_entry(title="", data=normalized)
            defaults = normalized
        else:
            defaults = resolve_profile_config(entry.data, entry.options)

        return self.async_show_form(
            step_id="init",
            data_schema=_build_profile_schema(
                defaults, dashboard_options, user_options, include_name=False
            ),
            errors=errors,
        )
