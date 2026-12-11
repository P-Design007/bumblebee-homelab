# Bumblebee

Lokaler Chat mit kleinen Sprachmodellen (GGUF) auf dem iPhone. Das Modell läuft per WebAssembly (wllama) in Safari.

## Zwei Betriebsarten

1. **Mit Server (a-Shell):** `python3 bb.py` startet den Server auf Port 31416. Er liefert die Seite mit den nötigen Headern (mehrere Threads), lokale `.gguf`-Dateien, echte Dateien unter `HomeLab/`, Werkzeuge und Export. `python3 bb.py --open` öffnet danach Safari. `python3 bb.py --keep` spielt zusätzlich einen stillen Ton ab (a-Shell-Befehl `play`), damit a-Shell im Hintergrund weiterläuft. Das ist ungetestet.
2. **Ohne Server (GitHub Pages):** `index.html` läuft allein im Browser. Dateien und Gedächtnis liegen in IndexedDB.

## Symbole auf dem Home-Bildschirm

**Server starten (Kurzbefehl):**

1. Kurzbefehle-App öffnen, oben rechts auf das Plus tippen, dann "Aktion hinzufügen".
2. Nach "a-Shell" suchen und dessen Aktion zum Ausführen von Shell-Befehlen wählen (Titel "Execute ...").
3. Als Befehl zwei Zeilen eintragen: `cd ~/Documents/BumblebeeInbox` und `python3 bb.py --open`.
4. In der Aktion "Mehr anzeigen" öffnen und das Feld zum Öffnen des Fensters auf "yes" stellen (In App).
5. Oben den Namen "Bumblebee" eintragen, auf den blauen Kreis mit den Reglern tippen, "Zum Home-Bildschirm hinzufügen" wählen, optional das Symbol ändern, dann "Hinzufügen".

**Chat als Web-App:** In Safari die Adresse `http://127.0.0.1:31416` öffnen, Teilen, "Zum Home-Bildschirm". `bb.py` erzeugt das gelbe Sechseck-Symbol (`web/icon-180.png`, `web/icon-512.png`) und liefert das Manifest aus. Der Service Worker (`web/sw.js`) legt die Seite beim ersten Besuch im Cache ab. Danach öffnet sich der Chat auch, wenn a-Shell angehalten oder beendet ist. Dateien, Gedächtnis auf dem Server und lokale Modelldateien brauchen den Server weiterhin.

## Dateien

- `web/lokal.html`: Startseite im Servermodus. Chat, Modellwahl, Werkzeuge, Dateien, Gedächtnis, RAM-Autopilot. Läuft auch ohne Server.
- `web/lab.html`: ältere Seite, bleibt unter `/web/lab.html` erreichbar.
- `web/bbimport.js` (Quelle `web/bbimport.ts`): lädt wllama in vier Stufen, bricht hängende Server-Aufrufe nach 8 Sekunden ab und schreibt Fehlerursachen nach `HomeLab/.debug.log`.
- `web/sw.js`: Service Worker, zuerst Cache, dann Netz.
- `web/memguard.js`: RAM-Autopilot (Kontext, Batch, Threads nach Speicher).
- `bumblebee_lab.py`: Server. `bb.py`: Start, Patches, Symbole. `bb_check.py`: Diagnosebericht (`bb_report.txt`).
- `ios/`: native App mit Metal (ungetestet), Bau über GitHub Actions.

## Befehle im Chat

`/hilfe`, `/modelle`, `/modell <nr>`, `/laden`, `/ctx`, `/threads`, `/batch`, `/budget`, `/dateien`, `/cat`, `/mem`, `/export`, `/server`, `/diag`, `/reset`.

## Grenzen

- Safari beendet Tabs bei zu hohem Speicherverbrauch. Modelle ab 3B sind riskant, ein Absturzschutz sperrt das Modell danach.
- a-Shell kann im Hintergrund angehalten werden. Safari kann außerdem Website-Daten löschen, wenn der Speicher knapp wird. Dann muss der Server einmal neu starten.
