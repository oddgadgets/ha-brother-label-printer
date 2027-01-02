"""Whether the Print button adds today's date under the text."""

from __future__ import annotations

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .entity import device_info


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([AddDate(entry)])


class AddDate(SwitchEntity, RestoreEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "add_date"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, entry: ConfigEntry) -> None:
        self._label = entry.runtime_data
        self._attr_unique_id = f"{entry.entry_id}_add_date"
        self._attr_device_info = device_info(entry)

    @property
    def is_on(self) -> bool:
        return self._label.add_date

    async def async_added_to_hass(self) -> None:
        if (last := await self.async_get_last_state()) and last.state in ("on", "off"):
            self._label.add_date = last.state == "on"

    async def async_turn_on(self, **kwargs) -> None:
        self._label.add_date = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs) -> None:
        self._label.add_date = False
        self.async_write_ha_state()
