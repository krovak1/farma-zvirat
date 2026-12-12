"""Offline neuronový dabing: český hlas Piper "Jirka" (přes sherpa-onnx), každé postavě upravená výška a tempo (data/voices.json, klíč "neural").
Příprava:  pip install "sherpa-onnx==1.12.26" numpy   a mít ffmpeg
Model (67 MB) stáhne skript sám do tools/dabing/model/ (zdroj: github.com/k2-fsa/sherpa-onnx, release tts-models).
Použití:  python generate_neural.py   (--force přepíše existující soubory)"""
import json, os, subprocess, sys, tarfile, tempfile, urllib.request, wave
import numpy as np
import sherpa_onnx
from lines import collect, ROOT

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(HERE, "model", "vits-piper-cs_CZ-jirka-medium")
URL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-cs_CZ-jirka-medium.tar.bz2"
OUT = os.path.join(ROOT, "audio", "voice")
CFG = json.load(open(os.path.join(ROOT, "data", "voices.json"), encoding="utf-8"))
force = "--force" in sys.argv

if not os.path.exists(MODEL_DIR):
    os.makedirs(os.path.join(HERE, "model"), exist_ok=True)
    tgz = os.path.join(HERE, "model", "m.tar.bz2")
    print("Stahuji model...", flush=True)
    urllib.request.urlretrieve(URL, tgz)
    tarfile.open(tgz).extractall(os.path.join(HERE, "model"))
    os.remove(tgz)

cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
    vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=MODEL_DIR + "/cs_CZ-jirka-medium.onnx", tokens=MODEL_DIR + "/tokens.txt",
                                               data_dir=MODEL_DIR + "/espeak-ng-data"), num_threads=2, provider="cpu"), max_num_sentences=1)
tts = sherpa_onnx.OfflineTts(cfg)
os.makedirs(OUT, exist_ok=True)
n = 0
for i, (who, text) in collect().items():
    dst = os.path.join(OUT, i + ".ogg")
    if os.path.exists(dst) and not force:
        continue
    e = CFG.get(who, CFG[""])["neural"]
    plain = text.replace("„", "").replace("“", "")
    a = tts.generate(plain, sid=0, speed=e["speed"])
    pcm = (np.array(a.samples) * 32767).astype(np.int16)
    sr, f = a.sample_rate, e["pitch"]
    with tempfile.TemporaryDirectory() as td:
        wav = os.path.join(td, "x.wav")
        with wave.open(wav, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
        flt = f"asetrate={int(sr * f)},aresample={sr},atempo={1 / f:.4f},apad=pad_dur=0.15"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", flt, "-ac", "1", "-c:a", "libvorbis", "-q:a", "4", dst], check=True)
    n += 1
    if n % 25 == 0: print(n, "hotovo", flush=True)
print(f"Vyrobeno {n} souborů v {OUT}")
