# P2000 Overzicht voor Home Assistant

P2000-meldingen (brandweer, ambulance, politie) van je eigen plaats in Home Assistant,
**zonder RTL-SDR-stick en antenne**. Gratis, geen account, geen sleutel. De gegevens komen van
[p2000overzicht.nl](https://p2000overzicht.nl/home-assistant).

Het is geen alarmlijn en niet de officiële bron: meldingen kunnen vertraagd of onvolledig zijn.
Bel bij nood **112**.

## Installeren (HACS)

1. HACS, drie puntjes rechtsboven, *Aangepaste repositories*: voeg
   `https://github.com/clardale/p2000-home-assistant` toe als type *Integratie*.
2. Download *P2000 Overzicht* en herstart Home Assistant.
3. Instellingen, Apparaten en diensten, *Integratie toevoegen*, *P2000 Overzicht*, typ je plaats
   (bijvoorbeeld `Dordrecht` of `Den Haag`). Een onbekende plaats wordt meteen gemeld.

Zonder HACS: kopieer `custom_components/p2000_overzicht` naar je eigen `custom_components`.

## Wat je krijgt

Per plaats één sensor, bijvoorbeeld `sensor.p2000_dordrecht`:

- **status**: de laatste melding (`Ambulance Voorstraat, Dordrecht`), of `geen` als het stil is;
- **attributen**: `aantal`, `tijd` (UTC), `dienst` en `meldingen` (de laatste twintig, nieuwste eerst).

Ververst elke twee minuten.

## Melding op je telefoon

```yaml
automation:
  - alias: "P2000 melding in mijn plaats"
    triggers:
      - trigger: state
        entity_id: sensor.p2000_dordrecht
    conditions:
      - condition: template
        value_template: "{{ trigger.to_state.state not in ['geen', 'unknown', 'unavailable'] }}"
    actions:
      - action: notify.mobile_app_mijn_telefoon
        data:
          title: "112 in Dordrecht"
          message: "{{ trigger.to_state.state }}"
```

## Liever zonder integratie

Dezelfde gegevens als JSON (`https://p2000overzicht.nl/api/meldingen/<plaats>`) of RSS
(`https://p2000overzicht.nl/feed/<plaats>`); zie de
[gids met een kant-en-klare `rest:`-sensor](https://p2000overzicht.nl/home-assistant).

## Ontwikkelen

```bash
uv venv --python 3.13 && uv pip install pytest-homeassistant-custom-component
.venv/bin/python -m pytest -q
```

## Onderhoud

Onderhouden door het bedrijf achter [p2000overzicht.nl](https://p2000overzicht.nl). Meldingen of ideeën: [issues](https://github.com/clardale/p2000-home-assistant/issues).
