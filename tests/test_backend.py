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


def test_sync_discovered_dashboards_adds_renames_and_cleans_up_deleted() -> None:
    """Creating, renaming, and deleting dashboards syncs switches and Device Registry live."""
    from custom_components.simple_kiosk import sync_discovered_dashboards
    from custom_components.simple_kiosk.const import DOMAIN, EVENT_UPDATED

    class _FakeDeviceRegistry:
        def __init__(self) -> None:
            self.entries: dict[str, types.SimpleNamespace] = {
                "dev-old": types.SimpleNamespace(
                    id="dev-old",
                    identifiers={(DOMAIN, "dashboard_deleted-dash")},
                    name="Simple Kiosk - Old",
                ),
                "dev-eink": types.SimpleNamespace(
                    id="dev-eink",
                    identifiers={(DOMAIN, "dashboard_dashboard-eink")},
                    name="Simple Kiosk - Eink",
                ),
            }
            self.removed_ids: list[str] = []
            self.updated: list[tuple[str, str]] = []

        def async_remove_device(self, device_id: str) -> None:
            self.removed_ids.append(device_id)
            self.entries.pop(device_id, None)

        def async_get_device(self, identifiers):
            for dev in self.entries.values():
                if dev.identifiers == identifiers:
                    return dev
            return None

        def async_update_device(self, device_id: str, *, name: str) -> None:
            self.updated.append((device_id, name))
            if device_id in self.entries:
                self.entries[device_id].name = name

    dev_reg = _FakeDeviceRegistry()
    added_entities: list = []
    fire_mock = MagicMock()

    fake_hass = types.SimpleNamespace(
        _device_registry=dev_reg,
        data={
            "frontend_panels": {
                "dashboard-eink": types.SimpleNamespace(
                    component_name="lovelace", sidebar_title="Eink"
                ),
            },
            DOMAIN: {
                "dashboards": {
                    "deleted-dash": {"dashboard": "deleted-dash", "title": "Old"},
                },
                "discovered_dashboards": [
                    ("dashboard-eink", "Eink"),
                    ("deleted-dash", "Old"),
                    ("lovelace", "Overview"),
                ],
                "add_switch_entities": lambda ents: added_entities.extend(ents),
            },
        },
        bus=types.SimpleNamespace(async_fire=fire_mock),
    )
    fake_entry = types.SimpleNamespace(entry_id="hub-entry", title="Simple Kiosk")

    # 1. Deleted dashboard is removed from Device Registry and runtime state
    assert sync_discovered_dashboards(
        fake_hass, fake_entry, add_entities_dynamically=True
    ) is True
    assert dev_reg.removed_ids == ["dev-old"]
    assert "deleted-dash" not in fake_hass.data[DOMAIN]["dashboards"]
    fire_mock.assert_called_with(EVENT_UPDATED, {"entry_id": "hub-entry"})

    # 2. Unrelated panels_updated event with no Lovelace changes is a no-op
    fire_mock.reset_mock()
    assert sync_discovered_dashboards(
        fake_hass, fake_entry, add_entities_dynamically=True
    ) is False
    fire_mock.assert_not_called()

    # 3. Creating a new dashboard adds 8 switch entities dynamically & renaming updates device
    fake_hass.data["frontend_panels"]["dashboard-kitchen"] = types.SimpleNamespace(
        component_name="lovelace", sidebar_title="Kitchen"
    )
    fake_hass.data["frontend_panels"]["dashboard-eink"].sidebar_title = "Eink Display"

    assert sync_discovered_dashboards(
        fake_hass, fake_entry, add_entities_dynamically=True
    ) is True
    assert len(added_entities) == 8
    assert "dashboard-kitchen" in fake_hass.data[DOMAIN]["dashboards"]
    assert dev_reg.updated == [("dev-eink", "Simple Kiosk - Eink Display")]
    fire_mock.assert_called_with(EVENT_UPDATED, {"entry_id": "hub-entry"})
