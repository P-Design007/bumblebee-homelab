# Bumblebee

Lokaler Chat mit kleinen Sprachmodellen (GGUF, bis 3B) auf dem iPhone. Das Modell läuft per WebAssembly (wllama 4) in Safari. a-Shell liefert die Seite und die Dateien.

## Installieren und aktualisieren

In a-Shell, im Projektordner (`cd ~/Documents/BumblebeeInbox`):

```
python3 -c "import urllib.request as u;d=u.urlopen('https://raw.githubusercontent.com/P-Design007/bumblebee-homelab/clean-chat/bb.py?x=1',timeout=30).read();open('bb.py','wb').write(d);print('bb.py',len(d),'Bytes')"
python3 bb.py --update
```

`--update` lädt alle Dateien von GitHub und zeigt pro Datei NEU, gleich oder FEHLER. Danach startet der Server. Warte auf die Zeile "BEREIT" im Log und öffne `http://127.0.0.1:31416/reset` in Safari. Die Seite löscht den alten Cache einmal und lädt neu. Bei späteren Updates erkennt die Seite die neue Version selbst (Build-Nummer unter `/api/build`).

Normaler Start danach: `python3 bb.py`. Optionen: `--open` öffnet Safari selbst, `--keep` spielt einen stillen Ton (ungetestet).

`bb.py` startet zuerst den Server, macht einen Selbsttest und lädt danach fehlende Dateien nach: wllama (`web/esm`) und die Safari-Variante `@wllama/wllama-compat` (`web/esm/compat/wasm`). Safari braucht die Compat-Variante laut wllama-Dokumentation. Fehlt sie lokal, holt wllama sie aus dem Netz.

## Bedienung

- **MIC (unten links):** Sprachmemo aufnehmen, nochmal tippen = Stopp. Das Memo liegt zuerst auf dem iPhone (IndexedDB) und geht zum Server, sobald er erreichbar ist.
- **Senden-Taste:** wird während einer Antwort rot und bricht sie ab.
- **DIKTAT:** Sprache zu Text mit der Spracherkennung von Safari, sendet nach der Pause.
- **GESPRÄCH:** Diktat, Antwort vorlesen, wieder zuhören.
- **MODELL:** Liste mit Modellen, ein Tipp lädt es. Keine Größensperre. Nach einem Absturz wird das Modell markiert und lädt mit kleinerem Kontext.
- **MEMOS:** gespeicherte Memos mit Player, TEXT (Whisper, experimentell), AN CHAT, TEILEN, LÖSCHEN.
- **MEHR:** Ton, GPU, Dateien, Gedächtnis, Export, Diagnose, Verlauf leeren, Absturz-Sperre löschen, Cache zurücksetzen.

## Dateien

- `bb.py`: Start, Update, Selbsttest, Nachlader, Patches, App-Symbole. `bumblebee_lab.py`: Server. `bb_check.py`: Diagnosebericht.
- `web/lokal.html`: Startseite (Chat, Werkzeuge, Memos, Modellwahl).
- `web/theme.js`: Oberfläche im Cybertron-Stil. Abschalten: `localStorage bl_theme = 0`.
- `web/transform.js`: 30-fps-Animation beim Öffnen und wenn ein Modell bereit ist. Abschalten: `localStorage bl_fx = 0`.
- `web/memguard.js`: RAM-Autopilot. `web/bbimport.js`: lädt wllama, `theme.js` und `transform.js`. `web/sw.js`: Service Worker.
- `web/sprache.js`, `web/lab.html` und weitere ältere Dateien in `web/`: frühere Versionen, werden von der Startseite nicht gebraucht.
- `ios/`: native App mit Metal (ungetestet).

## Grenzen

- Safari beendet Tabs bei zu hohem Speicherverbrauch. 3B-Modelle brauchen etwa 1,9 GB plus Kontext.
- a-Shell kann im Hintergrund angehalten werden. Der Chat läuft dann aus dem Cache weiter, Dateien auf dem Server und lokale Modelldateien brauchen den Server.
- Die Spracherkennung hängt an Safari und iOS. Ein Memo wird erst durch TEXT zu Text.
