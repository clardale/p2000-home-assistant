from homeassistant.config_entries import ConfigEntryState
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.p2000_overzicht.config_flow import maak_slug
from custom_components.p2000_overzicht.const import DOMEIN

URL = "https://p2000overzicht.nl/api/meldingen/dordrecht"
ANTWOORD = {
    "plaats": "Dordrecht",
    "aantal": 2,
    "laatste": {"tijd": "2026-12-03T11:16:55.000Z", "dienst": "Ambulance", "waar": "Voorstraat, Dordrecht"},
    "meldingen": [
        {"tijd": "2026-12-03T11:16:55.000Z", "dienst": "Ambulance", "waar": "Voorstraat, Dordrecht"},
        {"tijd": "2026-12-03T11:00:00.000Z", "dienst": "Brandweer", "waar": "Singel, Dordrecht"},
    ],
}


def test_slug():
    assert maak_slug("Den Haag") == "den-haag"
    assert maak_slug("  's-Hertogenbosch ") == "s-hertogenbosch"
    assert maak_slug("Súdwest-Fryslân") == "sudwest-fryslan"
    assert maak_slug("???") == ""


async def test_sensor_toont_laatste_melding(hass, aioclient_mock):
    aioclient_mock.get(URL, json=ANTWOORD)
    entry = MockConfigEntry(domain=DOMEIN, data={"plaats": "dordrecht"}, unique_id="dordrecht")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    staat = hass.states.get("sensor.p2000_dordrecht")
    assert staat.state == "Ambulance Voorstraat, Dordrecht"
    assert staat.attributes["aantal"] == 2
    assert len(staat.attributes["meldingen"]) == 2


async def test_stille_plaats_is_geen(hass, aioclient_mock):
    aioclient_mock.get(URL, json={"plaats": "Dordrecht", "aantal": 0, "laatste": None, "meldingen": []})
    entry = MockConfigEntry(domain=DOMEIN, data={"plaats": "dordrecht"}, unique_id="dordrecht")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get("sensor.p2000_dordrecht").state == "geen"


async def test_site_down_geeft_nieuwe_poging(hass, aioclient_mock):
    aioclient_mock.get(URL, status=503)
    entry = MockConfigEntry(domain=DOMEIN, data={"plaats": "dordrecht"}, unique_id="dordrecht")
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_instellen_goede_plaats(hass, aioclient_mock):
    aioclient_mock.get(URL, json=ANTWOORD)
    r = await hass.config_entries.flow.async_init(DOMEIN, context={"source": "user"})
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"plaats": "Dordrecht"})
    assert r["type"] is FlowResultType.CREATE_ENTRY
    assert r["data"] == {"plaats": "dordrecht"}


async def test_instellen_onbekende_plaats(hass, aioclient_mock):
    aioclient_mock.get("https://p2000overzicht.nl/api/meldingen/nergens", status=404)
    r = await hass.config_entries.flow.async_init(DOMEIN, context={"source": "user"})
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {"plaats": "Nergens"})
    assert r["type"] is FlowResultType.FORM
    assert r["errors"] == {"base": "onbekende_plaats"}
