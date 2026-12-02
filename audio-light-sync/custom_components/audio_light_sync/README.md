# Audio Light Sync: experimental HA adapter

This source is for a custom Home Assistant integration. It is not yet a release.
It has no third-party Python requirements on the HA host and does not require
MQTT. The Windows companion and HA light control were verified in HomeOffice
on 2026-12-02; packaging for other users is still in development.

The config flow selects one color-capable light and generates a random,
local-only webhook ID. The integration creates an enable switch and ten number
entities for bass thresholds, AGC timing, pulse hold, hue, and brightness.
Changing a number persists it in the config entry. The options dialog displays
the secret webhook path for pairing. A PC will receive current analysis values
in the response to each valid poll or state report. HA alone applies light
commands; no Home Assistant user token goes to the PC.

Entity and device names are translated in English and German through
`translations/en.json` and `translations/de.json`. Their icons come from
`icons.json`. The Music sync switch stays in **Controls**; the ten numeric
settings use the **Configuration** entity category. Home Assistant's device
page sorts each category by localized entity name, so this integration cannot
specify a custom row order there. Use a dashboard Entities card for a precise
order or grouped sections. Existing entity unique IDs and saved values stay
the same after this change; user-customized entity names and icons take
precedence over integration defaults.

The standard device page cannot contain a free-form README. A short
[German control guide](../../docs/controls.de.md) and an optional
[Markdown help card](../../docs/homeassistant-help-card.de.yaml) are provided
for a dashboard beside the settings. Neither requires another HA component.

The receiver rejects malformed and replayed requests, restricts the webhook
to local POST requests, coalesces light commands to at most four per second,
and restores the resting color when the PC stops polling for three seconds.
The complete webhook URL is a secret and must never be committed or logged.

## Update an existing Home Assistant installation

1. Copy the complete `audio_light_sync` directory to
   `/config/custom_components/audio_light_sync/`, replacing the older files.
   Include the new `icons.json` and the two translation files.
2. Restart Home Assistant. The existing integration entry and paired PC remain
   in place; do not remove or re-pair them.
3. Open the device in a German-language HA user profile. Check the translated
   names, the Music sync icon, and the separate Configuration card. Reload the
   browser if its cached translations are still shown.

## First local setup

1. Copy the `audio_light_sync` directory under HA's `/config/custom_components/`.
2. Restart Home Assistant and add **Audio Light Sync** under Devices & Services,
   selecting the ring entity. Leave the new **Music sync** switch off initially.
3. Use **Configure** to display the generated webhook path. Combine it with
   the internal HTTPS address of HA when pairing the PC. Never post that URL
   in an issue or console transcript.
4. Test disabled polling and settings replies before enabling light commands.
   Disable any older music-ring process before testing to avoid competing
   control of the same ring.

The live audio-to-light path was verified against HA Core 2026.10.4. The
translation, entity-category, and icon update still needs a live UI check.
