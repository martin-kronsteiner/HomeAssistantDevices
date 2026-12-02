# HomeAssistantDevices

Private development repository for Home Assistant device configurations, integrations, dashboards, automations, and companion tools.

## Areas

- [Amaze Fun ceiling light](devices/amaze-fun-ceiling-light/): device-specific mapping, dashboard, and operating notes.
- [Audio light sync](audio-light-sync/): reusable audio-reactive lighting project with a Windows audio companion and a Home Assistant integration.

## Current status

A local proof of concept drives the ceiling-light ring from Windows loopback audio. The planned publishable version is still in design and is not released. Its intended flow is: the PC analyzes audio locally and reports `pulse` or `rest`; Home Assistant keeps the controls and drives the light. The PC must not need a Home Assistant user token.

## Repository hygiene

Never commit Home Assistant tokens, Tuya local keys, MQTT credentials, unredacted diagnostics, or device exports that contain secrets. Use sanitized examples and fixtures. Device-specific files and reusable integration code have separate directories.

No publication license has been selected yet.
