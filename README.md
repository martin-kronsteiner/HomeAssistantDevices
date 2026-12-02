# HomeAssistantDevices

Private development repository for Home Assistant device configurations, integrations, dashboards, automations, and companion tools.

## Areas

- [Amaze Fun ceiling light](devices/amaze-fun-ceiling-light/): device-specific mapping, dashboard, and operating notes.
- [Audio light sync](audio-light-sync/): reusable audio-reactive lighting project with a Windows audio companion and a Home Assistant integration.

## Current status

[Audio Light Sync](audio-light-sync/README.md) is verified on the HomeOffice ceiling-light ring through HA integration version 0.1.2. The current source version 0.1.3 adds a color-capable target check and a way to reconfigure the light while keeping the PC pairing.

The Windows setup builds on GitHub Actions and includes its runtime dependencies, start-menu entries, optional autostart, and uninstall. A real Windows installation test is still pending. The Marketplace repository package can be generated from this monorepo, but the Marketplace requires a separate public installation repository; this source repository remains private for now. See the [function and installation guide](audio-light-sync/README.md).

## Repository hygiene

Never commit Home Assistant tokens, Tuya local keys, MQTT credentials, unredacted diagnostics, or device exports that contain secrets. Use sanitized examples and fixtures. Device-specific files and reusable integration code have separate directories.

No publication license has been selected yet.
