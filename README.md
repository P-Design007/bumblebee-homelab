# Bumblebee

Lokaler Chat mit kleinen Sprachmodellen (GGUF) auf dem iPhone. Das Modell läuft per WebAssembly (wllama) in Safari.

## Zwei Betriebsarten

1. **Mit Server (a-Shell):** `python3 bb.py` startet den Server auf Port 31416. Er liefert die Seite mit den nötigen Headern (mehrere Threads), lokale `.gguf`-Dateien, echte Dateien unter `HomeLab/`, Werkzeuge und Export. `python3 bb.py --open` öffnet danach Safari.
2. **Ohne Server (GitHub Pages):** `index.html` läuft allein im Browser. Dateien und Gedächtnis liegen in IndexedDB.

## Dateien

- `web/lokal.html`: Startseite im Servermodus. Chat, Modellwahl, Werkzeuge, Dateien, Gedächtnis, RAM-Autopilot. Läuft auch ohne Server.
- `web/lab.html`: ältere Seite, bleibt unter `/web/lab.html` erreichbar.
- `web/bbimport.js` (Quelle `web/bbimport.ts`): lädt wllama in vier Stufen und schreibt Fehlerursachen nach `HomeLab/.debug.log`.
- `web/memguard.js`: RAM-Autopilot (Kontext, Batch, Threads nach Speicher).
- `bumblebee_lab.py`: Server. `bb.py`: Start und Patches. `bb_check.py`: Diagnosebericht (`bb_report.txt`).
- `ios/`: native App mit Metal (ungetestet), Bau über GitHub Actions.

## Befehle im Chat

`/hilfe`, `/modelle`, `/modell <nr>`, `/laden`, `/ctx`, `/threads`, `/batch`, `/budget`, `/dateien`, `/cat`, `/mem`, `/export`, `/server`, `/diag`, `/reset`.

## Grenzen

- Safari beendet Tabs bei zu hohem Speicherverbrauch. Modelle ab 3B sind riskant, ein Absturzschutz sperrt das Modell danach.
- a-Shell kann im Hintergrund angehalten werden. Dann fehlen Server-Funktionen, der Chat läuft aus dem Cache weiter.
