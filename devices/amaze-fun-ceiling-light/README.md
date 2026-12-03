# Amaze Fun Ceiling Light mit Farbring

Diese Leuchte wird durch [Tuya Local](https://github.com/make-all/tuya-local)
mit zwei Licht-Entitäten eingebunden: weißes Hauptlicht und farbiger Ring.
Der gemeinsame Hauptschalter ist eine Home-Assistant-Lichtgruppe aus beiden.
Das hier veröffentlichte
[Geräteprofil](tuya-local/amaze_fun_ceiling_light.yaml)
ordnet die Tuya-Datenpunkte zu. Die [Dashboard-Karte](home-assistant/ceiling_light_card.yaml)
steuert beide Entitäten. Für den gemeinsamen Kartenrahmen und den kühlen
Farbverlauf kann optional
[`card-mod`](https://github.com/thomasloven/lovelace-card-mod) verwendet werden.
Das Profil wurde mit einem Gerät mit der Produkt-ID
`ol4me2arva8zpjuc` und Tuya Local 2026.11.2 verwendet. Andere
Firmware- und Produktvarianten sind noch nicht geprüft.

## Tuya Local und Geräteprofil installieren

1. [Tuya Local](https://github.com/make-all/tuya-local) im Home-Assistant-
   Marketplace installieren. Wenn die Integration bereits läuft, diesen
   Schritt überspringen.
2. Die Datei [`amaze_fun_ceiling_light.yaml`](tuya-local/amaze_fun_ceiling_light.yaml)
   in Home Assistant unter
   `/config/custom_components/tuya_local/devices/amaze_fun_ceiling_light.yaml`
   ablegen. Ein eventuell vorhandenes gleichnamiges Profil vorher vergleichen
   und sichern. **Nur diese YAML-Datei** kopieren, keine Geräte-Diagnose oder
   Konfiguration mit lokalen Schlüsseln.
3. Home Assistant neu starten. Unter **Einstellungen → Geräte & Dienste →
   Tuya Local → Gerät hinzufügen** die Leuchte einrichten. Tuya Local fragt
   dabei nach den zum eigenen Gerät gehörenden Verbindungsdaten; diese gehören
   ausschließlich in die private HA-Konfiguration. Im zweiten Schritt das
   Geräteprofil **Ceiling light with RGB ring** auswählen, falls es nicht
   automatisch erkannt wird. Eine bereits eingerichtete Leuchte nicht ein
   zweites Mal hinzufügen.
4. Prüfen, ob in HA zwei `light.*`-Entitäten vorhanden sind: **White**
   schaltet das Hauptlicht, **Ring** steuert den Farbring. Die Teillichter
   nutzen die Tuya-Datenpunkte 107 und 108.
   Bei unserem Gerät hießen die Licht-Entitäten
   `light.homeoffice_ceiling_light_white` und
   `light.homeoffice_ceiling_light_ring`; die Namen können anders lauten.
   Ein älterer Profilstand enthielt zusätzlich einen nicht als gemeinsamer
   Schalter bestätigten `switch.*`-Eintrag für Datenpunkt 20. Dieser wird
   für die Karte nicht verwendet. Bei einer bestehenden Installation muss
   das Geräteprofil für die neue Karte nicht erneut kopiert werden.

Tuya Local bezieht Geräteprofile aus seinem eigenen `devices`-Verzeichnis.
Dieses Sammel-Repository lässt sich daher **nicht** als zusätzlicher
Tuya-Local-Gerätekatalog im Marketplace installieren. Nach einem Update von
Tuya Local prüfen, ob die manuell kopierte Datei noch vorhanden ist; falls
nötig erneut kopieren. Für eine dauerhafte Aufnahme gehört das Profil als
[Beitrag zu Tuya Local](https://github.com/make-all/tuya-local#contributing)
in dessen Geräteverzeichnis. Dort wird nur das Geräteprofil benötigt, nicht
unsere Dashboard-Karte. Das Projekt verlangt für neue Geräte auch die lokalen
DP-Daten zur Prüfung; Diagnoseexporte vorher um Schlüssel, Geräte-ID und
Netzwerkdaten bereinigen.

## Dashboard-Karte hinzufügen

Zuerst unter **Einstellungen → Geräte & Dienste → Helfer → Helfer erstellen →
Gruppe → Lichtgruppe** eine Gruppe **Deckenleuchte gesamt** anlegen. Als
Mitglieder die beiden Tuya-Local-Entitäten **White** und **Ring** wählen;
**Mitglieder ausblenden** deaktiviert lassen, damit beide einzeln bedienbar
bleiben. Die Option **Alle Entitäten** deaktiviert lassen: Der Hauptschalter
zeigt dann „an“, sobald mindestens eines der beiden Lichter an ist. Beim
Schalten der Gruppe werden beide gemeinsam ein- oder ausgeschaltet. Die
zugewiesene `light.*`-ID der Gruppe notieren.

Für den gemeinsamen Rahmen und den kühlen Farbverlauf kann optional
`card-mod` im Marketplace installiert werden. Die Schalter und Regler
funktionieren auch ohne diese optische Ergänzung.

Unter **Dashboard bearbeiten → Karte hinzufügen → Manuell** den Inhalt von
[`ceiling_light_card.yaml`](home-assistant/ceiling_light_card.yaml) einfügen.
Vor dem Speichern `light.ceiling_light_all` durch die tatsächliche ID der
Lichtgruppe ersetzen. Weiß und Ring enthalten bereits die HomeOffice-IDs
`light.homeoffice_ceiling_light_white` und
`light.homeoffice_ceiling_light_ring`; in einer anderen HA-Installation
werden diese beiden Entitäten im visuellen Editor ausgewählt.
**Oben keine der beiden einzelnen Lichter auswählen**;
sonst steuert der Hauptschalter nur Weiß oder nur Ring. Die Karte enthält den gemeinsamen Hauptschalter,
Schalter und Helligkeit für beide Teillichter, Farbtemperatur für das weiße
Licht sowie Farbauswahl für den Ring. **Weiß und Ring werden jeweils nur
einmal als Entität gewählt:** Jede Bereichskachel enthält vier Funktionen.
Der Hauptschalter ist die dritte Entität (Lichtgruppe). Ein gemeinsamer
Rahmen umfasst alle drei Bereiche; die inneren Kacheln sind transparent.
Die Vorlage verwendet eine native `vertical-stack`-Karte, damit der visuelle
Editor für die Karten und ihre Entitätsauswahl zur Verfügung steht.
Die Darstellung ist damit kompakter als vier getrennte Kacheln pro Bereich.
Die Farbtemperatur wird über das
HA-Attribut `color_temp_kelvin` als Zahl unter der Bezeichnung
**Farbtemperatur (K)** angezeigt. Das SI-Einheitenzeichen ist `K` ohne
Gradzeichen.
Farb-Favoriten werden in Home Assistant im Detaildialog des jeweiligen Lichts
eingestellt. Der Verlauf verändert nur die Anzeige, nicht den Kelvin-Bereich
oder die Farbbefehle an die Leuchte.

Der Ring nimmt lokale Farbbefehle im **Colour-Modus** an. Im Musikmodus der
Smart-Life-App kann die Leuchte ihre Farbe selbst vorgeben; für lokale
Ringsteuerung diesen Modus vorher verlassen. Die optionale
[Audio-Light-Sync-Integration](../../audio-light-sync/) nutzt die Ring-Entität
und wird separat installiert.

Die älteren Dateien
[`homeoffice_ring_pulse_helpers.yaml`](home-assistant/homeoffice_ring_pulse_helpers.yaml)
und [`homeoffice_ring_pulse_card.yaml`](home-assistant/homeoffice_ring_pulse_card.yaml)
sind ein standortgebundener Prototyp der Audio-Steuerung. Für die Installation
dieser Leuchte und der neuen Karte werden sie nicht benötigt.
