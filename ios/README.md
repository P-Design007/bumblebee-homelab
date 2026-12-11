# Bumblebee nativ (iOS, Metal + mmap)

Einfacher nativer Chat auf Basis von `tattn/LocalLLMClient` (llama.cpp mit Metal, GGUF wird per mmap geladen).
Die Web-Oberfläche im Hauptordner bleibt unverändert.

## Bauen ohne Mac

1. Auf GitHub unter Actions den Workflow "iOS IPA (unsigniert)" starten oder nach `ios/` pushen.
2. Den Artefakt-Download `Bumblebee-ipa` laden. Er enthält `Bumblebee.ipa` (unsigniert, Berechtigung `increased-memory-limit` per ldid eingetragen).
3. Die IPA mit einem Signier-Weg installieren (AltStore, SideStore, Sideloadly oder bezahltes Entwicklerkonto).
   Bekannt: AltStore 2.3 behält die Berechtigung auf einer kostenlosen Apple-ID, SideStore und Sideloadly können sie verlieren.
   In der App zeigt "frei" (os_proc_available_memory), ob die Berechtigung wirkt.

## Funktionen

- Modellauswahl mit Hugging-Face-GGUF (Llama 3.2 1B, Qwen2.5 Coder 1.5B, SmolLM2 1.7B, Llama 3.2 3B, Phi-4 mini) und freies Feld für eigene Repos.
- Echte Speicheranzeige: belegt (phys_footprint) und frei (os_proc_available_memory).
- Kontextgröße wird aus dem freien Speicher geplant (512 bis 8192).
- Zwei Threads (Performance-Kerne des A15), Bildschirm bleibt beim Laden und Generieren an.
- Systemprompt auf Deutsch.

Stand: nicht kompiliert und nicht auf einem Gerät getestet.
