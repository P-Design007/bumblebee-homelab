# Bumblebee

Lokaler Chat im Safari, ohne Server und ohne a-Shell. Das Modell läuft per WebAssembly (wllama) auf dem Gerät.

## Nutzung

1. In den Repo-Einstellungen unter Pages den Branch wählen (Ordner `/ (root)`).
2. Die Pages-Adresse in Safari öffnen und über Teilen zum Home-Bildschirm hinzufügen.
3. MODELL LADEN tippen. Der erste Download ist einmalig, danach liegt das Modell im Browser-Speicher.

## Funktionen

- Kontext-Verwaltung: ältere Nachrichten werden nach Token-Zahl abgeschnitten, KOMPRIMIEREN fasst sie zusammen.
- Dateien und Gedächtnis liegen in IndexedDB. Das Modell schlägt Speichern vor, du bestätigst per Tipp.
- Absturzschutz: wurde Safari beim Laden beendet, halbiert sich der Kontext.
