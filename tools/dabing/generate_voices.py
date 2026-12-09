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
    e = CFG.get(who, CFG[""])["edge"]
    plain = text.replace("„", "").replace("“", "")
    async with sem:
        for attempt in range(3):
            try:
                await edge_tts.Communicate(plain, e["voice"], rate=e["rate"], pitch=e["pitch"]).save(path)
                print("OK", who or "(vypravěč)", "-", text[:50]); return
            except Exception as ex:
                print("chyba", attempt + 1, ex); await asyncio.sleep(2)

async def main():
    os.makedirs(OUT, exist_ok=True)
    lines = collect()
    sem = asyncio.Semaphore(4)
    await asyncio.gather(*(one(sem, i, w, t) for i, (w, t) in lines.items()))
    print(f"Hotovo: {len(lines)} řádků v {OUT}")

if __name__ == "__main__":
    asyncio.run(main())
