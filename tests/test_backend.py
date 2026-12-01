"""Unit tests for Simple Kiosk backend logic (no live HA instance required)."""

from __future__ import annotations

import asyncio
from pathlib import Path
import py_compile
import types
from unittest.mock import AsyncMock, MagicMock

ROOT = Path(__file__).resolve().parent.parent
COMPONENT_DIR = ROOT / "custom_components" / "simple_kiosk"


def test_all_python_files_compile() -> None:
    """Ensure every Python module in the component compiles cleanly."""
    for py_file in COMPONENT_DIR.glob("*.py"):
        py_compile.compile(str(py_file), doraise=True)


def test_resolve_profile_config_preserves_falsy_and_empty_overrides() -> None:
    """Options explicitly set to False or [] must override truthy initial data."""
    from custom_components.simple_kiosk.const import (
        CONF_APPLY_TO_ALL_DASHBOARDS,
        CONF_DASHBOARDS,
        CONF_EXCLUDE_ADMINS,
        CONF_HIDE_HEADER,
        CONF_NAME,
        CONF_TARGET_USERS,
        resolve_profile_config,
    )

    initial_data = {
        CONF_NAME: "Eink",
        CONF_APPLY_TO_ALL_DASHBOARDS: True,
        CONF_DASHBOARDS: ["dashboard-eink"],
        CONF_EXCLUDE_ADMINS: True,
        CONF_TARGET_USERS: ["user-1"],
        CONF_HIDE_HEADER: True,
    }
    updated_options = {
        CONF_APPLY_TO_ALL_DASHBOARDS: False,
        CONF_EXCLUDE_ADMINS: False,
        CONF_TARGET_USERS: [],
        CONF_HIDE_HEADER: False,
    }

    resolved = resolve_profile_config(initial_data, updated_options)

    assert resolved[CONF_NAME] == "Eink"
    assert resolved[CONF_APPLY_TO_ALL_DASHBOARDS] is False
    assert resolved[CONF_DASHBOARDS] == ["dashboard-eink"]
    assert resolved[CONF_EXCLUDE_ADMINS] is False
    assert resolved[CONF_TARGET_USERS] == []
    assert resolved[CONF_HIDE_HEADER] is False


def test_websocket_payload_serialization() -> None:
    """Verify build_profiles_payload includes all expected profile fields."""
    from custom_components.simple_kiosk.websocket_api import build_profiles_payload

    payload = build_profiles_payload(
        {
            "entry-1": {
                "enabled": True,
                "config": {
                    "name": "Eink",
                    "apply_to_all_dashboards": False,
                    "dashboards": ["dashboard-eink"],
                    "exclude_admins": True,
                    "target_users": [],
                    "hide_header": True,
                    "hide_sidebar": True,
                    "remove_padding": True,
                    "hide_notifications": True,
                    "browser_fullscreen": False,
                    "wake_lock": True,
                },
            }
        }
    )

    assert len(payload) == 1
    assert payload[0]["entry_id"] == "entry-1"
    assert payload[0]["enabled"] is True
    assert payload[0]["dashboards"] == ["dashboard-eink"]
    assert payload[0]["hide_notifications"] is True
    assert payload[0]["wake_lock"] is True


def test_config_flow_validation_and_dynamic_options() -> None:
    """Verify dashboard/user option builders and form validation rules."""
    from custom_components.simple_kiosk.config_flow import (
        _normalize_submitted_options,
        async_get_user_options,
        get_dashboard_options,
        validate_profile_input,
    )

    assert validate_profile_input({"apply_to_all_dashboards": False, "dashboards": []}) == {
        "dashboards": "no_dashboards_selected"
    }
    assert validate_profile_input({"apply_to_all_dashboards": True, "dashboards": []}) == {}
    assert (
        validate_profile_input(
            {"apply_to_all_dashboards": False, "dashboards": ["dashboard-eink"]}
        )
        == {}
    )

    normalized = _normalize_submitted_options({"apply_to_all_dashboards": True})
    assert normalized["dashboards"] == []
    assert normalized["target_users"] == []

    fake_hass = types.SimpleNamespace(
        data={
            "frontend_panels": {
                "dashboard-eink": types.SimpleNamespace(
                    component_name="lovelace", sidebar_title="Eink"
                ),
                "config": types.SimpleNamespace(
                    component_name="config", sidebar_title="Settings"
                ),
            }
        },
        auth=types.SimpleNamespace(
            async_get_users=AsyncMock(
                return_value=[
                    types.SimpleNamespace(
                        id="u1", name="Admin", is_admin=True, system_generated=False, is_active=True
                    ),
                    types.SimpleNamespace(
                        id="u2", name="Wallpanel", is_admin=False, system_generated=False, is_active=True
                    ),
                    types.SimpleNamespace(
                        id="sys", name="Supervisor", is_admin=True, system_generated=True, is_active=True
                    ),
                ]
            )
        ),
    )

    dashboards = get_dashboard_options(fake_hass)
    dashboard_values = [item["value"] for item in dashboards]
    assert "dashboard-eink" in dashboard_values
    assert "lovelace" in dashboard_values
    assert "config" not in dashboard_values

    users = asyncio.run(async_get_user_options(fake_hass))
    assert [u["value"] for u in users] == ["u1", "u2"]


def test_switch_toggles_runtime_state_and_fires_event() -> None:
    """Turning the profile switch off/on updates runtime state and notifies frontends."""
    from custom_components.simple_kiosk.const import DOMAIN, EVENT_UPDATED
    from custom_components.simple_kiosk.switch import SimpleKioskSwitch

    fire_mock = MagicMock()
    fake_hass = types.SimpleNamespace(
        data={DOMAIN: {"entries": {"entry-eink": {"enabled": True, "config": {}}}}},
        bus=types.SimpleNamespace(async_fire=fire_mock),
    )
    fake_entry = types.SimpleNamespace(
        entry_id="entry-eink",
        title="Eink",
        data={"name": "Eink"},
        options={},
    )

    sw = SimpleKioskSwitch(fake_hass, fake_entry)
    assert sw.icon == "mdi:fullscreen"

    asyncio.run(sw.async_turn_off())
    assert fake_hass.data[DOMAIN]["entries"]["entry-eink"]["enabled"] is False
    assert sw.icon == "mdi:fullscreen-exit"
    fire_mock.assert_called_with(
        EVENT_UPDATED, {"entry_id": "entry-eink", "enabled": False}
    )

    asyncio.run(sw.async_turn_on())
    assert fake_hass.data[DOMAIN]["entries"]["entry-eink"]["enabled"] is True
    assert sw.icon == "mdi:fullscreen"
    fire_mock.assert_called_with(
        EVENT_UPDATED, {"entry_id": "entry-eink", "enabled": True}
    )
