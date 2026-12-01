"""Constants and configuration helpers for Simple Kiosk."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

DOMAIN = "simple_kiosk"
VERSION = "1.0.0"
PLATFORMS: list[str] = ["switch"]

EVENT_UPDATED = f"{DOMAIN}_updated"
STATIC_URL_PATH = f"/{DOMAIN}_static"
FRONTEND_SCRIPT_NAME = "simple-kiosk.js"

CONF_NAME = "name"
CONF_APPLY_TO_ALL_DASHBOARDS = "apply_to_all_dashboards"
CONF_DASHBOARDS = "dashboards"
CONF_EXCLUDE_ADMINS = "exclude_admins"
CONF_TARGET_USERS = "target_users"
CONF_HIDE_HEADER = "hide_header"
CONF_HIDE_SIDEBAR = "hide_sidebar"
CONF_REMOVE_PADDING = "remove_padding"
CONF_HIDE_NOTIFICATIONS = "hide_notifications"
CONF_BROWSER_FULLSCREEN = "browser_fullscreen"
CONF_WAKE_LOCK = "wake_lock"

DEFAULT_NAME = "Wallpanel"

DEFAULT_OPTIONS: dict[str, Any] = {
    CONF_APPLY_TO_ALL_DASHBOARDS: False,
    CONF_DASHBOARDS: [],
    CONF_EXCLUDE_ADMINS: True,
    CONF_TARGET_USERS: [],
    CONF_HIDE_HEADER: True,
    CONF_HIDE_SIDEBAR: True,
    CONF_REMOVE_PADDING: True,
    CONF_HIDE_NOTIFICATIONS: False,
    CONF_BROWSER_FULLSCREEN: False,
    CONF_WAKE_LOCK: False,
}

OPTION_KEYS: tuple[str, ...] = tuple(DEFAULT_OPTIONS.keys())


def resolve_profile_config(
    data: Mapping[str, Any],
    options: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Merge ConfigEntry data and options without losing explicit falsy/empty overrides."""
    opts = options or {}
    resolved: dict[str, Any] = {
        CONF_NAME: str(
            opts[CONF_NAME]
            if CONF_NAME in opts
            else data.get(CONF_NAME, DEFAULT_NAME)
        ),
    }

    for key in OPTION_KEYS:
        if key in opts:
            value = opts[key]
        elif key in data:
            value = data[key]
        else:
            value = DEFAULT_OPTIONS[key]

        if key in (CONF_DASHBOARDS, CONF_TARGET_USERS):
            resolved[key] = list(value) if value is not None else []
        else:
            resolved[key] = bool(value)

    return resolved
