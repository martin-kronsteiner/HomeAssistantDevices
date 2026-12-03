# Amaze Fun Ceiling Light mit Farbring

Diese Leuchte wird durch [Tuya Local](https://github.com/make-all/tuya-local)
mit einem gemeinsamen Schalter und zwei Licht-Entitäten eingebunden: weißes
Hauptlicht und farbiger Ring. Der gemeinsame Schalter verwendet Tuya-Datenpunkt
20 (`switch_led`), die beiden Teillichter die Datenpunkte 107 und 108.
Das hier veröffentlichte
[Geräteprofil](tuya-local/amaze_fun_ceiling_light.yaml)
ordnet die Tuya-Datenpunkte zu. Die eigenständige
[Dashboard-Karte](../../dist/ceiling-light-control-card.js)
steuert die drei Entitäten. Sie enthält Aufklapper, Regler und Presets selbst;
`card-mod` und `expander-card` werden nicht benötigt.
Das Profil wurde mit einem Gerät mit der Produkt-ID
`ol4me2arva8zpjuc` und Tuya Local 2026.11.2 verwendet. Andere
Firmware- und Produktvarianten sind noch nicht geprüft.

## Tuya Local und Geräteprofil installieren

Das Profil ist im [Beitragszweig für Tuya Local](https://github.com/martin-kronsteiner/tuya-local/tree/add-amaze-fun-ceiling-light/custom_components/tuya_local/devices)
vorbereitet. Erst **nach Aufnahme durch Tuya Local und einem entsprechenden
Update** entfällt das manuelle Einspielen des Profils. Bis dahin gilt Schritt 2
als Übergang für diese Produkt-ID.

1. [Tuya Local](https://github.com/make-all/tuya-local) im Home-Assistant-
   Marketplace installieren. Wenn die Integration bereits läuft, diesen
   Schritt überspringen.
2. Bis zur Aufnahme in ein Tuya-Local-Update: Die Datei
   [`amaze_fun_ceiling_light.yaml`](tuya-local/amaze_fun_ceiling_light.yaml)
   in Home Assistant unter
   `/config/custom_components/tuya_local/devices/amaze_fun_ceiling_light.yaml`
   ablegen. Nach einem Tuya-Local-Update mit dem Profil diesen Schritt
   überspringen. Ein eventuell vorhandenes gleichnamiges Profil vorher
   vergleichen und sichern. **Nur diese YAML-Datei** kopieren, keine Geräte-Diagnose oder
   Konfiguration mit lokalen Schlüsseln.
3. Home Assistant neu starten. Unter **Einstellungen → Geräte & Dienste →
   Tuya Local → Gerät hinzufügen** die Leuchte einrichten. Tuya Local fragt
   dabei nach den zum eigenen Gerät gehörenden Verbindungsdaten; diese gehören
   ausschließlich in die private HA-Konfiguration. Im zweiten Schritt das
   Geräteprofil **Ceiling light with RGB ring** auswählen, falls es nicht
   automatisch erkannt wird. Eine bereits eingerichtete Leuchte nicht ein
   zweites Mal hinzufügen.
4. Prüfen, ob in HA ein `switch.*`-Eintrag **Main power** und zwei
   `light.*`-Entitäten vorhanden sind: **White** schaltet das weiße Licht,
   **Ring** steuert den Farbring. Der gemeinsame Schalter verwendet DP20.
   Bei unserem Gerät hießen die Licht-Entitäten
   `light.homeoffice_ceiling_light_white` und
   `light.homeoffice_ceiling_light_ring`; die Namen können anders lauten.
   Bei einer bestehenden Installation mit einem älteren Profilstand das
   Geräteprofil aktualisieren und Tuya Local beziehungsweise Home Assistant
   neu starten, damit die Schalter-Entität angelegt wird. Die tatsächliche
   `switch.*`-ID im Entitätenverzeichnis nachsehen.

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

Die [eigenständige Karte](../../dist/ceiling-light-control-card.js) liegt im
`dist`-Ordner dieses öffentlichen Repositorys. `hacs.json` im
Repository-Stamm macht es als Dashboard-Plugin installierbar. In Home
Assistant unter **Einstellungen → Marketplace → Aus Link hinzufügen**
`https://github.com/martin-kronsteiner/HomeAssistantDevices` eingeben,
bei Bedarf als Typ **Dashboard** wählen und das Repository hinzufügen.
Bei der Installation als Version ausdrücklich **`main`** wählen: Die derzeit
neueste GitHub-Release dieses Sammel-Repositorys ist ein älterer Windows-
Installer und enthält die Karte noch nicht. Danach den Browser neu laden.
Der Marketplace registriert die JavaScript-Ressource selbst; keine JS-Datei
nach `/config/www` kopieren und keine Ressource von Hand anlegen. Bei einer
vorhandenen Testinstallation die selbst angelegte Ressource
`/local/ceiling-light-control-card.js` entfernen, bevor beide Varianten
parallel geladen werden. Die Auswahl `main` ist eine Übergangslösung, solange
die Windows-Releases die Karte nicht als Asset mit ausliefern.

Unter **Dashboard bearbeiten → Karte hinzufügen → Manuell** den Inhalt von
[`ceiling_light_card.yaml`](home-assistant/ceiling_light_card.yaml) einfügen.
Im visuellen Editor können der DP20-Hauptschalter und die beiden Licht-Entitäten
danach separat ausgewählt werden. Die Vorlage enthält die bestätigten
HomeOffice-IDs. Die Karten-Komponente ist nicht an Tuya Local gebunden: Sie
kann für jede Leuchte mit einem gemeinsamen `switch` sowie einem Weiß- und
einem RGB-`light` durch Auswahl der drei Entitäten erneut verwendet werden.
Andere Installationen verwenden ihre eigenen Entitäts-IDs.
Geschlossen zeigt die Karte fünf Zeilen: **Hauptschalter**, **Weiß**,
**Einstellungen**, **Ring**, **Einstellungen**. Der Hauptschalter
schaltet die ganze Leuchte; die anderen Schalter bedienen die beiden Zonen.
Im Weiß-Aufklapper stehen Farbtemperatur, Helligkeit und fünf Kelvin-Presets
(2700, 3600, 4500, 5500, 6500 K). Im Ring-Aufklapper stehen Farbe,
Sättigung, Helligkeit und acht kräftige Farben in einer Reihe. Die beiden
Aufklapper starten geschlossen. Die Karte verwendet nur Home Assistants
Licht- und Schalterdienste; Audio Light Sync ist nicht erforderlich.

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
