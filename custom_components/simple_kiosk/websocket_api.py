"""WebSocket API for Simple Kiosk."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback

from .const import (
    DOMAIN,
    OPT_BROWSER_FULLSCREEN,
    OPT_ENABLED,
    OPT_EXCLUDE_ADMINS,
    OPT_HIDE_HEADER,
    OPT_HIDE_NOTIFICATIONS,
    OPT_HIDE_SIDEBAR,
    OPT_REMOVE_PADDING,
    OPT_WAKE_LOCK,
    VERSION,
)


def build_dashboards_payload(
    dashboards: Mapping[str, Mapping[str, Any]],
) -> dict[str, dict[str, Any]]:
    """Build serializable per-dashboard configuration map for frontend clients."""
    payload: dict[str, dict[str, Any]] = {}
    for url_path, state in dashboards.items():
        key = str(url_path).lower()
        payload[key] = {
            "dashboard": str(url_path),
            "title": str(state.get("title", url_path)),
            "entity_ids": dict(state.get("entity_ids", {})),
            OPT_ENABLED: bool(state.get(OPT_ENABLED, False)),
            OPT_EXCLUDE_ADMINS: bool(state.get(OPT_EXCLUDE_ADMINS, True)),
            OPT_HIDE_HEADER: bool(state.get(OPT_HIDE_HEADER, True)),
            OPT_HIDE_SIDEBAR: bool(state.get(OPT_HIDE_SIDEBAR, True)),
            OPT_REMOVE_PADDING: bool(state.get(OPT_REMOVE_PADDING, True)),
            OPT_HIDE_NOTIFICATIONS: bool(state.get(OPT_HIDE_NOTIFICATIONS, False)),
            OPT_BROWSER_FULLSCREEN: bool(state.get(OPT_BROWSER_FULLSCREEN, False)),
            OPT_WAKE_LOCK: bool(state.get(OPT_WAKE_LOCK, False)),
        }
    return payload


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/get_config",
    }
)
@callback
def ws_get_config(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return per-dashboard Simple Kiosk config to authenticated frontend clients."""
    domain_data = hass.data.get(DOMAIN, {})
    dashboards = domain_data.get("dashboards", {})
    connection.send_result(
        msg["id"],
        {
            "version": VERSION,
            "dashboards": build_dashboards_payload(dashboards),
        },
    )


@callback
def async_register_websocket_api(hass: HomeAssistant) -> None:
    """Register Simple Kiosk WebSocket commands once."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    if domain_data.get("registered_ws"):
        return

    websocket_api.async_register_command(hass, ws_get_config)
    domain_data["registered_ws"] = True
