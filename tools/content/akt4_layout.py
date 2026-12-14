"""Doladí hotspoty a spritey Aktu IV podle finální grafiky (spouští se PO akt4.py)."""
import json, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "rooms.json")
r = json.load(open(P, encoding="utf-8"))
def H(room, id): return next(h for h in r[room]["hotspots"] if h["id"] == id)
def setr(room, id, rect, walk=None):
    h = H(room, id); h["rect"] = rect
    if walk: h["walk_to"] = walk
def addh(room, h):
    if not any(x["id"] == h["id"] for x in r[room]["hotspots"]): r[room]["hotspots"].insert(0, h)

# rozcestí
setr("rozcesti", "strasak", [236, 262, 110, 150], [300, 440])
setr("rozcesti", "rozcestnik", [440, 176, 170, 248])
setr("rozcesti", "cesta_mlyn", [590, 325, 230, 50], [680, 360])
setr("rozcesti", "cesta_kaple", [100, 310, 250, 50], [250, 350])
setr("rozcesti", "sklipek", [790, 296, 64, 92], [822, 414])
r["rozcesti"]["start"] = [500, 440]
# kaple
r["kaple"]["start"] = [110, 430]
setr("kaple", "dvere_kaple", [226, 272, 48, 80], [250, 430])
setr("kaple", "svetlo", [292, 258, 22, 34], [300, 420])
setr("kaple", "hrbitovek", [400, 358, 130, 80], [466, 452])
setr("kaple", "kulna", [500, 250, 180, 100], [590, 440])
setr("kaple", "cyril", [555, 258, 70, 86], [590, 440]); H("kaple", "cyril")["if"] = "kulna_open"
setr("kaple", "hrob", [666, 336, 210, 110], [752, 458])
for s in r["kaple"]["sprites"]:
    if s["frames"] == ["kaple_hrob_dug"]: s["x"], s["y"] = 752, 448
    if s["frames"][0].startswith("cyril"): s["x"], s["y"] = 598, 348
# kaple -> rozcestí zpět na levou cestu
for h in r["kaple"]["hotspots"]:
    if h["id"] == "zpet": h["use"] = [{"goto": "rozcesti", "at": [160, 346]}]
# sklípek
setr("sklipek", "schody", [0, 40, 100, 296], [110, 410])
setr("sklipek", "tabule_krida", [306, 104, 156, 88])
setr("sklipek", "sudy_tri", [300, 236, 330, 120], [480, 420])
setr("sklipek", "stul", [110, 360, 230, 86], [240, 456])
setr("sklipek", "sud_ludva", [690, 212, 140, 150], [740, 424])
setr("sklipek", "prazdny_sud", [860, 324, 70, 96], [870, 450])
addh("sklipek", {"id": "police", "name": "Police s lahvemi", "rect": [128, 156, 150, 120], "walk_to": [200, 350],
                 "look": [{"say": "Ludvovy lahve. Na každé štítek a na každém štítku jiné datum. Slovo „ročník“ se tu používá volně, hlavně tehdy, když se nikdo neptá."}]})
# mlýn
setr("mlyn", "dvere_mlyn", [270, 328, 40, 56], [290, 420])
setr("mlyn", "mlyn_vrtule", [140, 40, 300, 280])
setr("mlyn", "cedule", [618, 228, 144, 104])
setr("mlyn", "bedny", [760, 306, 190, 134], [800, 456])
setr("mlyn", "kameny", [500, 425, 80, 40])
setr("mlyn", "zpet", [0, 380, 60, 90], [60, 440])
r["mlyn"]["start"] = [100, 425]
# mlýn uvnitř
setr("mlynv", "soukoli", [60, 70, 330, 260])
setr("mlynv", "naspka", [512, 54, 190, 210])
setr("mlynv", "paka", [570, 170, 60, 170])
setr("mlynv", "kamen", [380, 370, 180, 70], [470, 462])
setr("mlynv", "bedny", [38, 310, 150, 108])
setr("mlynv", "okenko", [764, 62, 80, 100])
setr("mlynv", "ven", [0, 292, 50, 112], [80, 440])
addh("mlynv", {"id": "pytle", "name": "Pytle s moukou", "rect": [850, 350, 110, 100], "walk_to": [820, 450],
               "look": [{"say": "Pytle s nápisem MOUKA. Napůl prázdné, napůl vylité. Zvířata mlela, hotel měl nárok na zbytek."}]})
for s in r["mlynv"]["sprites"]:
    s["x"], s["y"] = 510, 466
# cesta za humna na dvoře (sprite pole_cesta + hotspot)
json.dump(r, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("layout OK")
