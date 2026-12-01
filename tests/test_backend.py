"""Unit tests for Simple Kiosk v2.0 per-dashboard backend logic."""

from __future__ import annotations

import asyncio
from pathlib import Path
import py_compile
import types
from unittest.mock import MagicMock

ROOT = Path(__file__).resolve().parent.parent
COMPONENT_DIR = ROOT / "custom_components" / "simple_kiosk"


def test_all_python_files_compile() -> None:
    """Ensure every Python module in the component compiles cleanly."""
    for py_file in COMPONENT_DIR.glob("*.py"):
        py_compile.compile(str(py_file), doraise=True)


def test_discover_dashboards_lists_lovelace_panels_only() -> None:
    """Only Lovelace dashboards (plus default lovelace) should be discovered."""
    from custom_components.simple_kiosk import discover_dashboards

    fake_hass = types.SimpleNamespace(
        data={
            "frontend_panels": {
                "dashboard-eink": types.SimpleNamespace(
                    component_name="lovelace", sidebar_title="Eink"
                ),
                "tablet": types.SimpleNamespace(
                    component_name="lovelace", sidebar_title="Tablet"
                ),
                "config": types.SimpleNamespace(
                    component_name="config", sidebar_title="Settings"
                ),
            }
        }
    )

    discovered = discover_dashboards(fake_hass)
    paths = [path for path, _ in discovered]
    assert "dashboard-eink" in paths
    assert "tablet" in paths
    assert "lovelace" in paths
    assert "config" not in paths


def test_websocket_payload_serialization() -> None:
    """Verify build_dashboards_payload maps each dashboard cleanly."""
    from custom_components.simple_kiosk.const import default_dashboard_state
    from custom_components.simple_kiosk.websocket_api import build_dashboards_payload

    eink = default_dashboard_state("dashboard-eink", "Eink")
    eink["enabled"] = True
    eink["exclude_admins"] = False

    payload = build_dashboards_payload({"dashboard-eink": eink})

    assert "dashboard-eink" in payload
    assert payload["dashboard-eink"]["enabled"] is True
    assert payload["dashboard-eink"]["exclude_admins"] is False
    assert payload["dashboard-eink"]["hide_header"] is True
    assert payload["dashboard-eink"]["hide_sidebar"] is True
    assert isinstance(payload["dashboard-eink"]["entity_ids"], dict)


def test_resolve_create_panel_option() -> None:
    """OptionsFlow create_panel toggle overrides initial ConfigEntry data cleanly."""
    from custom_components.simple_kiosk.const import (
        CONF_CREATE_PANEL,
        resolve_create_panel,
    )

    assert resolve_create_panel({}, {}) is True
    assert resolve_create_panel({CONF_CREATE_PANEL: False}, {}) is False
    assert (
        resolve_create_panel({CONF_CREATE_PANEL: True}, {CONF_CREATE_PANEL: False})
        is False
    )
    assert (
        resolve_create_panel({CONF_CREATE_PANEL: False}, {CONF_CREATE_PANEL: True})
        is True
    )


def test_per_dashboard_switches_update_independent_state_and_fire_event() -> None:
    """Toggling switches on one dashboard must not affect other dashboards."""
    from custom_components.simple_kiosk.const import (
        DASHBOARD_SWITCH_SPECS,
        DOMAIN,
        EVENT_UPDATED,
    )
    from custom_components.simple_kiosk.switch import SimpleKioskDashboardSwitch

    fire_mock = MagicMock()
    fake_hass = types.SimpleNamespace(
        data={DOMAIN: {"dashboards": {}}},
        bus=types.SimpleNamespace(async_fire=fire_mock),
    )
    fake_entry = types.SimpleNamespace(entry_id="hub-entry", title="Simple Kiosk")

    spec_by_key = {spec.key: spec for spec in DASHBOARD_SWITCH_SPECS}
    eink_kiosk = SimpleKioskDashboardSwitch(
        fake_hass, fake_entry, "dashboard-eink", "Eink", spec_by_key["enabled"]
    )
    eink_admin = SimpleKioskDashboardSwitch(
        fake_hass, fake_entry, "dashboard-eink", "Eink", spec_by_key["exclude_admins"]
    )
    tablet_kiosk = SimpleKioskDashboardSwitch(
        fake_hass, fake_entry, "tablet", "Tablet", spec_by_key["enabled"]
    )

    assert eink_kiosk.is_on is False
    assert eink_admin.is_on is True
    assert tablet_kiosk.is_on is False

    asyncio.run(eink_kiosk.async_turn_on())
    asyncio.run(eink_admin.async_turn_off())

    dashboards = fake_hass.data[DOMAIN]["dashboards"]
    assert dashboards["dashboard-eink"]["enabled"] is True
    assert dashboards["dashboard-eink"]["exclude_admins"] is False
    assert "tablet" not in dashboards

    fire_mock.assert_called_with(
        EVENT_UPDATED,
        {"dashboard": "dashboard-eink", "option": "exclude_admins", "value": False},
    )
