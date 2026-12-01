"""Config flow and options flow for Simple Kiosk."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_CREATE_PANEL,
    DEFAULT_CREATE_PANEL,
    DOMAIN,
    resolve_create_panel,
)


def _build_panel_schema(create_panel: bool) -> vol.Schema:
    """Build schema with the optional quick-config sidebar panel toggle."""
    return vol.Schema(
        {
            vol.Required(CONF_CREATE_PANEL, default=create_panel): (
                selector.BooleanSelector()
            ),
        }
    )


class SimpleKioskConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a single-instance config flow for Simple Kiosk."""

    VERSION = 2

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Confirm setup and optional quick-configuration panel."""
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()

        if user_input is not None:
            return self.async_create_entry(
                title="Simple Kiosk",
                data={
                    CONF_CREATE_PANEL: bool(
                        user_input.get(CONF_CREATE_PANEL, DEFAULT_CREATE_PANEL)
                    )
                },
            )

        return self.async_show_form(
            step_id="user",
            data_schema=_build_panel_schema(DEFAULT_CREATE_PANEL),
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
        """Toggle quick-configuration sidebar panel."""
        entry = getattr(self, "config_entry", self._entry)

        if user_input is not None:
            return self.async_create_entry(
                title="",
                data={
                    CONF_CREATE_PANEL: bool(
                        user_input.get(CONF_CREATE_PANEL, DEFAULT_CREATE_PANEL)
                    )
                },
            )

        current = resolve_create_panel(entry.data, entry.options)
        return self.async_show_form(
            step_id="init",
            data_schema=_build_panel_schema(current),
        )
