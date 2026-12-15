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

- [EYOCEAN-Schreibtischlampe](devices/eyocean-desk-light/): zustandslose RF-Taster und aufklappbare Einstellungen. Die Karte wird über dieselbe Dashboard-Ressource ausgeliefert.

## Schnellstart ohne Terminal

Home Assistant **2026.11 oder neuer** mit Marketplace wird vorausgesetzt.
Die drei Teile werden getrennt installiert; **Audio Light Sync ist optional**.

1. **Leuchte einbinden:** Wenn Tuya Local noch nicht installiert ist, im
   Marketplace über **Über Link hinzufügen** den
   [Tuya-Local-Fork mit Lampenprofil](https://github.com/martin-kronsteiner/tuya-local)
   als **Integration** hinzufügen und installieren. Die Leuchte anschließend
   unter **Einstellungen → Geräte & Dienste → Tuya Local** hinzufügen und das
   Profil **Ceiling light with RGB ring** auswählen. Bei einer bestehenden
   Tuya-Local-Installation zuerst die
   [Hinweise zur vorhandenen Installation](devices/amaze-fun-ceiling-light/README.md#bereits-offiziell-installiertes-tuya-local)
   lesen; beide Varianten können nicht nebeneinander installiert werden.
2. **Lampenkarte hinzufügen:** Dieses Repository
   `https://github.com/martin-kronsteiner/HomeAssistantDevices` im Marketplace
   über **Über Link hinzufügen** als **Dashboard** hinzufügen und installieren.
   Browserseite neu laden, dann im Dashboard eine Karte vom Typ
   `custom:ceiling-light-control-card` einfügen und Hauptschalter, Weiß und
   Ring auswählen. Die [Lampen-Anleitung](devices/amaze-fun-ceiling-light/README.md)
   zeigt die genaue Reihenfolge und eine Karten-Vorlage. `card-mod` und
   `expander-card` sind nicht erforderlich.
3. **Musikring optional:** Das separate
   [AudioLightSync-Repository](https://github.com/martin-kronsteiner/AudioLightSync)
   als **Integration** installieren, den Ring als Ziel wählen und danach die
   Windows-App installieren und koppeln. Die
   [Schritt-für-Schritt-Anleitung](audio-light-sync/docs/marketplace-readme.de.md)
   enthält Download, Kopplung und erste Funktionsprüfung.

Die Gerätedateien, Quelltexte und Entwicklerwerkzeuge liegen in diesem
Repository; für den normalen Installationsweg werden sie nicht einzeln
kopiert oder gebaut.

## Mitwirken

Bitte keine Home-Assistant-Tokens, Webhook-Adressen, Tuya-Schlüssel,
MQTT-Zugangsdaten oder unbearbeitete Geräteexporte in Issues oder Commits
veröffentlichen. Der Quellcode steht unter [GPL-3.0](LICENSE).
