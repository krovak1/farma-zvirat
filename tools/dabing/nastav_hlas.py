"""Nastaví hlas postavy v data/voices.json.  Použití: python nastav_hlas.py Venda "Torcuato Tallis" [rychlost] [pitch v půltónech, např. -3 = hlubší]
Potom stačí znovu pustit generate_xtts.py – přegeneruje jen řádky té postavy."""
import json, os, sys
p = os.path.join(os.path.dirname(__file__), "..", "..", "data", "voices.json")
V = json.load(open(p, encoding="utf-8"))
who, spk = sys.argv[1], sys.argv[2]
old = V[who].get("xtts", {})
V[who]["xtts"] = {"speaker": spk, "speed": float(sys.argv[3]) if len(sys.argv) > 3 else old.get("speed", 1.0), "pitch": float(sys.argv[4]) if len(sys.argv) > 4 else old.get("pitch", 0)}
json.dump(V, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(who, "->", V[who]["xtts"])
