"""Simulace průchodu hrou: opakovaně zkouší všechny akce, dokud se stav mění. Hlásí nedosažitelné příznaky a konce.
Použití: python3 tools/simulate.py"""
import json, os, sys, itertools
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
J = lambda n: json.load(open(os.path.join(R, n), encoding="utf-8"))
rooms, items, dialogs = J("rooms.json"), J("items.json"), J("dialogs.json")
INV0 = set()
flags, inv, endings, visited = set(), set(), set(), {"dvorek"}
def chk(c):
    if not c: return True
    if c.startswith("!"): return not chk(c[1:])
    if c.startswith("item:"): return c[5:] in inv
    return c in flags
def run(acts, room):
    for a in acts:
        if "set" in a: flags.add(a["set"])
        elif "unset" in a: flags.discard(a["unset"])
        elif "give" in a: inv.add(a["give"])
        elif "take_away" in a: inv.discard(a["take_away"])
        elif "hide" in a: flags.add("hid_" + a["hide"])
        elif "show" in a: flags.discard("hid_" + a["show"])
        elif "if" in a:
            if a["if"] == "tractor_stopped": run(a.get("then", []), room); run(a.get("else", []), room)   # minihra: oba výsledky
            else: run(a.get("then" if chk(a["if"]) else "else", []), room)
        elif "goto" in a:
            assert a["goto"] in rooms, a; visited.add(a["goto"]); enter(a["goto"])
        elif "dialog" in a: talk(a["dialog"], room)
        elif "end" in a:
            if "ending" in a: endings.add(a["ending"])
def enter(r): run(rooms[r].get("on_enter", []), r)
def talk(d, room, seen=None):
    nodes = dialogs[d]["nodes"]; seen = seen if seen is not None else set()
    def go(n):
        if n == "end" or n in seen: return
        seen.add(n)
        for c in nodes[n].get("choices", []):
            if chk(c.get("if", "")):
                run(c.get("do", []), room); go(c["next"])
    go(dialogs[d]["start"])
for it in range(60):
    before = (frozenset(flags), frozenset(inv), frozenset(visited), frozenset(endings))
    for r in list(visited):
        enter(r)
        for h in rooms[r]["hotspots"]:
            if "hid_" + h["id"] in flags: continue
            run(h.get("use", []), r)
            for k, a in h.get("use_item", {}).items():
                if k in inv: run(a, r)
    for a_ in list(inv):
        for b_, acts in items[a_].get("combine", {}).items():
            if b_ in inv: run(acts, "")
    if before == (frozenset(flags), frozenset(inv), frozenset(visited), frozenset(endings)): break
need = {"flags": ["zavet_taken", "jizd_taken", "vzduchovka_tip", "seno_found", "kulicky_taken", "vesak_done", "ludva_free", "finale_done", "ludva_vypis", "hrob_dug", "kulna_open", "mlyn_open", "sklipek_open", "kamen_moved"],
        "rooms": list(rooms), "endings": ["pravda", "pravda_utek", "dohoda", "kariera", "mlyn"]}
bad = [f for f in need["flags"] if f not in flags] + ["místnost " + r for r in need["rooms"] if r not in visited] + ["konec " + e for e in need["endings"] if e not in endings]
print("příznaky chybí:", [f for f in ["hesla_odhalena","ludva_vypis","kniha_taken","ovce_ready","smlouva_taken","zdenek_ally","svedectvi","office_ok","kalous_tipsy"] if f not in flags]); print("položky:", sorted(inv)); print("NEDOSAŽITELNÉ:", bad or "nic – vše dosažitelné")
sys.exit(1 if bad else 0)
