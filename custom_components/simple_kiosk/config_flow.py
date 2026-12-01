"""Config flow for Simple Kiosk (single hub discovering all dashboards)."""

from __future__ import annotations

from typing import Any

from homeassistant import config_entries

from .const import DOMAIN


class SimpleKioskConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a single-instance config flow for Simple Kiosk."""

    VERSION = 2

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Confirm setup of Simple Kiosk."""
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()

        if user_input is not None:
            return self.async_create_entry(title="Simple Kiosk", data={})

        return self.async_show_form(step_id="user")
