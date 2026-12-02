# Audio Light Sync

Audio Light Sync lässt eine farbfähige Home-Assistant-Leuchte auf den Bass der
Wiedergabe eines Windows-PCs reagieren. Der PC analysiert das Wiedergabesignal
lokal und meldet nur **Impuls** oder **Ruhe** an Home Assistant. HA steuert die
gewählte Leuchte mit zwei einstellbaren Farben und Helligkeiten. Audiodaten
werden nicht übertragen; ein HA-Benutzer-Token wird am PC nicht benötigt.

Der HomeOffice-Test mit dem Ring der Amaze-Fun-Deckenleuchte ist erfolgreich.
Die manuell installierte HA-Version 0.1.2 einschließlich Logo,
Übersetzungen und Musiksynchronisation wurde am 2. Dezember 2026 geprüft.

## Bedienung

- **Infobereich auf Windows:** Starten und Stoppen der Audioanalyse,
  optionaler Start mit Windows sowie PC-Kopplung im gebündelten Programm.
- **Musiksynchronisation in HA:** erlaubt dem laufenden PC-Programm, auf Musik
  zu reagieren. Ist der Schalter aus, wartet das Programm.
- **Konfiguration auf der HA-Geräteseite:** Rauschgrenze,
  Bass-Mindestpegel, AGC-Schwellen und -Abklingzeit, Impuls-Mindestdauer,
  Ruhe- und Impulsfarbe sowie beide Helligkeiten. Blau mit 10 % und Rot mit
  100 % sind gut sichtbare Ausgangswerte.

[Die Regler im Detail](docs/controls.de.md) ·
[Technisches Protokoll](docs/protocol-v1.md)

## Dashboard-Karte

Ab HA-Integration 0.1.4 ist die Karte **Audio Light Sync** im Kartenkatalog
verfügbar. Sie hat oben Ein/Aus, darunter eine aufklappbare Zeile
**Einstellungen**. Ruhe- und Impulsfarben wählt man aus benannten Farbfeldern
statt über Farbton-Gradwerte. Die Karte verwendet die HA-Oberflächensprache
(Deutsch oder Englisch) und benötigt kein weiteres Kartenpaket.

[Karte einrichten (Deutsch)](docs/dashboard-card.de.md) ·
[Card setup (English)](docs/dashboard-card.en.md)

## Ziel-Leuchte in HA

Die Ziel-Leuchte muss bereits als `light.*` in HA eingerichtet sein und
Farbsteuerung unterstützen. Bei einer Leuchte mit getrenntem weißem Hauptlicht
und Farbring **den Ring** wählen. Andere Musik-/Effektmodi der Leuchte müssen
aus sein, damit sie HA-Farbbefehle annimmt. Ab Version 0.1.3 weist der
Einrichtungsdialog weiße bzw. nicht farbfähige Leuchten zurück. Im Menü des
Integrationseintrags kann die Ziel-Leuchte später mit **Neu konfigurieren**
gewechselt werden; PC-Kopplung und Regler bleiben erhalten.

## Installation: vorgesehener Veröffentlichungsweg

Home Assistant 2026.11 und neuer hat einen eingebauten Marketplace. Dort soll
man künftig die **öffentliche URL des Audio-Light-Sync-Installations-Repositories**
als benutzerdefiniertes Repository vom Typ *Integration* hinzufügen und
**Installieren** wählen. Anschließend unter **Geräte & Dienste → Integration
hinzufügen → Audio Light Sync** die Ziel-Leuchte wählen. Die vollständige
[Anleitung für Endnutzer](docs/marketplace-readme.de.md) ist Bestandteil des
vorbereiteten Marketplace-Pakets.

**Derzeit ist das Quell-Repository HomeAssistantDevices privat.** Der
Marketplace kann private Repositories nicht installieren. Für das später
öffentliche Installations-Repository wird aus diesem Projekt ein Paket mit
genau einer Integration in der geforderten Stammstruktur erzeugt:

```powershell
py tools/build_marketplace_repository.py --repository OWNER/INSTALLATIONSREPO
```

Das Ergebnis liegt in `dist/marketplace-repository/` mit `hacs.json`, README
und `custom_components/audio_light_sync/`. Das Sammel-Repository bleibt die
Quelle für mehrere Geräte; das einzelne Installations-Repository wird erst
zur Veröffentlichung aus diesem Stand bestückt. `--repository` setzt die
Dokumentations- und Issue-Links auf dieses öffentliche Repository. Die bestehende
[Offline-Installationsdatei](dist/audio-light-sync-ha-0.1.4-install.sh) bleibt
für Entwicklung und Wiederherstellung erhalten, ist aber nicht der geplante
Endnutzerweg.

## Windows-Installation

Ein Windows-Build erzeugt eine `AudioLightSync-Setup-<Version>.exe`. Der
Installer enthält Python, NumPy, SoundCard und das Tray-Programm; Endnutzer
müssen diese Komponenten nicht einzeln installieren. Er legt
**Audio Light Sync** und **Audio Light Sync deinstallieren** im Startmenü an.
Setup und Programmdatei tragen das Audio-Light-Sync-Logo; der Assistent
verwendet auf deutschsprachigem Windows deutsche Texte.
Autostart ist bei der Installation optional und lässt sich später im Tray
umschalten. Die Deinstallation entfernt Programm, Startmenü, Autostart und
lokale Kopplungsdaten.

Das derzeitige private Test-Setup ist nicht digital signiert. Windows kann
deshalb **„Unbekannter Herausgeber“** und eine SmartScreen-Warnung anzeigen.
Das Logo und die Publisher-Angabe in den Dateieigenschaften ersetzen keine
Code-Signing-Signatur. Vor der öffentlichen Verteilung müssen Setup und
Programm mit einer vertrauenswürdigen Herausgeberidentität signiert werden;
auch signierte neue Dateien können zunächst eine Reputationswarnung auslösen.

Nach dem Start im Infobereich **PC koppeln** wählen und die vollständige
interne HTTPS-Webhook-Adresse einfügen. Sie setzt sich aus der internen
HA-Adresse und dem Pfad zusammen, der im HA-Integrationseintrag unter
**Konfigurieren** angezeigt wird. Diese Adresse ist geheim und gehört nicht
in Screenshots, Logs oder Issues. Auf Systemen mit einer älteren lokalen CA
kann die entsprechende Option im Kopplungsfenster notwendig sein.

Das Windows-Setup wird im [GitHub-Actions-Workflow](../.github/workflows/audio-light-sync-windows.yml)
gebaut. Der erste Windows-Build erzeugte ein privates Setup-Artefakt.
Vor einer Veröffentlichung ist noch ein End-to-End-Test des erzeugten
Setups auf einem Windows-PC erforderlich. Für Entwickler mit Python gilt
bis dahin der getestete Quellweg:

```powershell
py companion/live.py --pair --legacy-ca
pyw companion/tray.pyw
```

Bei einer Standard-CA `--legacy-ca` weglassen. Der Tray kann mit **Starten**
die Analyse beginnen; zusätzlich muss in HA **Musiksynchronisation** an sein.
Eine bereits laufende ältere Tray-Instanz vor dem Test des Setups über
**Beenden** schließen.

## Projektstruktur

| Pfad | Inhalt |
| --- | --- |
| `custom_components/audio_light_sync/` | HA-Integration und Branding |
| `companion/` | Windows-Audioanalyse, Tray und Kopplungsfenster |
| `tools/build_marketplace_repository.py` | Paket für ein einzelnes Marketplace-Repository |
| `tools/Build-WindowsInstaller.ps1` | Entwickler-Build für das Windows-Setup |
| `tests/` | Isolierte Tests für Analyse, Protokoll und Pakete |

Ein Testlauf auf dem Entwicklungsrechner: `py -m unittest discover -s tests -v`.
Die Anforderungen an öffentliche Releases und die Ziel-Leuchten-Auswahl
werden vor der Veröffentlichung auf beiden Plattformen praktisch geprüft.
