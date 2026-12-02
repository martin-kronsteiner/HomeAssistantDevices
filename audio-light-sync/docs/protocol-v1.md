# Protocol v1 draft — PC ↔ Home Assistant

**Draft contract.** The [receiver protocol and experimental HA adapter](../custom_components/audio_light_sync/) implement the HA side in source form. The adapter loaded in the HomeOffice HA instance and the [Windows sender](../companion/live.py) drove the ring in a 30-second music test on 2026-12-02. A follow-up Windows run confirmed that the duplicate-report fix removed consecutive duplicate `PULSE` lines and that changing pulse hue in HA changed the ring color.

## Responsibilities

| Component | Responsibility |
| --- | --- |
| Windows companion | Capture local playback, calculate bass, keep pulse/rest state, fetch the current analysis controls, report transitions. Raw audio remains on the PC. |
| Home Assistant integration | Own the enable switch, thresholds, selected light, colors and brightness; validate incoming events; rate-limit light commands; restore rest after timeout. Connection status is planned. |

The companion does **not** use a Home Assistant user access token. The proposed transport is a locally restricted HTTPS webhook. Its randomly generated webhook ID is still a **secret that grants limited access** to this one integration. Pairing and storage of that secret must be designed and tested before release.

## Request/response sketch

The PC sends a POST to `/api/webhook/<random-id>` over the local LAN using HTTPS with normal certificate and hostname verification. A state report:

```json
{"protocol":1,"kind":"state","session":"0123456789abcdef0123456789abcdef","sequence":17,"state":"pulse"}
```

A settings poll while idle or disabled:

```json
{"protocol":1,"kind":"poll","session":"0123456789abcdef0123456789abcdef","sequence":18}
```

Proposed response to both valid requests:

```json
{
  "protocol": 1,
  "enabled": true,
  "settings_version": 7,
  "analysis": {
    "noise_milli": 3,
    "peak_milli": 12,
    "trigger_percent": 55,
    "release_percent": 25,
    "agc_seconds": 1.5,
    "pulse_hold_seconds": 0.30
  }
}
```

The PC validates all numeric values and applies a complete settings snapshot atomically. The HA integration validates the protocol, JSON size/type, state enum, session and monotonic sequence. It ignores stale/out-of-order state reports. It does not accept a light entity ID or colors from the PC: the user selects these in HA.

## Timing and recovery

- Analyze audio in about 20 short windows per second.
- Report only state changes, rate limited to at most four per second; send an idle poll about every two seconds to learn whether HA has enabled the feature and to get changed settings.
- HA owns the selected light and sends a new light command only on a meaningful state or control change. Its command rate and device response time still need measurement.
- On PC disconnect, HA is coded to restore the resting state after three seconds; that recovery still needs a live test. On restart or reconnect, the PC generates a new session and first fetches settings. No stale event queue is replayed.
- If HA is unreachable, the companion continues or pauses local analysis but sends no light commands. The integration must never leave the light in a pulse indefinitely.
- The integration must allow credential rotation and removal. Do not log full webhook URLs or secrets.

## Webhook implementation and remaining validation

Home Assistant documents that a webhook ID is effectively a password and that local-only webhooks accept only local requests. The adapter generates a unique ID and registers the handler with `local_only=True`, limiting it to POST. HTTPS certificate verification stays on. A local-only webhook is not a substitute for keeping its ID secret.

- [Home Assistant webhook reference](https://www.home-assistant.io/triggers/webhook/)
- [Home Assistant integration security guide](https://contributors.home-assistant.io/security/guides/integrations/)

Open implementation choices: a polished pairing experience, Windows credential encryption, status display, and credential rotation. The current code stores the scoped webhook URL in the Windows user's LocalAppData as plain JSON; it does not store a HA user token. The HA startup, UI controls, local HTTPS pairing, and live pulse/rest light control were checked in HomeOffice. A live hue edit and settings-version delivery were verified. Threshold edits, reconnects, and timeout recovery remain to be tested.
