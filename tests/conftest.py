"""Pytest configuration with lightweight Home Assistant stubs for offline unit testing."""

from __future__ import annotations

from importlib.machinery import ModuleSpec
from pathlib import Path
import sys
import types

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _make_module(name: str, is_package: bool = False) -> types.ModuleType:
    mod = types.ModuleType(name)
    mod.__spec__ = ModuleSpec(name, loader=None, is_package=is_package)
    if is_package:
        mod.__path__ = []
    sys.modules[name] = mod
    return mod


def _install_ha_stubs() -> None:
    if "homeassistant" in sys.modules:
        return

    ha = _make_module("homeassistant", is_package=True)

    ha_const = _make_module("homeassistant.const")
    ha_const.STATE_OFF = "off"
    ha_const.STATE_ON = "on"
    ha_const.EntityCategory = types.SimpleNamespace(
        CONFIG="config", DIAGNOSTIC="diagnostic"
    )

    ha_core = _make_module("homeassistant.core")
    ha_core.Event = object
    ha_core.HomeAssistant = object
    ha_core.callback = lambda fn: fn

    ha_config_entries = _make_module("homeassistant.config_entries")

    class _ConfigFlow:
        def __init_subclass__(cls, **kwargs):
            super().__init_subclass__()

    class _OptionsFlow:
        pass

    ha_config_entries.ConfigEntry = object
    ha_config_entries.ConfigFlow = _ConfigFlow
    ha_config_entries.ConfigFlowResult = dict
    ha_config_entries.OptionsFlow = _OptionsFlow

    ha_components = _make_module("homeassistant.components", is_package=True)

    ha_frontend = _make_module("homeassistant.components.frontend")
    ha_frontend.add_extra_js_url = lambda hass, url: None
    ha_frontend.async_remove_panel = lambda hass, url_path: None
    ha_components.frontend = ha_frontend

    ha_panel_custom = _make_module("homeassistant.components.panel_custom")

    async def _async_register_panel(*args, **kwargs):
        return None

    ha_panel_custom.async_register_panel = _async_register_panel
    ha_components.panel_custom = ha_panel_custom

    ha_http = _make_module("homeassistant.components.http")

    class _StaticPathConfig:
        def __init__(self, url_path: str, path: str, cache_headers: bool = True):
            self.url_path = url_path
            self.path = path
            self.cache_headers = cache_headers

    ha_http.StaticPathConfig = _StaticPathConfig
    ha_components.http = ha_http

    ha_ws = _make_module("homeassistant.components.websocket_api")
    ha_ws.ActiveConnection = object
    ha_ws.websocket_command = lambda schema: (lambda fn: fn)
    ha_ws.async_register_command = lambda hass, cmd: None
    ha_components.websocket_api = ha_ws

    ha_switch = _make_module("homeassistant.components.switch")

    class _SwitchEntity:
        _attr_is_on: bool = False

        @property
        def is_on(self) -> bool:
            return self._attr_is_on

        async def async_added_to_hass(self) -> None:
            return None

        def async_write_ha_state(self) -> None:
            return None

    ha_switch.SwitchEntity = _SwitchEntity
    ha_components.switch = ha_switch

    ha_helpers = _make_module("homeassistant.helpers", is_package=True)

    ha_typing = _make_module("homeassistant.helpers.typing")
    ha_typing.ConfigType = dict
    ha_helpers.typing = ha_typing

    ha_cv = _make_module("homeassistant.helpers.config_validation")
    ha_cv.config_entry_only_config_schema = lambda domain: (lambda cfg: cfg)
    ha_helpers.config_validation = ha_cv

    ha_device_registry = _make_module("homeassistant.helpers.device_registry")
    ha_device_registry.DeviceInfo = dict
    ha_device_registry.async_get = lambda hass: getattr(hass, "_device_registry", None)
    ha_device_registry.async_entries_for_config_entry = (
        lambda reg, entry_id: list(reg.entries.values()) if reg else []
    )
    ha_helpers.device_registry = ha_device_registry

    ha_entity_platform = _make_module("homeassistant.helpers.entity_platform")
    ha_entity_platform.AddEntitiesCallback = object
    ha_helpers.entity_platform = ha_entity_platform

    ha_restore_state = _make_module("homeassistant.helpers.restore_state")

    class _RestoreEntity:
        async def async_get_last_state(self):
            return None

    ha_restore_state.RestoreEntity = _RestoreEntity
    ha_helpers.restore_state = ha_restore_state

    ha_selector = _make_module("homeassistant.helpers.selector")
    ha_selector.SelectOptionDict = dict
    ha_selector.TextSelector = lambda *a, **k: object()
    ha_selector.BooleanSelector = lambda *a, **k: object()
    ha_selector.SelectSelector = lambda *a, **k: object()
    ha_selector.SelectSelectorConfig = lambda **k: k
    ha_selector.SelectSelectorMode = types.SimpleNamespace(DROPDOWN="dropdown")
    ha_helpers.selector = ha_selector

    ha.const = ha_const
    ha.core = ha_core
    ha.config_entries = ha_config_entries
    ha.components = ha_components
    ha.helpers = ha_helpers


_install_ha_stubs()
