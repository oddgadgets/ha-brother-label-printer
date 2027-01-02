"""Printing from the device page: type, press Print, no action needed."""
from __future__ import annotations

from unittest.mock import patch

import pytest
from homeassistant.exceptions import ServiceValidationError
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.brother_label_printer.const import DOMAIN


@pytest.fixture
async def entry(hass):
    entry = MockConfigEntry(
        domain=DOMAIN, unique_id="192.0.2.30:9100", title="Labels",
        data={"name": "Labels", "host": "192.0.2.30", "port": 9100,
              "printer_model": "QL-710W", "label_size": "62", "tape_width_mm": "12"},
    )
    entry.add_to_hass(hass)
    with patch("custom_components.brother_label_printer.config_flow._can_connect", return_value=True):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry


async def _press(hass):
    with patch("custom_components.brother_label_printer.print_label_job") as job:
        await hass.services.async_call("button", "press", {"entity_id": "button.labels_print_label"},
                                       blocking=True)
    return job


async def test_typed_text_prints_with_todays_date(hass, entry, freezer):
    freezer.move_to("2027-01-02 12:00:00")
    await hass.services.async_call("text", "set_value",
                                   {"entity_id": "text.labels_label_text", "value": "Pea soup"}, blocking=True)
    job = await _press(hass)
    assert job.call_args.args[5] == "Pea soup\n02 JAN"


async def test_just_the_date_or_just_the_text(hass, entry, freezer):
    freezer.move_to("2027-01-02 12:00:00")
    assert (await _press(hass)).call_args.args[5] == "02 JAN"
    await hass.services.async_call("switch", "turn_off", {"entity_id": "switch.labels_add_today_s_date"},
                                   blocking=True)
    with pytest.raises(ServiceValidationError):
        await _press(hass)
    await hass.services.async_call("text", "set_value",
                                   {"entity_id": "text.labels_label_text", "value": "Rice"}, blocking=True)
    assert (await _press(hass)).call_args.args[5] == "Rice"
