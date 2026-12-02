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
specify a custom row order there. Version 0.1.4 bundles a separate dashboard
card with a switch, collapsible settings, and color swatches; it registers
itself for UI-managed dashboard resources. Existing entity unique IDs and saved values stay
the same after this change; user-customized entity names and icons take
precedence over integration defaults.

The standard device page cannot contain a free-form README. A short
[German control guide](../../docs/controls.de.md) and an optional
[Markdown help card](../../docs/homeassistant-help-card.de.yaml) are provided
for a dashboard beside the settings. Neither requires another HA component.
The bundled [dashboard card](../../docs/dashboard-card.de.md) uses the
integration's existing entities and displays German or English labels.

The receiver rejects malformed and replayed requests, restricts the webhook
to local POST requests, coalesces light commands to at most four per second,
and restores the resting color when the PC stops polling for three seconds.
The complete webhook URL is a secret and must never be committed or logged.

## Installation

For publication, the integration is packaged as a separate Marketplace
repository. On Home Assistant 2026.11 or later, users add that public GitHub
repository as a custom **Integration**, select **Install**, then add **Audio
Light Sync** under Devices & Services and choose a color-capable light. The
source monorepo remains private until publication, so that one-click route
cannot be tested against a public repository yet. The
[end-user guide](../../docs/marketplace-readme.de.md) describes the intended
flow. The package builder is `tools/build_marketplace_repository.py`.

For the existing private development installation, the offline installer
remains available as
[dist/audio-light-sync-ha-0.1.4-install.sh](../../dist/audio-light-sync-ha-0.1.4-install.sh).
If needed, transfer it to Home Assistant's `/config` directory and run:

```sh
sh /config/audio-light-sync-ha-0.1.4-install.sh
```

The installer checks the bundled archive before changing the installation,
puts the complete integration in `/config/custom_components/audio_light_sync`,
and moves an existing integration into `/config/audio_light_sync_backups`.
It does not touch Home Assistant's `.storage` configuration entries, the
existing pairing, or the Windows companion. It needs no HA token, GitHub
credentials, package manager, or internet access from Home Assistant.

Restart Home Assistant in **Settings → System → power icon → Restart Home
Assistant** after that manual update. Existing users can then inspect the
translated names, Music sync icon, and Configuration entities; refresh the
browser if labels are cached.
The integration's local brand icon is included in the installer. It represents
the blue resting ring, red pulse, and audio waveform; its editable SVG source
is in [assets](../../assets/audio-light-sync-icon.svg).
New users add **Audio Light Sync** under **Settings → Devices & services** and
select their color-capable ring light. The integration entry's **Reconfigure**
menu can change that light without losing settings or the PC pairing.

When the repository is public, this same one-file installer can be attached
to a release so users can download it without building it themselves.
Maintainers regenerate it after integration changes with
`py tools/build_ha_installer.py` from the `audio-light-sync` directory.

## First local setup

1. Install the integration with the single-file installer above.
2. Restart Home Assistant and add **Audio Light Sync** under Devices & Services,
   selecting the ring entity. Leave the new **Music sync** switch off initially.
3. Use **Configure** to display the generated webhook path. Combine it with
   the internal HTTPS address of HA when pairing the PC. Never post that URL
   in an issue or console transcript.
4. Test disabled polling and settings replies before enabling light commands.
   Disable any older music-ring process before testing to avoid competing
   control of the same ring.

The live audio-to-light path was verified against HA Core 2026.10.4. The
translation, entity-category, and icon update was verified on HA Core 2026.11.3.
The new reconfigure flow and dashboard card still need live checks.
