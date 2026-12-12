"""Offline záložní dabing: syntetizuje všechny řádky přes espeak-ng (robotický, ale funguje všude) a uloží jako OGG.
Použití: sudo apt/dnf install espeak-ng ffmpeg  &&  python generate_espeak.py   (--force přepíše existující soubory)
Kvalitnější hlasy: generate_voices.py (edge-tts). Soubory se jmenují podle ID řádku, takže se vzájemně přepisují."""
import json, os, subprocess, sys, tempfile
from lines import collect, ROOT

OUT = os.path.join(ROOT, "audio", "voice")
CFG = json.load(open(os.path.join(ROOT, "data", "voices.json"), encoding="utf-8"))
force = "--force" in sys.argv
os.makedirs(OUT, exist_ok=True)
lines = collect()
n = 0
for i, (who, text) in lines.items():
    dst = os.path.join(OUT, i + ".ogg")
    if os.path.exists(dst) and not force:
        continue
    e = CFG.get(who, CFG[""])["espeak"]
    plain = text.replace("„", "").replace("“", "")
    with tempfile.TemporaryDirectory() as td:
        wav = os.path.join(td, "x.wav")
        subprocess.run(["espeak-ng", "-v", e["v"], "-p", str(e["p"]), "-s", str(e["s"]), "-w", wav, plain], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ac", "1", "-c:a", "libvorbis", "-q:a", "2", dst], check=True)
    n += 1
print(f"Vyrobeno {n} souborů v {OUT}")
