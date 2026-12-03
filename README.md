# HomeAssistantDevices

Home-Assistant-Geräte, Konfigurationen, Integrationen, Dashboards und
Begleitprogramme. Gerätespezifische Dateien und wiederverwendbare Software
sind getrennt abgelegt.

## Projekte

- [Amaze-Fun-Deckenleuchte](devices/amaze-fun-ceiling-light/): Zuordnung,
  Ringsteuerung und eine eigenständige Dashboard-Karte für Hauptschalter,
  Weiß und Farbring.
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

Dieses Sammel-Repository ist als Dashboard-Plugin für die
[Deckenleuchten-Karte](dist/ceiling-light-control-card.js) eingerichtet:
**Marketplace → Aus Link hinzufügen** und dieses öffentliche Repository
als Dashboard hinzufügen. Die neueste Karten-Release enthält die benötigte
JavaScript-Datei (siehe [Lampenanleitung](devices/amaze-fun-ceiling-light/README.md)).
Die Karte braucht weder `card-mod` noch
`expander-card`. Für Audio Light Sync gibt es weiterhin das separate
Installations-Repository; dessen Integration entsteht aus
`audio-light-sync/tools/build_marketplace_repository.py`.

Das [Geräteprofil](devices/amaze-fun-ceiling-light/tuya-local/amaze_fun_ceiling_light.yaml)
ist zusätzlich im [Tuya-Local-Fork](https://github.com/martin-kronsteiner/tuya-local)
enthalten. Für eine Neuinstallation lässt sich dieser Fork als Integration
aus dem Marketplace installieren. Die Dashboard-Karte bleibt eine eigene
Marketplace-Installation.

## Mitwirken

Bitte keine Home-Assistant-Tokens, Webhook-Adressen, Tuya-Schlüssel,
MQTT-Zugangsdaten oder unbearbeitete Geräteexporte in Issues oder Commits
veröffentlichen. Der Quellcode steht unter [GPL-3.0](LICENSE).
