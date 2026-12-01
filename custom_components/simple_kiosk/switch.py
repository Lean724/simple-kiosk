"""Switch platform for Simple Kiosk (one device and 8 switches per dashboard)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import STATE_OFF, STATE_ON, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import (
    DASHBOARD_SWITCH_SPECS,
    DOMAIN,
    EVENT_UPDATED,
    VERSION,
    DashboardSwitchSpec,
    default_dashboard_state,
)


def create_dashboard_switches(
    hass: HomeAssistant,
    entry: ConfigEntry,
    url_path: str,
    title: str,
) -> list[SimpleKioskDashboardSwitch]:
    """Create the 8 switch entities for a single dashboard."""
    return [
        SimpleKioskDashboardSwitch(hass, entry, url_path, title, spec)
        for spec in DASHBOARD_SWITCH_SPECS
    ]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up per-dashboard switch entities for every discovered dashboard."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    domain_data["add_switch_entities"] = async_add_entities
    discovered: list[tuple[str, str]] = domain_data.get("discovered_dashboards", [])

    entities: list[SimpleKioskDashboardSwitch] = []
    for url_path, title in discovered:
        entities.extend(create_dashboard_switches(hass, entry, url_path, title))

    async_add_entities(entities)


class SimpleKioskDashboardSwitch(SwitchEntity, RestoreEntity):
    """Switch entity controlling one Simple Kiosk setting for a specific dashboard."""

    _attr_has_entity_name = True

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        dashboard_path: str,
        dashboard_title: str,
        spec: DashboardSwitchSpec,
    ) -> None:
        """Initialize the dashboard switch."""
        self.hass = hass
        self._entry = entry
        self._dashboard_path = dashboard_path
        self._dashboard_title = dashboard_title
        self._spec = spec

        self._attr_unique_id = f"{DOMAIN}_{dashboard_path}_{spec.key}"
        self._attr_translation_key = spec.translation_key
        self._attr_is_on = spec.default
        if spec.is_config:
            self._attr_entity_category = EntityCategory.CONFIG

        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"dashboard_{dashboard_path}")},
            name=f"Simple Kiosk - {dashboard_title}",
            manufacturer="Simple Kiosk",
            model=f"Dashboard ({dashboard_path})",
            sw_version=VERSION,
        )

    @property
    def icon(self) -> str:
        """Return icon reflecting current switch state."""
        return self._spec.icon_on if self._attr_is_on else self._spec.icon_off

    async def async_added_to_hass(self) -> None:
        """Restore previous switch state across restarts and notify clients."""
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state is not None and last_state.state in (STATE_ON, STATE_OFF):
            self._attr_is_on = last_state.state == STATE_ON
        else:
            self._attr_is_on = self._spec.default

        self._sync_runtime_and_notify()

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn this dashboard option on."""
        self._attr_is_on = True
        self.async_write_ha_state()
        self._sync_runtime_and_notify()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn this dashboard option off."""
        self._attr_is_on = False
        self.async_write_ha_state()
        self._sync_runtime_and_notify()

    def _sync_runtime_and_notify(self) -> None:
        """Persist value and entity_id into runtime state and broadcast update."""
        domain_data = self.hass.data.setdefault(DOMAIN, {})
        dashboards = domain_data.setdefault("dashboards", {})
        if self._dashboard_path not in dashboards:
            dashboards[self._dashboard_path] = default_dashboard_state(
                self._dashboard_path, self._dashboard_title
            )
        dashboards[self._dashboard_path][self._spec.key] = bool(self._attr_is_on)
        entity_id = getattr(self, "entity_id", None)
        if entity_id:
            dashboards[self._dashboard_path].setdefault("entity_ids", {})[
                self._spec.key
            ] = entity_id
        self.hass.bus.async_fire(
            EVENT_UPDATED,
            {
                "dashboard": self._dashboard_path,
                "option": self._spec.key,
                "value": bool(self._attr_is_on),
            },
        )
