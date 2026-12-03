# Music ring dashboard card

After installing Audio Light Sync 0.1.7 and restarting Home Assistant, choose
**Add card → Audio Light Sync** on your dashboard. Or paste this into a new
card's YAML editor. The visual editor can set an optional title or select the
music sync switch if you have multiple Audio Light Sync devices:

```yaml
type: custom:audio-light-sync-card
```

The card finds the integration's entities automatically. The first row toggles
music sync with a split power control colored by the selected rest hue;
**Settings** expands the bass thresholds, rest and pulse colors,
and brightness controls. Choose colors using the colored swatches. The colors
retain full saturation; the exact degree controls remain on the device page.

Labels follow the Home Assistant interface language (English or German).
The expanded state belongs to this card and needs no helper. The integration
serves and registers the JavaScript automatically for UI-managed resources.
If your dashboard resources are managed in YAML, add
`/audio_light_sync_static/audio-light-sync-card.js?v=0.1.7` as a module once.

After an update, reload the browser page if the card does not appear.
