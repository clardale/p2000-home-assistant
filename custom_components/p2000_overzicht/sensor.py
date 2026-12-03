"""Sensor: de laatste melding in een plaats, met de lijst als attribuut."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_PLAATS, DOMEIN


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([LaatsteMelding(hass.data[DOMEIN][entry.entry_id], entry)])


class LaatsteMelding(CoordinatorEntity, SensorEntity):
    _attr_icon = "mdi:ambulance"

    def __init__(self, coordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        plaats = entry.data[CONF_PLAATS]
        self._attr_unique_id = f"{DOMEIN}_{plaats}"
        self._attr_name = f"P2000 {plaats.replace('-', ' ').title()}"

    @property
    def native_value(self) -> str:
        laatste = (self.coordinator.data or {}).get("laatste")
        if not laatste:
            return "geen"
        return f"{laatste['dienst']} {laatste['waar']}"

    @property
    def extra_state_attributes(self) -> dict:
        data = self.coordinator.data or {}
        laatste = data.get("laatste") or {}
        return {
            "aantal": data.get("aantal", 0),
            "tijd": laatste.get("tijd"),
            "dienst": laatste.get("dienst"),
            "meldingen": data.get("meldingen", []),
            "attribution": "p2000overzicht.nl, geen officiële bron",
        }
