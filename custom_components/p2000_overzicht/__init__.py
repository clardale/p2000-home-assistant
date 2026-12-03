"""P2000-meldingen van een plaats in Home Assistant, zonder RTL-SDR-stick."""

from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import API, CONF_PLAATS, DOMEIN, INTERVAL_SECONDEN

PLATFORMS = ["sensor"]
_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    sessie = async_get_clientsession(hass)
    plaats = entry.data[CONF_PLAATS]

    async def _ophalen() -> dict:
        try:
            async with sessie.get(API.format(plaats=plaats), timeout=15) as antwoord:
                antwoord.raise_for_status()
                return await antwoord.json()
        except Exception as fout:  # netwerk of JSON stuk: sensor wordt 'niet beschikbaar'
            raise UpdateFailed(f"P2000 Overzicht niet bereikbaar: {fout}") from fout

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        config_entry=entry,
        name=f"P2000 {plaats}",
        update_method=_ophalen,
        update_interval=timedelta(seconds=INTERVAL_SECONDEN),
    )
    await coordinator.async_config_entry_first_refresh()
    hass.data.setdefault(DOMEIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMEIN].pop(entry.entry_id)
        return True
    return False
