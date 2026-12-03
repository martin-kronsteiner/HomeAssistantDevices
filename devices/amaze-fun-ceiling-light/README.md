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

Für eine **Neuinstallation ohne Dateikopieren** im Home-Assistant-Marketplace
unter **Aus Link hinzufügen** den öffentlichen
[Tuya-Local-Fork mit Geräteprofil](https://github.com/martin-kronsteiner/tuya-local)
als **Integration** eintragen und installieren. Der Fork enthält das Profil
bereits im Integrationsordner. Da der Fork keine GitHub-Releases hat, verwendet
der Marketplace dessen Hauptzweig. Das ist eine eigene Variante von Tuya Local:
Aktualisierungen des Originals erscheinen im Fork erst nach dessen Abgleich.

1. Home Assistant nach der Installation der Integration neu starten, falls
   der Marketplace dies verlangt. Unter **Einstellungen → Geräte & Dienste →
   Tuya Local → Gerät hinzufügen** die Leuchte einrichten. Tuya Local fragt
   dabei nach den zum eigenen Gerät gehörenden Verbindungsdaten; diese gehören
   ausschließlich in die private HA-Konfiguration. Im zweiten Schritt das
   Geräteprofil **Ceiling light with RGB ring** auswählen, falls es nicht
   automatisch erkannt wird. Eine bereits eingerichtete Leuchte nicht ein
   zweites Mal hinzufügen.
2. Prüfen, ob in HA ein `switch.*`-Eintrag **Main power** und zwei
   `light.*`-Entitäten vorhanden sind: **White** schaltet das weiße Licht,
   **Ring** steuert den Farbring. Der gemeinsame Schalter verwendet DP20.
   Bei unserem Gerät hießen die Licht-Entitäten
   `light.homeoffice_ceiling_light_white` und
   `light.homeoffice_ceiling_light_ring`; die Namen können anders lauten.
   Die tatsächlichen IDs im Entitätenverzeichnis nachsehen.

**Bereits offiziell installiertes Tuya Local:** Beide Marketplace-Repositories
verwenden denselben Integrationsnamen `tuya_local` und können nicht gleichzeitig
installiert werden. Eine bestehende Installation daher nicht für diesen
Installationsweg einfach überschreiben. Das bestätigte Profil kann vorläufig
als [einzelne YAML-Datei](tuya-local/amaze_fun_ceiling_light.yaml) unter
`/config/custom_components/tuya_local/devices/` abgelegt werden. Eine solche
Datei kann bei Updates der offiziellen Integration verschwinden. Vor einem
Wechsel zum Fork HA-Backup erstellen und die Auswirkungen auf bestehende
Tuya-Local-Geräte prüfen. Der [Beitragszweig](https://github.com/martin-kronsteiner/tuya-local/tree/add-amaze-fun-ceiling-light)
ist vorbereitet; das Upstream-Repository beschränkt derzeit neue Pull Requests
auf Mitarbeitende. Für eine spätere Aufnahme in das Original werden nur das
Geräteprofil und bereinigte lokale DP-Daten benötigt, nicht die Dashboard-Karte.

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
