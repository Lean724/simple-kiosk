"""Simple Kiosk integration for Home Assistant."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from homeassistant.components import frontend, panel_custom
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import config_validation as cv, device_registry as dr
from homeassistant.helpers.typing import ConfigType

from .const import (
    DOMAIN,
    EVENT_PANELS_UPDATED,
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
from .switch import create_dashboard_switches
from .websocket_api import async_register_websocket_api

_LOGGER = logging.getLogger(__name__)

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

DEVICE_ID_PREFIX = "dashboard_"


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


def cleanup_stale_dashboard_devices(
    hass: HomeAssistant,
    entry: ConfigEntry,
    valid_paths: set[str],
) -> list[str]:
    """Remove Device Registry entries (and their entities) for deleted dashboards."""
    dev_reg = dr.async_get(hass)
    removed: list[str] = []

    for device in list(dr.async_entries_for_config_entry(dev_reg, entry.entry_id)):
        dashboard_path: str | None = None
        for domain, ident in device.identifiers:
            if domain == DOMAIN and ident.startswith(DEVICE_ID_PREFIX):
                dashboard_path = ident[len(DEVICE_ID_PREFIX) :]
                break
        if dashboard_path is not None and dashboard_path not in valid_paths:
            dev_reg.async_remove_device(device.id)
            removed.append(dashboard_path)
            _LOGGER.debug("Removed stale Simple Kiosk device for deleted dashboard '%s'", dashboard_path)

    return removed


def sync_discovered_dashboards(
    hass: HomeAssistant,
    entry: ConfigEntry,
    *,
    add_entities_dynamically: bool,
) -> bool:
    """Sync runtime dashboards, Device Registry, and switch entities with HA panels.

    Returns True if any dashboard was added, removed, or renamed.
    """
    domain_data = hass.data.setdefault(DOMAIN, {})
    dashboards: dict[str, dict[str, Any]] = domain_data.setdefault("dashboards", {})
    previous_discovered: list[tuple[str, str]] = list(
        domain_data.get("discovered_dashboards", [])
    )

    current_discovered = discover_dashboards(hass)
    current_map = dict(current_discovered)
    valid_paths = set(current_map.keys())

    # Always clean up stale devices (handles dashboards deleted before startup too)
    removed_devices = cleanup_stale_dashboard_devices(hass, entry, valid_paths)

    # Remove deleted dashboards from runtime state
    removed_runtime = [p for p in list(dashboards.keys()) if p not in valid_paths]
    for path in removed_runtime:
        dashboards.pop(path, None)

    # Detect newly created or renamed dashboards
    prev_map = dict(previous_discovered)
    added_paths: list[tuple[str, str]] = []
    renamed_paths: list[tuple[str, str]] = []

    for url_path, title in current_discovered:
        if url_path not in dashboards:
            dashboards[url_path] = default_dashboard_state(url_path, title)
        else:
            dashboards[url_path]["title"] = title

        if url_path not in prev_map:
            added_paths.append((url_path, title))
        elif prev_map[url_path] != title:
            renamed_paths.append((url_path, title))

    # Update Device Registry name if a dashboard was renamed
    if renamed_paths:
        dev_reg = dr.async_get(hass)
        for url_path, new_title in renamed_paths:
            device = dev_reg.async_get_device(
                identifiers={(DOMAIN, f"{DEVICE_ID_PREFIX}{url_path}")}
            )
            if device is not None:
                dev_reg.async_update_device(
                    device.id, name=f"Simple Kiosk - {new_title}"
                )

    domain_data["discovered_dashboards"] = current_discovered

    # Dynamically register switch entities for dashboards created at runtime
    if add_entities_dynamically and added_paths:
        add_entities_cb = domain_data.get("add_switch_entities")
        if callable(add_entities_cb):
            new_entities = []
            for url_path, title in added_paths:
                new_entities.extend(
                    create_dashboard_switches(hass, entry, url_path, title)
                )
            if new_entities:
                add_entities_cb(new_entities)
                _LOGGER.debug(
                    "Added Simple Kiosk switches for new dashboards: %s",
                    [p for p, _ in added_paths],
                )

    changed = bool(removed_devices or removed_runtime or added_paths or renamed_paths)
    if changed:
        hass.bus.async_fire(EVENT_UPDATED, {"entry_id": entry.entry_id})
    return changed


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
        _LOGGER.debug(
            "Simple Kiosk quick-config panel registered at /%s", PANEL_URL_PATH
        )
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
    """Set up Simple Kiosk, per-dashboard entities, live sync, and optional panel."""
    hass.data.setdefault(DOMAIN, {}).setdefault("dashboards", {})

    await _async_register_frontend(hass)
    async_register_websocket_api(hass)

    sync_discovered_dashboards(hass, entry, add_entities_dynamically=False)

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    @callback
    def _on_panels_updated(_event: Event) -> None:
        sync_discovered_dashboards(hass, entry, add_entities_dynamically=True)

    entry.async_on_unload(
        hass.bus.async_listen(EVENT_PANELS_UPDATED, _on_panels_updated)
    )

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
        domain_data.pop("add_switch_entities", None)
        hass.bus.async_fire(EVENT_UPDATED, {"entry_id": entry.entry_id})
    return unload_ok
