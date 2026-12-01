"""Constants and dashboard configuration definitions for Simple Kiosk."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

DOMAIN = "simple_kiosk"
VERSION = "2.2.0"
PLATFORMS: list[str] = ["switch"]

EVENT_UPDATED = f"{DOMAIN}_updated"
EVENT_PANELS_UPDATED = "panels_updated"
STATIC_URL_PATH = f"/{DOMAIN}_static"
FRONTEND_SCRIPT_NAME = "simple-kiosk.js"

PANEL_URL_PATH = "simple-kiosk"
PANEL_WEBCOMPONENT_NAME = "simple-kiosk-panel"
PANEL_SCRIPT_NAME = "simple-kiosk-panel.js"
PANEL_SIDEBAR_TITLE = "Simple Kiosk"
PANEL_SIDEBAR_ICON = "mdi:fullscreen"

CONF_CREATE_PANEL = "create_panel"
DEFAULT_CREATE_PANEL = True

OPT_ENABLED = "enabled"
OPT_EXCLUDE_ADMINS = "exclude_admins"
OPT_HIDE_HEADER = "hide_header"
OPT_HIDE_SIDEBAR = "hide_sidebar"
OPT_REMOVE_PADDING = "remove_padding"
OPT_HIDE_NOTIFICATIONS = "hide_notifications"
OPT_BROWSER_FULLSCREEN = "browser_fullscreen"
OPT_WAKE_LOCK = "wake_lock"


@dataclass(frozen=True, slots=True)
class DashboardSwitchSpec:
    """Definition of a per-dashboard switch entity."""

    key: str
    translation_key: str
    icon_on: str
    icon_off: str
    default: bool
    is_config: bool = True


DASHBOARD_SWITCH_SPECS: tuple[DashboardSwitchSpec, ...] = (
    DashboardSwitchSpec(
        key=OPT_ENABLED,
        translation_key="kiosk_mode",
        icon_on="mdi:fullscreen",
        icon_off="mdi:fullscreen-exit",
        default=False,
        is_config=False,
    ),
    DashboardSwitchSpec(
        key=OPT_EXCLUDE_ADMINS,
        translation_key="exclude_admins",
        icon_on="mdi:shield-account",
        icon_off="mdi:shield-account-outline",
        default=True,
        is_config=True,
    ),
    DashboardSwitchSpec(
        key=OPT_HIDE_HEADER,
        translation_key="hide_header",
        icon_on="mdi:page-layout-header",
        icon_off="mdi:page-layout-header",
        default=True,
        is_config=True,
    ),
    DashboardSwitchSpec(
        key=OPT_HIDE_SIDEBAR,
        translation_key="hide_sidebar",
        icon_on="mdi:page-layout-sidebar-left",
        icon_off="mdi:page-layout-sidebar-left",
        default=True,
        is_config=True,
    ),
    DashboardSwitchSpec(
        key=OPT_REMOVE_PADDING,
        translation_key="remove_padding",
        icon_on="mdi:arrow-expand-all",
        icon_off="mdi:arrow-collapse-all",
        default=True,
        is_config=True,
    ),
    DashboardSwitchSpec(
        key=OPT_HIDE_NOTIFICATIONS,
        translation_key="hide_notifications",
        icon_on="mdi:bell-off",
        icon_off="mdi:bell-outline",
        default=False,
        is_config=True,
    ),
    DashboardSwitchSpec(
        key=OPT_BROWSER_FULLSCREEN,
        translation_key="browser_fullscreen",
        icon_on="mdi:monitor-screenshot",
        icon_off="mdi:monitor",
        default=False,
        is_config=True,
    ),
    DashboardSwitchSpec(
        key=OPT_WAKE_LOCK,
        translation_key="wake_lock",
        icon_on="mdi:eye-lock",
        icon_off="mdi:eye-off-outline",
        default=False,
        is_config=True,
    ),
)


def default_dashboard_state(url_path: str, title: str) -> dict[str, Any]:
    """Create the initial runtime state dict for a discovered dashboard."""
    state: dict[str, Any] = {
        "dashboard": url_path,
        "title": title,
        "entity_ids": {},
    }
    for spec in DASHBOARD_SWITCH_SPECS:
        state[spec.key] = spec.default
    return state


def resolve_create_panel(
    data: Mapping[str, Any],
    options: Mapping[str, Any] | None = None,
) -> bool:
    """Resolve whether the quick-config sidebar panel should be registered."""
    opts = options or {}
    if CONF_CREATE_PANEL in opts:
        return bool(opts[CONF_CREATE_PANEL])
    if CONF_CREATE_PANEL in data:
        return bool(data[CONF_CREATE_PANEL])
    return DEFAULT_CREATE_PANEL
