# EYOCEAN-Schreibtischlampe (RF)

Die getestete Leuchte wird über Broadlink RM4 Pro mit sechs RF-Befehlen bedient. Sie meldet keinen tatsächlichen Lampenzustand zurück.

## Einrichtung

1. Broadlink in Home Assistant einrichten und die Remote-Entität feststellen.
2. Die [Skriptvorlage](home-assistant/scripts.yaml) in die vorhandene Skriptkonfiguration integrieren (nicht die gesamte Datei überschreiben). `remote.example_rf` durch die eigene Remote-Entität ersetzen.
3. Die sechs Befehle mit der Originalfernbedienung anlernen, sofern noch keine passenden Codes vorhanden sind. Vor einer Migration vorhandene Broadlink-Storage-Dateien sichern; bereits angelernte Befehle nicht überschreiben.
4. Das bestehende HomeAssistantDevices-Dashboard-Paket aktualisieren oder installieren, den Browser neu laden und die [Kartenvorlage](home-assistant/desk_light_card.yaml) hinzufügen. Die sechs Skripte können auch im visuellen Editor ausgewählt werden.

Die Karte zeigt sechs zustandslose Impulstaster. Helligkeit verwendet in der Vorlage die getestete Haltezeit von einer Sekunde. Die Einstellungen sind standardmäßig geschlossen. Es sind keine Zustandshelfer erforderlich. Die vorübergehende Sperre während des HA-Service-Aufrufs ist keine Bestätigung der Lampenreaktion.

## Migration

Die angelernten Codes gehören zur jeweiligen Broadlink-Installation. Original-Storage-Dateien und gerätespezifische Identifikatoren bleiben lokal; sie werden nicht in diesem öffentlichen Repository abgelegt. Das Anlern-Skript ist nur für die erstmalige Einrichtung oder bewusstes Neuanlernen vorgesehen.
