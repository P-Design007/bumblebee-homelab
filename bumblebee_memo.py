"""Bumblebee Memo-Transkription: transkribieren, Datei sicher loeschen, Speicher freigeben.
Nutzung: python3 bumblebee_memo.py memo.m4a"""
import os, sys, gc, time, json

MIN_AVG_LOGPROB = -1.0
MAX_NO_SPEECH = 0.6
LANG = "de"
OUT_DIR = os.path.join(os.getcwd(), "HomeLab", "inbox")


def load_transcriber(model_path=None):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise RuntimeError("Keine Whisper-Engine installiert (faster-whisper oder whisper.cpp anbinden).")
    m = WhisperModel(model_path or "large-v3-turbo", compute_type="int8", cpu_threads=2)
    def run(path):
        segs, _ = m.transcribe(path, language=LANG, beam_size=5, temperature=0.0,
                               vad_filter=True, condition_on_previous_text=False)
        for s in segs:
            yield {"start": s.start, "end": s.end, "text": s.text.strip(),
                   "avg_logprob": s.avg_logprob, "no_speech": s.no_speech_prob}
    run.model = m
    return run


def secure_delete(path):
    if not os.path.isfile(path):
        return False
    size = os.path.getsize(path)
    try:
        with open(path, "r+b", buffering=0) as f:
            left = size
            while left > 0:
                n = min(left, 1 << 20)
                f.write(os.urandom(n)); left -= n
            f.flush(); os.fsync(f.fileno())
            f.truncate(0); f.flush(); os.fsync(f.fileno())
    except OSError:
        pass
    os.remove(path)
    return not os.path.exists(path)


def flag_uncertain(seg):
    return seg["avg_logprob"] < MIN_AVG_LOGPROB or seg["no_speech"] > MAX_NO_SPEECH


def transcribe_and_wipe(memo_path, transcriber=None, out_dir=OUT_DIR):
    if not os.path.isfile(memo_path):
        raise FileNotFoundError(memo_path)
    own = transcriber is None
    transcriber = transcriber or load_transcriber()
    segs, marks, ok = [], [], False
    try:
        for s in transcriber(memo_path):
            segs.append(s["text"])
            if flag_uncertain(s):
                marks.append("[%.0f s] %s" % (s["start"], s["text"]))
        text = " ".join(segs).strip()
        if not text:
            raise RuntimeError("Leeres Ergebnis - Memo bleibt erhalten.")
        os.makedirs(out_dir, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        tmp = os.path.join(out_dir, "memo-%s.md.part" % stamp)
        dst = os.path.join(out_dir, "memo-%s.md" % stamp)
        body = "# Memo %s\n\n%s\n" % (stamp, text)
        if marks:
            body += "\n## Unsicher - bitte pruefen\n" + "\n".join("- " + m for m in marks) + "\n"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(body); f.flush(); os.fsync(f.fileno())
        with open(tmp, "rb") as f:
            if f.read().decode("utf-8") != body:
                raise RuntimeError("Verifikation fehlgeschlagen - Memo bleibt erhalten.")
        os.replace(tmp, dst)
        ok = True
        return {"text_file": dst, "words": len(text.split()), "uncertain": len(marks)}
    finally:
        if ok:
            secure_delete(memo_path)
        segs.clear(); marks.clear()
        if own:
            try: del transcriber.model
            except Exception: pass
            transcriber = None
        gc.collect()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("python3 bumblebee_memo.py memo.m4a")
    print(json.dumps(transcribe_and_wipe(sys.argv[1]), ensure_ascii=False))
