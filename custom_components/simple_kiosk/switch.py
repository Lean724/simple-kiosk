"""Switch platform for Simple Kiosk profiles."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import STATE_OFF
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import (
    CONF_NAME,
    DEFAULT_NAME,
    DOMAIN,
    EVENT_UPDATED,
    VERSION,
    resolve_profile_config,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Simple Kiosk switch entity for a profile config entry."""
    async_add_entities([SimpleKioskSwitch(hass, entry)])


class SimpleKioskSwitch(SwitchEntity, RestoreEntity):
    """Switch entity that toggles a Simple Kiosk profile in real time."""

    _attr_has_entity_name = True
    _attr_translation_key = "kiosk_mode"
    _attr_icon = "mdi:fullscreen"

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialize the switch."""
        self.hass = hass
        self._entry = entry
        cfg = resolve_profile_config(entry.data, entry.options)
        profile_name = cfg.get(CONF_NAME, entry.title or DEFAULT_NAME)

        self._attr_unique_id = f"{entry.entry_id}_kiosk_mode"
        self._attr_is_on = True
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=profile_name,
            manufacturer="Simple Kiosk",
            model="Kiosk Profile",
            sw_version=VERSION,
        )

    @property
    def icon(self) -> str:
        """Return icon reflecting current fullscreen state."""
        return "mdi:fullscreen" if self._attr_is_on else "mdi:fullscreen-exit"

    async def async_added_to_hass(self) -> None:
        """Restore previous switch state across restarts and notify clients."""
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state is not None:
            self._attr_is_on = last_state.state != STATE_OFF
        else:
            self._attr_is_on = True

        self._sync_runtime_and_notify()

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Enable fullscreen kiosk mode for this profile."""
        self._attr_is_on = True
        self.async_write_ha_state()
        self._sync_runtime_and_notify()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Disable fullscreen kiosk mode and restore bars immediately."""
        self._attr_is_on = False
        self.async_write_ha_state()
        self._sync_runtime_and_notify()

    def _sync_runtime_and_notify(self) -> None:
        """Update runtime state and notify connected frontends."""
        entries = self.hass.data.get(DOMAIN, {}).get("entries", {})
        if self._entry.entry_id in entries:
            entries[self._entry.entry_id]["enabled"] = bool(self._attr_is_on)
        self.hass.bus.async_fire(
            EVENT_UPDATED,
            {
                "entry_id": self._entry.entry_id,
                "enabled": bool(self._attr_is_on),
            },
        )
