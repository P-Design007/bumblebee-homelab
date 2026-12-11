# Bumblebee nativ (iOS, Metal + mmap)

Nativer Chat auf Basis von `tattn/LocalLLMClient` (llama.cpp mit Metal, GGUF per mmap).
Die Web-Oberfläche im Hauptordner bleibt unverändert.

## Einfachster kostenloser Weg

Du brauchst keinen Mac, kein Entwicklerkonto und kein neues Konto. Deine normale Apple-ID reicht.

1. GitHub baut die App automatisch (Actions, Workflow "iOS IPA (unsigniert)") und legt sie im Release `ios-latest` ab.
2. Installiere SideStore (Open Source, AGPL-3.0) nach der Anleitung auf docs.sidestore.io.
   Die Einrichtung braucht eine Pairing-Datei. Laut SideStore-Anleitung entsteht sie mit dem Tool iloader auf einem Computer.
   Eine Blog-Quelle beschreibt eine Variante nur mit iPhone ("Side Installer"). Diese habe ich nicht geprüft.
3. In SideStore unter Quellen diese Adresse hinzufügen:
   `https://github.com/P-Design007/bumblebee-homelab/releases/download/ios-latest/source.json`
   Danach erscheint Bumblebee dort mit "Installieren" und Updates.
   Alternativ die IPA aus dem Release herunterladen und in SideStore über "+" öffnen.
4. SideStore erneuert die Signatur alle 7 Tage (LocalDevVPN muss verbunden sein).

Grenzen einer kostenlosen Apple-ID: 7 Tage pro Signatur, höchstens 3 Apps gleichzeitig, 10 App-IDs pro Woche.

## Was nicht geht

- TestFlight: braucht das bezahlte Apple-Developer-Programm.
- TrollStore: funktioniert nur bis iOS 17.0.
- Berechtigung `increased-memory-limit`: SideStore verliert sie mit kostenloser Apple-ID teils (Issue SideStore #1616), AltStore 2.3 behält sie.
  Die App läuft auch ohne, die Anzeige "frei" zeigt, was tatsächlich verfügbar ist.

## Funktionen

- Modellauswahl mit Hugging-Face-GGUF (Llama 3.2 1B, Qwen2.5 Coder 1.5B, SmolLM2 1.7B, Llama 3.2 3B, Phi-4 mini) und Feld für eigene Repos.
- Echte Speicheranzeige: belegt (phys_footprint) und frei (os_proc_available_memory).
- Kontextgröße wird aus dem freien Speicher geplant (512 bis 8192).
- Zwei Threads (Performance-Kerne des A15), Bildschirm bleibt beim Laden und Generieren an.
- Systemprompt auf Deutsch.

Stand: nicht kompiliert und nicht auf einem Gerät getestet.
