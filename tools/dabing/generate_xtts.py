"""Dabing lokálním modelem Coqui XTTS-v2 (offline, každá postava jiný hlas).
Instalace:  pip install coqui-tts      (balíček 'TTS' bývá starý; model se stáhne při prvním běhu, ~2 GB, licence CPML – jen nekomerčně)
Použití:    python generate_xtts.py [--force]
Hlas postavy: data/voices.json -> "xtts": {"speaker": "<vestavěný hlas>", "speed": 1.0}
              nebo "ref": "cesta/k/ukázce.wav" (6–10 s čisté řeči) pro klonování vlastního hlasu.
Vzniká audio/voice/<id>.mp3 (stejně jako Edge); existující soubory přeskočí, změna hlasu postavy = přegenerování jen jejích řádků."""
import json, os, subprocess, sys, tempfile
from lines import collect, ROOT

OUT = os.path.join(ROOT, "audio", "voice")
CFG = json.load(open(os.path.join(ROOT, "data", "voices.json"), encoding="utf-8"))
STAMP = os.path.join(OUT, "_xtts.json")

def main():
    force = "--force" in sys.argv
    try:
        from TTS.api import TTS
    except Exception as ex:
        print("XTTS se nepodařilo načíst:", repr(ex)[:400], "\nPřeskakuji, dabing dodá Edge TTS."); return
    os.makedirs(OUT, exist_ok=True)
    os.environ.setdefault("COQUI_TOS_AGREED", "1")
    import torch
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    print("Načítám XTTS-v2 na", dev)
    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(dev)
    names = list(tts.synthesizer.tts_model.speaker_manager.name_to_id)
    old = json.load(open(STAMP, encoding="utf-8")) if os.path.exists(STAMP) else {}
    new, todo = {}, []
    for i, (who, text) in collect().items():
        c = CFG.get(who, CFG[""]).get("xtts")
        if not c:
            continue
        new[who] = json.dumps(c, sort_keys=True)
        p = os.path.join(OUT, i + ".mp3")
        if force or not os.path.exists(p) or old.get(who) != new[who]:
            todo.append((i, who, text, c, p))
    print(f"K vygenerování: {len(todo)} řádků")
    for n, (i, who, text, c, p) in enumerate(todo, 1):
        kw = dict(text=text.replace("„", "").replace("“", ""), language="cs", speed=float(c.get("speed", 1.0)))
        if c.get("ref"):
            kw["speaker_wav"] = os.path.join(ROOT, c["ref"])
        else:
            sp = c["speaker"]
            if sp not in names:
                sp = names[hash(sp) % len(names)]; print("Hlas", c["speaker"], "není v modelu, beru", sp)
            kw["speaker"] = sp
        with tempfile.TemporaryDirectory() as td:
            w = os.path.join(td, "a.wav")
            try:
                tts.tts_to_file(file_path=w, **kw)
                st = float(c.get("pitch", 0))     # půltóny; záporné = hlubší a drsnější hlas (tempo zůstává)
                af = [] if not st else [f"asetrate=24000*{2 ** (st / 12):.5f}", "aresample=24000", f"atempo={1 / 2 ** (st / 12):.5f}"]
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w] + (["-af", ",".join(af)] if af else []) + ["-codec:a", "libmp3lame", "-q:a", "3", p], check=True)
                print(f"[{n}/{len(todo)}] OK", who or "(vypravěč)", "-", text[:45])
            except Exception as ex:
                print("chyba", who, text[:30], ex)
    json.dump(new, open(STAMP, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
