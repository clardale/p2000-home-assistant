# P2000 Overzicht voor Home Assistant

P2000-meldingen (brandweer, ambulance, politie) van je eigen plaats in Home Assistant,
**zonder RTL-SDR-stick en antenne**. Gratis, geen account bij ons, geen sleutel. De gegevens komen van
[p2000overzicht.nl](https://p2000overzicht.nl/home-assistant).

Het is geen alarmlijn en niet de officiële bron: meldingen kunnen vertraagd of onvolledig zijn.
Bel bij nood **112**.

## Installeren

[![Open je Home Assistant en bekijk deze integratie in de Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=clardale&repository=p2000-home-assistant&category=integration)

1. Ga in Home Assistant naar *Instellingen*, *Marketplace* en zoek op **P2000 Overzicht**. Of druk op de knop hierboven.
   De eerste keer vraagt Home Assistant je akkoord op de risico's. Een GitHub-account heb je niet nodig.
2. Kies *Installeren*. Vraagt Home Assistant daarna om een herstart, doe die dan eerst.
3. Opent het instelscherm niet vanzelf, ga dan naar *Instellingen*, *Apparaten en diensten*, *Integratie toevoegen*,
   *P2000 Overzicht*. Typ je plaats
   (bijvoorbeeld `Dordrecht` of `Den Haag`). Een onbekende plaats wordt meteen gemeld.

De Marketplace zit in Home Assistant sinds versie 2026.11. Op een oudere versie zoek je op
P2000 Overzicht in [HACS](https://hacs.xyz); HACS zelf vraagt wel om een GitHub-account. Met de hand kan ook: kopieer `custom_components/p2000_overzicht` naar de map `custom_components` in
je configuratiemap en start Home Assistant opnieuw.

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
        value_template: >
          {% set oud = (trigger.from_state.attributes if trigger.from_state else {}).get('meldingen') %}
          {% set nu = trigger.to_state.attributes.get('meldingen') %}
          {{ nu and oud is not none and (not oud or nu[0].tijd > oud[0].tijd) }}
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
