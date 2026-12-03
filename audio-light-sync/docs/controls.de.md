# Audio Light Sync: Bedienung

Der Windows-PC analysiert nur sein eigenes Wiedergabe-Audio. Er übermittelt
`Impuls` oder `Ruhe` an Home Assistant, keine Audioaufnahme. Home Assistant
stellt die Farben und Helligkeiten des gewählten Lichts ein.

## Ein- und Ausschalten

- **Windows-Infobereich → Starten/Stoppen:** startet oder beendet die
  Audioanalyse auf dem PC. „Mit Windows starten“ öffnet die Steuerung nach der
  Anmeldung und startet die Analyse.
- **Musiksynchronisation in HA:** erlaubt dem laufenden PC-Programm, auf Musik
  zu reagieren. Ist der Schalter aus, wartet das Programm und der Ring bleibt
  in der Ruhefarbe.

## Bass-Erkennung

| Einstellung | Wirkung |
| --- | --- |
| Rauschgrenze | Bassaktivität darunter wird als Stille behandelt. Höher einstellen, wenn der Ring ohne Musik reagiert. |
| Bass-Mindestpegel | Mindestaktivität über dem laufenden Bass-Grundpegel. Höher einstellen, wenn Nebengeräusche Pulse auslösen. |
| Impuls ab AGC | Basspegel relativ zum laufenden Referenzpegel, ab dem ein Impuls beginnt. Höher bedeutet weniger Impulse. |
| Ruhe unter AGC | Relativer Pegel, unter dem der Impuls endet. Muss kleiner sein als „Impuls ab AGC“. |
| AGC-Abklingzeit | Wie langsam sich der Referenzpegel nach einem lauten Bass verringert. |
| Impuls-Mindestdauer | Wie lange ein Impuls mindestens gehalten wird. |

Der PC gleicht unterschiedliche Wiedergabepegel anhand des aufgenommenen
Signals aus und zieht den laufenden Bass-Grundpegel ab. Das funktioniert ohne
Geräteprofil; die Windows-Lautstärke muss nicht auf einen festen Wert gestellt
werden. Rauschgrenze und Bass-Mindestpegel beziehen sich in Promille auf das
so normierte Signal. Die beiden AGC-Schwellen sind Prozentwerte des gleitenden
Referenzpegels. Bei Stummschaltung oder wenn die Quelle im Rauschen untergeht,
lassen sich keine Impulse erkennen. Ungültige Kombinationen werden abgewiesen.

## Licht

**Ruhe-Farbton/-Helligkeit** gelten zwischen Impulsen,
**Impuls-Farbton/-Helligkeit** beim Bass. Als gut sichtbarer Ausgangspunkt
dienen Blau mit 10 % in Ruhe und Rot mit 100 % beim Impuls. Die endgültige
Wirkung hängt von der Leuchte und der Musik ab.
