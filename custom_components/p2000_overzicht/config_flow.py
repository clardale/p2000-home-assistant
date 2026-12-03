"""Instellen: kies een plaats; we controleren meteen of die bestaat."""

from __future__ import annotations

import re
import unicodedata

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import API, CONF_PLAATS, DOMEIN


def maak_slug(tekst: str) -> str:
    """'Den Haag' -> 'den-haag', 'Sint-Michielsgestel' blijft heel."""
    kaal = unicodedata.normalize("NFKD", tekst).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", kaal.lower()).strip("-")


class P2000ConfigFlow(config_entries.ConfigFlow, domain=DOMEIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        fouten: dict[str, str] = {}
        if user_input is not None:
            slug = maak_slug(user_input[CONF_PLAATS])
            if not slug:
                fouten["base"] = "onbekende_plaats"
            else:
                await self.async_set_unique_id(slug)
                self._abort_if_unique_id_configured()
                try:
                    sessie = async_get_clientsession(self.hass)
                    async with sessie.get(API.format(plaats=slug), timeout=15) as antwoord:
                        if antwoord.status == 404:
                            fouten["base"] = "onbekende_plaats"
                        else:
                            antwoord.raise_for_status()
                except Exception:  # geen verbinding
                    fouten["base"] = "geen_verbinding"
                if not fouten:
                    return self.async_create_entry(
                        title=f"P2000 {user_input[CONF_PLAATS]}", data={CONF_PLAATS: slug}
                    )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_PLAATS): str}),
            errors=fouten,
        )
