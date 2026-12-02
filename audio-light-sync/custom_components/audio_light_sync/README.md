# Audio Light Sync: experimental HA adapter

This source is for a custom Home Assistant integration. It is not yet a release.
It has no third-party Python requirements on the HA host and does not require
MQTT. The Windows companion source exists, but packaging and live verification are still in development.

The config flow selects one color-capable light and generates a random,
local-only webhook ID. The integration creates an enable switch and ten number
entities for bass thresholds, AGC timing, pulse hold, hue, and brightness.
Changing a number persists it in the config entry. The options dialog displays
the secret webhook path for pairing. A PC will receive current analysis values
in the response to each valid poll or state report. HA alone applies light
commands; no Home Assistant user token goes to the PC.

The receiver rejects malformed and replayed requests, restricts the webhook
to local POST requests, coalesces light commands to at most four per second,
and restores the resting color when the PC stops polling for three seconds.
The complete webhook URL is a secret and must never be committed or logged.

## First local smoke (experimental)

1. Copy the `audio_light_sync` directory under HA's `/config/custom_components/`.
2. Restart Home Assistant and add **Audio Light Sync** under Devices & Services,
   selecting the ring entity. Leave the new **Music sync** switch off initially.
3. Use **Configure** to display the generated webhook path. Combine it with
   the internal HTTPS address of HA when pairing the PC. Never post that URL
   in an issue or console transcript.
4. On Windows, run `py companion/live.py --pair --legacy-ca` from the `audio-light-sync` directory if your trusted local CA requires the same legacy mode as the earlier prototype. Paste the complete internal HTTPS webhook URL at the hidden prompt. Pairing sends one poll, then stores the scoped URL in the current Windows user's LocalAppData as plain JSON. It is not a HA user token.\n5. Run `py companion/live.py --duration 20` with the HA switch off. It should wait without sending light commands. Enable **Music sync** in HA and repeat the short run while audio plays.
   Disable any older music-ring process before testing to avoid competing
   control of the same ring.

This adapter was checked with isolated Python tests and source inspection
against HA Core 2026.10.4. It has **not** been loaded in a running HA instance.
The number/switch UI, config flow, startup, unload, certificate handling, and
end-to-end light latency still need a live smoke test.
