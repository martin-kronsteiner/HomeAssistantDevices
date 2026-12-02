# HomeAssistantDevices

Home-Assistant-Geräte, Konfigurationen, Integrationen, Dashboards und
Begleitprogramme. Gerätespezifische Dateien und wiederverwendbare Software
sind getrennt abgelegt.

## Projekte

- [Amaze-Fun-Deckenleuchte](devices/amaze-fun-ceiling-light/): Zuordnung,
  Ringsteuerung und Home-Assistant-Beispiele.
- [Audio Light Sync](audio-light-sync/): Windows-Audioanalyse und Integration
  für farbfähige Leuchten. Ein/Aus, Schwellen, Farben und Helligkeiten sind
  in Home Assistant einstellbar. Der PC sendet keine Audiodaten und braucht
  keinen HA-Benutzer-Token.

## Audio Light Sync installieren

Für Home Assistant 2026.11 und neuer das separate
[AudioLightSync-Installations-Repository](https://github.com/martin-kronsteiner/AudioLightSync)
unter **Einstellungen → Marketplace → Von Link hinzufügen** eintragen, dann
das Repository öffnen und **Installieren** wählen. Das Windows-Programm und
die Entwicklungsquellen liegen unter [audio-light-sync/](audio-light-sync/).
Die [Anleitung](audio-light-sync/README.md) beschreibt Einrichtung, Kopplung,
Bedienung und bekannte Grenzen.

Das Sammel-Repository selbst hat mehrere Projekte und ist daher keine
installierbare Marketplace-Integration. Die Einzelintegration entsteht aus
`audio-light-sync/tools/build_marketplace_repository.py`.

## Mitwirken

Bitte keine Home-Assistant-Tokens, Webhook-Adressen, Tuya-Schlüssel,
MQTT-Zugangsdaten oder unbearbeitete Geräteexporte in Issues oder Commits
veröffentlichen. Der Quellcode steht unter [GPL-3.0](LICENSE).
