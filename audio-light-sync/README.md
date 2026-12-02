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

The [experimental Home Assistant adapter](custom_components/audio_light_sync/) now creates a local-only webhook, one enable switch, and ten control entities. It returns analysis settings to a companion request and drives the selected light on state changes. The [receiver protocol core](custom_components/audio_light_sync/protocol.py) is independently tested. The adapter has only passed isolated tests with simulated HA services, not a live Home Assistant installation. The [Windows webhook companion](companion/live.py) now pairs once with a scoped local webhook URL, polls HA for settings, and reports only state changes. It stores that URL in the Windows user's LocalAppData as a local secret; it is not a HA user token. The HA adapter and sender passed isolated tests but **have not yet been connected to a live HA instance**. See [the protocol design](docs/protocol-v1.md).

## Publication work still open

- Package the Windows audio companion so end users do not have to install Python modules by hand. The current source uses existing NumPy and soundcard installations. Raw audio remains on the PC.
- Validate and package the HA integration for pairing, status, controls, and light selection in a running HA installation.
- Replace the one-time manual URL pairing and plain per-user local file with a polished pairing flow and protected Windows credential storage. The current PC code does not use a HA user token.
- Verify live settings delivery and light control on HA Core; the protocol and source code are in place, but the live end-to-end test is pending.
- Handle disconnects, startup, re-pairing, and credential rotation in the implementation.

The package format, supported Home Assistant installation path, and live transport still need validation. The source code is experimental and not a published release.

## Initial behavior to retain

- Audio source: Windows playback loopback, with input-device selection as a future option.
- Bass analysis: short windows and adaptive gain over roughly 1–2 seconds; noise gate, fast attack, slower decay, and separate on/off thresholds. A logarithmic mapping remains an option to evaluate; it is not in the current binary detector.
- Limit processing and light updates independently. The observed prototype uses short audio windows and caps light commands; the light's own response time is the practical limit.
- Binary pulse/rest output. Allow Home Assistant users to set thresholds and both colors/brightness levels.

No account secrets, broker passwords, or unredacted Home Assistant exports belong in this repository.
