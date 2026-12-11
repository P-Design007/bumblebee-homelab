# Bumblebee

Lokaler Chat mit kleinen Sprachmodellen (GGUF, bis 3B) auf dem iPhone. Das Modell läuft per WebAssembly (wllama 4) in Safari. a-Shell liefert die Seite und die Dateien.

## Start

In a-Shell, im Projektordner (`cd ~/Documents/BumblebeeInbox`):

```
python3 bb.py
```

`bb.py` startet zuerst den Server auf `http://127.0.0.1:31416`, macht einen Selbsttest und lädt danach fehlende wllama-Dateien nach (`web/esm`). Warte auf die Zeile "BEREIT" im Log, öffne dann die Adresse in Safari. Optionen: `--open` öffnet Safari selbst, `--keep` spielt einen stillen Ton, damit a-Shell im Hintergrund weiterläuft (ungetestet).

Der Service Worker legt die Seite beim ersten Besuch im Cache ab. Danach öffnet sich der Chat auch, wenn a-Shell angehalten ist. Dateien auf dem Server und lokale Modelldateien brauchen den Server.

## Bedienung

- **MIC (unten links):** Sprachmemo aufnehmen, nochmal tippen = Stopp. Das Memo liegt zuerst auf dem iPhone (IndexedDB) und wird zum Server übertragen, sobald er erreichbar ist.
- **DIKTAT:** Sprache zu Text mit der Spracherkennung von Safari, sendet nach der Pause.
- **GESPRÄCH:** Diktat, Antwort vorlesen, wieder zuhören.
- **MODELL:** Liste mit Modellen, ein Tipp lädt es. Es gibt keine Größensperre. Nach einem Absturz wird das Modell markiert und lädt mit kleinerem Kontext.
- **MEMOS:** alle gespeicherten Memos mit Player, TEXT (Whisper, experimentell), AN CHAT, TEILEN, LÖSCHEN.
- **MEHR:** Ton, GPU, Dateien, Gedächtnis, Export, Diagnose, Verlauf leeren, Absturz-Sperre löschen, Cache zurücksetzen.

## Dateien

- `bb.py`: Start, Selbsttest, wllama-Nachlader, Patches, App-Symbole. `bumblebee_lab.py`: Server. `bb_check.py`: Diagnosebericht.
- `web/lokal.html`: Startseite (Chat, Werkzeuge, Memos, Modellwahl).
- `web/theme.js`: Oberfläche im Cybertron-Stil (Roboter-Avatar, abgedunkelter Roboter im Hintergrund, Tastensymbole). Abschalten: `localStorage bl_theme = 0`.
- `web/transform.js`: 30-fps-Canvas-Animation, Coupé fährt ein und verwandelt sich in einen Roboter beim Öffnen und wenn ein Modell bereit ist. Abschalten: `localStorage bl_fx = 0`. `BBFX.debugAt(t)` zeichnet ein einzelnes Bild.
- `web/memguard.js`: RAM-Autopilot (Kontext, Batch, Threads nach Speicher).
- `web/bbimport.js`: lädt wllama in Stufen, bricht hängende Server-Aufrufe ab, lädt `theme.js` und `transform.js`.
- `web/sw.js`: Service Worker, zuerst Cache, dann Netz.
- `web/lab.html` und weitere ältere Dateien in `web/`: frühere Oberfläche, bleibt erreichbar.
- `ios/`: native App mit Metal (ungetestet).

## Grenzen

- Safari beendet Tabs bei zu hohem Speicherverbrauch. 3B-Modelle brauchen etwa 1,9 GB plus Kontext.
- a-Shell kann im Hintergrund angehalten werden. Safari kann außerdem Website-Daten löschen, wenn der Speicher knapp wird.
- Die Spracherkennung hängt an Safari und iOS. Ein Memo wird erst durch TEXT zu Text.
