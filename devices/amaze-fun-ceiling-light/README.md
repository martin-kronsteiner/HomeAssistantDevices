# Amaze Fun ceiling light

This directory is for everything specific to the Amaze Fun ceiling light: Tuya Local device mapping, Home Assistant dashboard, automations, and device notes. General audio analysis and its Home Assistant interface belong in [audio-light-sync](../../audio-light-sync/).

## Known local setup

- Home Assistant exposes the main light as `light.homeoffice_ceiling_light_white` and the ring as `light.homeoffice_ceiling_light_ring`.
- The ring reacts to local color commands in the light's Colour mode. Smart Life's Music mode can retain control and prevent the local color command from taking effect.
- A local prototype changes the entire ring between a dim blue resting state and a bright red pulse. The pulse is deliberately binary because intermediate brightness changes were hard to notice.
- The Tuya Local device definition contains product and datapoint mapping. The working local installation and its credentials are not represented by this directory yet.

## Import policy

Before adding a device definition or dashboard export, remove local keys, passwords, network identifiers, personal identifiers, and site-specific entity IDs where practical. Place portable examples here and document any substitutions needed for another Home Assistant installation.

## Current local Home Assistant templates

- [Helper package](home-assistant/homeoffice_ring_pulse_helpers.yaml): eight input numbers for the bass thresholds and two ring states, plus a script that sets the observed reference values once.
- [Settings card](home-assistant/homeoffice_ring_pulse_card.yaml): the matching entities card shown in the local dashboard.

These are a snapshot of the current HomeOffice setup, with fixed entity IDs and a manual package/card installation path. The default-setting script overwrites the eight helper values when run. They are not yet a distributable integration. The future integration should create and manage its own controls without requiring users to copy these files.

The Tuya Local device mapping has not been imported or independently verified in this repository.
