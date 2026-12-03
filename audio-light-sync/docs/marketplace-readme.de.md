# Audio Light Sync

Audio Light Sync lässt eine farbfähige Home-Assistant-Leuchte auf den Bass der
Wiedergabe eines Windows-PCs reagieren. Zwischen Impulsen leuchtet sie in einer
Ruhefarbe, bei einem Bassimpuls in einer zweiten Farbe. Standardmäßig sind das
Blau mit 10 % und Rot mit 100 % Helligkeit. Die Schwellwerte und beide Farben
lassen sich am Gerät in Home Assistant einstellen. Audiodaten verlassen den PC
nicht; er sendet nur `pulse` oder `rest` an einen lokalen HA-Webhook.

## Voraussetzungen

- Home Assistant 2026.11 oder neuer mit Marketplace; der PC und HA müssen sich
  im lokalen Netzwerk erreichen können.
- Die zu steuernde Leuchte ist in HA bereits als `light.*` vorhanden und
  unterstützt Farben und Helligkeit. Bei einer Leuchte mit getrenntem Hauptlicht
  und Farbring den **Ring** wählen. Andere Musik-/Effektmodi der Leuchte vorher
  ausschalten, damit sie HA-Farbbefehle annimmt.
- Windows-PC mit Audioausgabe über WASAPI. Das Windows-Programm wird separat
  über das [Windows-Setup](https://github.com/martin-kronsteiner/HomeAssistantDevices/releases/download/audio-light-sync-windows-v0.1.8/AudioLightSync-Setup-0.1.8.exe)
  installiert.

## Home Assistant installieren

1. **Einstellungen → Marketplace → Über Link hinzufügen** öffnen,
   `https://github.com/martin-kronsteiner/AudioLightSync` eintragen und
   als **Integration** hinzufügen. Das Repository öffnen und **Installieren**
   wählen. Die Dashboard-Karte ist bereits Teil dieser Integration.
2. Beim ersten Hinzufügen unter **Einstellungen → Geräte & Dienste → Integration
   hinzufügen → Audio Light Sync** die farbfähige Ziel-Leuchte wählen.
3. Die neue **Musiksynchronisation** zunächst ausgeschaltet lassen. Unter
   **Konfigurieren** wird der geheime Kopplungspfad für den PC angezeigt.
   Für die vollständige Webhook-Adresse die interne **HTTPS-Adresse** von HA
   (die auf dem PC im Browser funktioniert) mit dem angezeigten Pfad
   verbinden: `https://<HA-Adresse>:8123` + `/api/webhook/<geheimer-Pfad>`.
   Nur den eigenen angezeigten Pfad verwenden. Die vollständige Adresse ist
   ein Geheimnis und gehört weder in Issues noch in Bildschirmfotos.

Nach Installation oder Update Home Assistant neu starten, wenn der Marketplace
dazu auffordert, und die Browserseite neu laden. Bestehende Einstellungen und
die PC-Kopplung bleiben bei einem Update erhalten.

### Dashboard-Karte

Nach dem Neustart **Karte hinzufügen → Audio Light Sync** wählen oder im
YAML-Editor einer Karte `type: custom:audio-light-sync-card` einfügen. Oben
liegt Ein/Aus, darunter lassen sich die Einstellungen aufklappen. Die
Ringfarben werden über Farbfelder ausgewählt. Titel und Zielgerät lassen sich
bei Bedarf im visuellen Karteneditor ändern. Die Karte übersetzt ihre Texte
nach der HA-Oberflächensprache (Deutsch/Englisch). Für UI-verwaltete Dashboards
wird sie von der Integration automatisch bereitgestellt.

[Anleitung zur Karte auf Deutsch](https://github.com/martin-kronsteiner/AudioLightSync/blob/main/docs/dashboard-card.de.md) ·
[English instructions](https://github.com/martin-kronsteiner/AudioLightSync/blob/main/docs/dashboard-card.en.md)

### Ziel-Leuchte später ändern

Im Menü des **Integrationseintrags** **Neu konfigurieren** wählen und eine
andere farbfähige `light.*`-Entität auswählen. Der Eintrag, seine Regler und
der Webhook bleiben erhalten; eine erneute PC-Kopplung ist nicht nötig.

## Windows installieren und koppeln

1. [AudioLightSync-Setup-0.1.8.exe herunterladen](https://github.com/martin-kronsteiner/HomeAssistantDevices/releases/download/audio-light-sync-windows-v0.1.8/AudioLightSync-Setup-0.1.8.exe)
   und starten. Für spätere Versionen steht die aktuelle Setup-Datei unter
   [Windows-Releases](https://github.com/martin-kronsteiner/HomeAssistantDevices/releases).
   Der Installer bringt die benötigten Python-Komponenten mit und erstellt
   **Audio Light Sync** sowie **Audio Light Sync deinstallieren** im Startmenü.
   „Mit Windows starten“ ist optional und lässt sich später im Infobereich
   umstellen.
2. **Audio Light Sync** im Startmenü öffnen und im Infobereich auf das Symbol
   rechtsklicken → **PC koppeln**. Die vollständige lokale HTTPS-Webhook-Adresse
   aus HA einfügen und **Koppeln** wählen. Die Option **Ältere lokale CA** nur
   bei einer älteren, auf dem PC bereits vertrauenswürdigen lokalen CA wählen.
   Es wird kein HA-Benutzer-Token benötigt.
3. Im Infobereich **Starten** wählen und in HA den Schalter
   **Musiksynchronisation** einschalten. Musik auf dem PC abspielen: Der Ring
   zeigt zwischen Bassimpulsen die Ruhefarbe und beim Impuls die Impulsfarbe.
   **Stoppen** beendet die Audioanalyse, der HA-Schalter pausiert sie, während
   das PC-Programm weiterläuft.

Das Windows-Setup wurde auf einem PC mit Infobereich, Kopplung und
Musiksynchronisation geprüft. Der Installer ist derzeit nicht digital
signiert; Windows kann deshalb „Unbekannter Herausgeber“ anzeigen.
Die Windows-App und die HA-Integration haben getrennte Versionsnummern.

## Einstellungen und Fehlerhilfe

Die Regler für Rauschgrenze, Bass-Mindestpegel, AGC, Impulsdauer, Farbton und
Helligkeit stehen auf der Geräteseite unter **Konfiguration**. Höhere
Rauschgrenze und höherer Bass-Mindestpegel vermindern Fehlauslösungen;
„Impuls ab AGC“ muss über „Ruhe unter AGC“ liegen. Der PC übernimmt Änderungen
während der Wiedergabe. Die [ausführliche Reglerhilfe](https://github.com/martin-kronsteiner/AudioLightSync/blob/main/docs/controls.de.md)
erklärt jeden Wert.

Wenn keine Lichtreaktion sichtbar ist: den PC-Status im Infobereich,
den HA-Schalter und die ausgewählte Ring-Entität prüfen. Das Windows-Programm
wartet bei ausgeschaltetem HA-Schalter auf Freigabe. Für die Kopplung muss
der PC die interne HTTPS-Adresse von HA erreichen und deren Zertifikat
akzeptieren. Bei einer Deinstallation unter Windows werden Programm,
Startmenüeinträge, Autostart und lokale Kopplung entfernt.
