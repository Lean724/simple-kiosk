"""Simple Kiosk integration for Home Assistant."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from homeassistant.components import frontend, panel_custom
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import (
    DOMAIN,
    EVENT_UPDATED,
    FRONTEND_SCRIPT_NAME,
    PANEL_SCRIPT_NAME,
    PANEL_SIDEBAR_ICON,
    PANEL_SIDEBAR_TITLE,
    PANEL_URL_PATH,
    PANEL_WEBCOMPONENT_NAME,
    PLATFORMS,
    STATIC_URL_PATH,
    VERSION,
    default_dashboard_state,
    resolve_create_panel,
)
from .websocket_api import async_register_websocket_api

_LOGGER = logging.getLogger(__name__)

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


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


async def _async_sync_quick_panel(hass: HomeAssistant, enabled: bool) -> None:
    """Register or remove the optional Simple Kiosk quick-config sidebar panel."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    currently_registered = bool(domain_data.get("panel_registered", False))

    if enabled and not currently_registered:
        await panel_custom.async_register_panel(
            hass=hass,
            webcomponent_name=PANEL_WEBCOMPONENT_NAME,
            frontend_url_path=PANEL_URL_PATH,
            module_url=f"{STATIC_URL_PATH}/{PANEL_SCRIPT_NAME}?v={VERSION}",
            sidebar_title=PANEL_SIDEBAR_TITLE,
            sidebar_icon=PANEL_SIDEBAR_ICON,
            require_admin=True,
            embed_iframe=False,
        )
        domain_data["panel_registered"] = True
        _LOGGER.debug("Simple Kiosk quick-config panel registered at /%s", PANEL_URL_PATH)
    elif not enabled and currently_registered:
        frontend.async_remove_panel(hass, PANEL_URL_PATH)
        domain_data["panel_registered"] = False
        _LOGGER.debug("Simple Kiosk quick-config panel removed")


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the Simple Kiosk component."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    domain_data.setdefault("dashboards", {})
    await _async_register_frontend(hass)
    async_register_websocket_api(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Simple Kiosk, per-dashboard entities, and optional quick-config panel."""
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

    create_panel = resolve_create_panel(entry.data, entry.options)
    await _async_sync_quick_panel(hass, create_panel)

    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    hass.bus.async_fire(EVENT_UPDATED, {"entry_id": entry.entry_id})
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Apply updated options (such as toggling the quick-config sidebar panel)."""
    create_panel = resolve_create_panel(entry.data, entry.options)
    await _async_sync_quick_panel(hass, create_panel)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload Simple Kiosk, remove custom panel, and restore UI on connected browsers."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        await _async_sync_quick_panel(hass, False)
        domain_data = hass.data.get(DOMAIN, {})
        domain_data["dashboards"] = {}
        domain_data["discovered_dashboards"] = []
        hass.bus.async_fire(EVENT_UPDATED, {"entry_id": entry.entry_id})
    return unload_ok
