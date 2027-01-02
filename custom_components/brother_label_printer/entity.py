"""What the printer's entities share: one device, and the quick label typed on its page."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.helpers.device_registry import DeviceInfo

from .const import DOMAIN


@dataclass
class QuickLabel:
    """The label the Print button prints."""

    text: str = ""
    add_date: bool = True


def device_info(entry: ConfigEntry) -> DeviceInfo:
    return DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        name=entry.title,
        manufacturer="Brother",
        model=entry.data.get("printer_model", "Label printer"),
        configuration_url=f"http://{entry.data[CONF_HOST]}",
    )
