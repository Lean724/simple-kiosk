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
    default_dashboard_state,
)
from .websocket_api import async_register_websocket_api

_LOGGER = logging.getLogger(__name__)


def discover_dashboards(hass: HomeAssistant) -> list[tuple[str, str]]:
    """Discover all Lovelace dashboards registered in Home Assistant."""
    panels = hass.data.get("frontend_panels", {}) or {}
    found: dict[str, str] = {}

    for url_path, panel in panels.items():
        component_name = getattr(panel, "component_name", None)
        if component_name != "lovelace" and url_path != "lovelace":
            continue
        title = getattr(panel, "sidebar_title", None) or (
            "Overview" if url_path == "lovelace" else str(url_path)
        )
        found[str(url_path)] = str(title)

    if "lovelace" not in found:
        found["lovelace"] = "Overview"

    return sorted(found.items(), key=lambda item: item[1].lower())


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
    domain_data.setdefault("dashboards", {})
    await _async_register_frontend(hass)
    async_register_websocket_api(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Simple Kiosk and create per-dashboard devices and switch entities."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    dashboards: dict[str, dict[str, Any]] = domain_data.setdefault("dashboards", {})

    await _async_register_frontend(hass)
    async_register_websocket_api(hass)

    discovered = discover_dashboards(hass)
    for url_path, title in discovered:
        if url_path not in dashboards:
            dashboards[url_path] = default_dashboard_state(url_path, title)
        else:
            dashboards[url_path]["title"] = title

    domain_data["discovered_dashboards"] = discovered

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    hass.bus.async_fire(EVENT_UPDATED, {"entry_id": entry.entry_id})
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload Simple Kiosk and restore UI on connected browsers."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        domain_data = hass.data.get(DOMAIN, {})
        domain_data["dashboards"] = {}
        domain_data["discovered_dashboards"] = []
        hass.bus.async_fire(EVENT_UPDATED, {"entry_id": entry.entry_id})
    return unload_ok
