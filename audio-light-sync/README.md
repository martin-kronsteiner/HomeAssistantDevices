# Audio light sync

A reusable project for driving a Home Assistant light from locally analyzed PC audio. The current proof of concept was tested with the Amaze Fun ceiling-light ring; see its [device directory](../devices/amaze-fun-ceiling-light/).

## Verified prototype

A Windows PC captures its playback through WASAPI loopback, measures the bass level, and switches the entire ring between two visibly distinct states: dim blue at rest and bright red for a pulse. A Home Assistant dashboard already exposes threshold, hue, and brightness helpers. The existing PC prototype calls Home Assistant with a user token; this is a test setup and is **not** the intended distribution model. A separate MQTT bridge draft exists but is not yet a verified replacement.

The useful local controls are noise floor, minimum bass level, AGC trigger and release thresholds, rest/pulse hue, and rest/pulse brightness. Typical trial settings were blue at 10% and red at 100%; these are starting values, not calibrated defaults for every light or audio device.

## Token-free detector module

[companion/bass_detector.py](companion/bass_detector.py) extracts the tested bass threshold and pulse/rest state logic into a local processing module. It accepts PCM windows and current settings, and returns state changes. It does not open a sound device, use the network, authenticate to Home Assistant, or drive a light. The HA helper values convert to detector thresholds through `PulseSettings.from_ha_controls`.

To run the deterministic checks on a PC with NumPy installed:

```powershell
cd C:\Dev\Repos\HomeAssistantDevices\audio-light-sync
py -m unittest discover -s tests -v
```

[companion/loopback_preview.py](companion/loopback_preview.py) now connects that detector to Windows WASAPI playback loopback for a local preview:

```powershell
cd C:\Dev\Repos\HomeAssistantDevices\audio-light-sync
py companion/loopback_preview.py --list-devices
py companion/loopback_preview.py --duration 20
```

It prints only `PULSE` and `REST` transitions. It uses the current HA helper reference values as command-line defaults, but it does not read them from HA. It requires the already installed NumPy and soundcard packages. No audio, events, or credentials are sent from this preview. The Windows loopback preview produced clear PULSE/REST transitions on an ASUS PB287Q output on 2026-12-02.

## Live verification (2026-12-02)

The [Home Assistant adapter](custom_components/audio_light_sync/) loaded in the HomeOffice HA instance, created the **Music sync** switch and ten controls, and paired over the local HTTPS webhook. The [Windows companion](companion/live.py) ran for 30 seconds from the ASUS PB287Q loopback. With the HA switch enabled, the user confirmed that the ring responded to music and the console reported alternating `PULSE` and `REST` states. No HA user token was entered on the PC. The companion stores the scoped webhook URL in the Windows user's LocalAppData as plain JSON.

A second 30-second run with the revised sender showed alternating `PULSE`/`REST` without consecutive duplicate `PULSE` reports. HA settings versions 5–8 reached the PC while music played, and changing the pulse hue visibly changed the ring color. Eighteen isolated tests pass. Live threshold edits, disconnect recovery, and command latency still need verification. See [the protocol design](docs/protocol-v1.md).

## Windows sign-in startup (experimental)

[The startup runner](companion/startup.pyw) can keep the already paired companion running without a console. It waits for the HA switch and writes a rotating log under the Windows user's `LocalAppData/AudioLightSync`. [The per-user setup script](tools/Set-AudioLightSyncAutostart.ps1) manages only the `HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run` entry named `AudioLightSync`; it does not change HA or install Python packages.

From the `audio-light-sync` directory in PowerShell:

```powershell
.\tools\Set-AudioLightSyncAutostart.ps1 -Mode Status
.\tools\Set-AudioLightSyncAutostart.ps1 -Mode Enable
.\tools\Set-AudioLightSyncAutostart.ps1 -Mode Disable
```

Enabling takes effect at the next Windows sign-in. Keep the repository at the same path and avoid starting a second manual companion. The source now uses a Windows session mutex to reject a duplicate process. This startup path has passed syntax checks only; it has **not** yet been exercised on Windows.

## Publication work still open

- Package the Windows audio companion so end users do not have to install Python modules by hand. The current source uses existing NumPy and soundcard installations. Raw audio remains on the PC.
- Package the HA integration for wider installation; add connection status and a smoother light-selection workflow.
- Replace the one-time manual URL pairing and plain per-user local file with a polished pairing flow and protected Windows credential storage. The current PC code does not use a HA user token.
- Verify changing thresholds and colors live, disconnect recovery, and command latency on the actual light.
- Handle disconnects, startup, re-pairing, and credential rotation in the implementation.

The package format and supported Home Assistant installation path for other users still need validation. This is a working local prototype, not a published release.

## Initial behavior to retain

- Audio source: Windows playback loopback, with input-device selection as a future option.
- Bass analysis: short windows and adaptive gain over roughly 1–2 seconds; noise gate, fast attack, slower decay, and separate on/off thresholds. A logarithmic mapping remains an option to evaluate; it is not in the current binary detector.
- Limit processing and light updates independently. The observed prototype uses short audio windows and caps light commands; the light's own response time is the practical limit.
- Binary pulse/rest output. Allow Home Assistant users to set thresholds and both colors/brightness levels.

No account secrets, broker passwords, or unredacted Home Assistant exports belong in this repository.
