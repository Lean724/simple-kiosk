"""WebSocket API for Simple Kiosk."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback

from .const import DOMAIN, VERSION


def build_profiles_payload(
    entries: Mapping[str, Mapping[str, Any]],
) -> list[dict[str, Any]]:
    """Build serializable profile list for frontend clients."""
    profiles: list[dict[str, Any]] = []
    for entry_id, runtime in entries.items():
        cfg = runtime.get("config", {})
        profiles.append(
            {
                "entry_id": entry_id,
                "name": cfg.get("name", ""),
                "enabled": bool(runtime.get("enabled", True)),
                "apply_to_all_dashboards": bool(
                    cfg.get("apply_to_all_dashboards", False)
                ),
                "dashboards": list(cfg.get("dashboards", [])),
                "exclude_admins": bool(cfg.get("exclude_admins", True)),
                "target_users": list(cfg.get("target_users", [])),
                "hide_header": bool(cfg.get("hide_header", True)),
                "hide_sidebar": bool(cfg.get("hide_sidebar", True)),
                "remove_padding": bool(cfg.get("remove_padding", True)),
                "hide_notifications": bool(cfg.get("hide_notifications", False)),
                "browser_fullscreen": bool(cfg.get("browser_fullscreen", False)),
                "wake_lock": bool(cfg.get("wake_lock", False)),
            }
        )
    return profiles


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
    """Return active Simple Kiosk profiles to authenticated frontend clients."""
    domain_data = hass.data.get(DOMAIN, {})
    entries = domain_data.get("entries", {})
    connection.send_result(
        msg["id"],
        {
            "version": VERSION,
            "profiles": build_profiles_payload(entries),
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
