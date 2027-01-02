"""Print the label typed on the device page, no action needed."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .entity import device_info


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([PrintButton(entry)])


def label_text(text: str, add_date: bool) -> str:
    """The typed text, with today's date (02 JAN) on its own line below it."""
    lines = [text.strip()] if text.strip() else []
    if add_date:
        lines.append(dt_util.now().strftime("%d %b").upper())
    return "\n".join(lines)


class PrintButton(ButtonEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "print"

    def __init__(self, entry: ConfigEntry) -> None:
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_print"
        self._attr_device_info = device_info(entry)

    async def async_press(self) -> None:
        from . import PRINT_LABEL_SCHEMA, async_print

        quick = self._entry.runtime_data
        if not (text := label_text(quick.text, quick.add_date)):
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="nothing_to_print")
        await async_print(self.hass, self._entry,
                          PRINT_LABEL_SCHEMA({"text": text, "alignment": "center", "text_size": "large"}))
