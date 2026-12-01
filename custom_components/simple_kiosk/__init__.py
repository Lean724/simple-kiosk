"""Simple Kiosk integration for Home Assistant."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.typing import ConfigType

from .const import (
    DOMAIN,
    EVENT_UPDATED,
    FRONTEND_SCRIPT_NAME,
    PLATFORMS,
    STATIC_URL_PATH,
    VERSION,
    resolve_profile_config,
)
from .websocket_api import async_register_websocket_api

_LOGGER = logging.getLogger(__name__)


async def _async_register_frontend(hass: HomeAssistant) -> None:
    """Serve and auto-inject the frontend JS module once per Home Assistant instance."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    if domain_data.get("registered_frontend"):
        return

    frontend_dir = Path(__file__).parent / "frontend"
    script_url = f"{STATIC_URL_PATH}/{FRONTEND_SCRIPT_NAME}?v={VERSION}"

    if hasattr(hass.http, "async_register_static_paths"):
        from homeassistant.components.http import StaticPathConfig

        await hass.http.async_register_static_paths(
            [
                StaticPathConfig(
                    url_path=STATIC_URL_PATH,
                    path=str(frontend_dir),
                    cache_headers=False,
                )
            ]
        )
    else:  # Fallback for Home Assistant < 2024.7
        hass.http.register_static_path(
            STATIC_URL_PATH,
            str(frontend_dir),
            cache_headers=False,
        )

    add_extra_js_url(hass, script_url)
    domain_data["registered_frontend"] = True
    _LOGGER.debug("Simple Kiosk frontend registered at %s", script_url)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the Simple Kiosk component."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    domain_data.setdefault("entries", {})
    await _async_register_frontend(hass)
    async_register_websocket_api(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Simple Kiosk profile from a config entry."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    entries: dict[str, dict[str, Any]] = domain_data.setdefault("entries", {})

    await _async_register_frontend(hass)
    async_register_websocket_api(hass)

    profile_config = resolve_profile_config(entry.data, entry.options)
    existing = entries.get(entry.entry_id)
    enabled = bool(existing["enabled"]) if existing else True

    entries[entry.entry_id] = {
        "config": profile_config,
        "enabled": enabled,
    }

    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    hass.bus.async_fire(EVENT_UPDATED, {"entry_id": entry.entry_id})
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Handle options update and notify connected frontends immediately."""
    domain_data = hass.data.get(DOMAIN, {})
    entries = domain_data.get("entries", {})
    if entry.entry_id in entries:
        entries[entry.entry_id]["config"] = resolve_profile_config(
            entry.data, entry.options
        )
    hass.bus.async_fire(EVENT_UPDATED, {"entry_id": entry.entry_id})


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a Simple Kiosk config entry and restore UI on connected browsers."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        domain_data = hass.data.get(DOMAIN, {})
        entries = domain_data.get("entries", {})
        entries.pop(entry.entry_id, None)
        hass.bus.async_fire(EVENT_UPDATED, {"entry_id": entry.entry_id})
    return unload_ok
