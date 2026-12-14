"""Sebere všechny mluvené řádky hry. ID = md5("kdo|text")[:10] – stejně jako v Main.gd (voice_id)."""
import json, hashlib, os

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")

def vid(who, text):
    return hashlib.md5(f"{who}|{text}".encode("utf-8")).hexdigest()[:10]

def load(n):
    return json.load(open(os.path.join(ROOT, "data", n), encoding="utf-8"))

def collect():
    rooms, items, dialogs = load("rooms.json"), load("items.json"), load("dialogs.json")
    out = {}
    def add(who, text):
        if text.strip():
            out.setdefault(vid(who, text), (who, text))
    def walk(o):
        if isinstance(o, list):
            for x in o: walk(x)
        elif isinstance(o, dict):
            if isinstance(o.get("say"), str):
                add(o.get("who", "Venda"), o["say"])
            for v in o.values(): walk(v)
    walk(rooms); walk(items)
    for r in (rooms.get("rooms", rooms)).values():
        for f in r.get("fx", []):
            if f.get("type") == "mutter":
                for ln in f["lines"]: add(f["follow"], ln)      # občasné poznámky postav a zvířat
    for it in items.values():
        add("Venda", it["desc"]); add("", "Získal jsem: " + it["name"] + ".")
    for d in dialogs.values():
        for node in d["nodes"].values():
            if "text" in node: add(d["npc"], node["text"])
            for c in node.get("choices", []):
                add("Venda", c["text"]); walk(c.get("do", []))
    for h in load("hints.json"):
        add("", h["text"])
    for t in ("Nic zvláštního.", "To nejde. Aspoň ne takhle.", "S tím nic nenadělám.", "To k sobě nepasuje."):
        add("Venda", t)
    return out

if __name__ == "__main__":
    import csv, sys
    lines = collect()
    p = os.path.join(ROOT, "data", "lines.csv")
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "postava", "text"])
        for i, (who, t) in sorted(lines.items(), key=lambda kv: (kv[1][0], kv[1][1])):
            w.writerow([i, who or "(vypravěč)", t])
    print(f"{len(lines)} řádků -> {os.path.normpath(p)}")
