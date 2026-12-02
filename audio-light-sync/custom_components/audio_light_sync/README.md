# Audio Light Sync: experimental HA adapter

This source is for a custom Home Assistant integration. It is not yet a release.
It has no third-party Python requirements on the HA host and does not require
MQTT. The Windows companion source exists, but distribution packaging is still in development.

The config flow selects one light (choose a color-capable one) and generates a random,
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
3. Disable the older music-ring process to avoid competing control of the same ring.
4. Use **Configure** to display the generated webhook path. Combine it with
   HA's internal HTTPS address. Do not share the complete URL.
5. On Windows, from the `audio-light-sync` directory, run
   `py companion/live.py --pair --legacy-ca` if your trusted local CA
   needs the same legacy mode as the earlier prototype. Paste the complete
   HTTPS webhook URL at the hidden prompt. Pairing sends one poll, then stores
   the scoped URL in the Windows user's LocalAppData as plain JSON.
6. Run `py companion/live.py --duration 20` with the HA switch off. It should
   wait without driving the light. Enable **Music sync** in HA and repeat the
   short run while audio plays.

On 2026-12-02 this adapter loaded in HomeOffice HA, showed the switch and ten controls, paired over internal HTTPS, and drove the ceiling-light ring from a 30-second Windows audio run. A subsequent run confirmed live pulse-hue edits and PC settings-version updates. Unload, credential rotation, timeout recovery, threshold edits, and end-to-end latency still need separate checks. The code remains an experimental local prototype.
