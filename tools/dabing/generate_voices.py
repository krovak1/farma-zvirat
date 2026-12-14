"""Vygeneruje dabing českými neuronovými hlasy (Microsoft Edge TTS, zdarma, potřebuje internet).
Použití:  pip install edge-tts  &&  python generate_voices.py
Výstup: audio/voice/<id>.mp3 (už existující soubory přeskočí, takže můžeš po úpravě textů pustit znovu).
Hlasy a ladění jednotlivých postav jsou v data/voices.json (klíč "edge")."""
import asyncio, json, os, sys
import edge_tts
from lines import collect, ROOT

OUT = os.path.join(ROOT, "audio", "voice")
CFG = json.load(open(os.path.join(ROOT, "data", "voices.json"), encoding="utf-8"))

async def one(sem, i, who, text):
    path = os.path.join(OUT, i + ".mp3")
    if os.path.exists(path):
        return
    e = CFG.get(who, CFG[""])["edge"]   # Edge jen doplní, co nenahrál XTTS (XTTS se pouští dřív)
    plain = text.replace("„", "").replace("“", "")
    async with sem:
        for attempt in range(3):
            try:
                await edge_tts.Communicate(plain, e["voice"], rate=e["rate"], pitch=e["pitch"]).save(path)
                print("OK", who or "(vypravěč)", "-", text[:50]); return
            except Exception as ex:
                print("chyba", attempt + 1, ex); await asyncio.sleep(2)

def refresh_changed(lines):
    """Když se změní hlas/ladění postavy v data/voices.json, její staré nahrávky se smažou a vygenerují znovu."""
    stamp = os.path.join(OUT, "_hlasy.json")
    old = json.load(open(stamp, encoding="utf-8")) if os.path.exists(stamp) else {}
    new = {w: json.dumps(CFG.get(w, CFG[""])["edge"], sort_keys=True) for w in {w for w, _ in lines.values()} if not CFG.get(w, CFG[""]).get("xtts")}
    n = 0
    for i, (w, _) in lines.items():
        p = os.path.join(OUT, i + ".mp3")
        if os.path.exists(p) and w in new and old.get(w) != new[w]:
            os.remove(p); n += 1
    json.dump(new, open(stamp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if n: print(f"Změnil se hlas u {n} řádků, generuji znovu.")

async def main():
    os.makedirs(OUT, exist_ok=True)
    lines = collect()
    refresh_changed(lines)
    sem = asyncio.Semaphore(4)
    await asyncio.gather(*(one(sem, i, w, t) for i, (w, t) in lines.items()))
    print(f"Hotovo: {len(lines)} řádků v {OUT}")

if __name__ == "__main__":
    asyncio.run(main())
