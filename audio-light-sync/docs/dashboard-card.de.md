# Dashboard-Karte „Musikring“

Nach Installation von Audio Light Sync 0.1.6 und einem Neustart von Home
Assistant im gewünschten Dashboard **Karte hinzufügen → Audio Light Sync**
wählen. Im visuellen Editor können optional Titel und Musiksynchronisations-
Schalter geändert werden; bei nur einem Gerät ist keine Auswahl nötig.
Alternativ im YAML-Editor einer neuen Karte einfügen:

```yaml
type: custom:audio-light-sync-card
```

Die Karte erkennt die Entitäten der Integration automatisch. Die erste Zeile
schaltet die Musiksynchronisation über einen geteilten, zur Ruhefarbe passenden
Schalter ein oder aus. **Einstellungen** klappt die
Bassschwellen sowie Ruhe- und Impulsfarben auf. Farbige Felder wählen die
Ringfarbe; Helligkeiten bleiben unabhängig einstellbar. Die Farben haben wie
bisher volle Sättigung. Die Grad-Regler bleiben für genaue Farbwerte auf der
HA-Geräteseite verfügbar.

Die Karte spricht Deutsch oder Englisch entsprechend der HA-Oberflächensprache.
Der aufklappbare Bereich gilt nur für die gerade geöffnete Karte und ändert
keine HA-Helfer. Das JavaScript wird von der Integration ausgeliefert und in
einem normalen, über die UI verwalteten Dashboard automatisch registriert.
Bei einem Dashboard mit YAML-verwalteten **Ressourcen** ist einmalig der Eintrag
`/audio_light_sync_static/audio-light-sync-card.js?v=0.1.6` als Modul nötig.

Falls die Karte nach dem Update zunächst fehlt: Browserseite neu laden und
prüfen, ob die HA-Integration 0.1.6 läuft.
