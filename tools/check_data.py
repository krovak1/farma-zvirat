"""Rychlá kontrola dat hry: platné JSON, existující grafika a ikony. Použití: python3 tools/check_data.py"""
import json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def J(n): return json.load(open(os.path.join(R, "data", n), encoding="utf-8"))
rooms, items, dialogs = J("rooms.json"), J("items.json"), J("dialogs.json")
J("voices.json")
err = []
for k in items:
    if not os.path.exists(os.path.join(R, "art", "icon_%s.png" % k)): err.append("chybí ikona " + k)
txt = json.dumps(rooms)
for name in set(re.findall(r'"(?:bg_img|sky_img|clouds_img|fg_img)":\s*"([^"]+)"', txt)):
    if not os.path.exists(os.path.join(R, "art", name + ".png")) and not os.path.exists(os.path.join(R, "art", name)):
        err.append("chybí obrázek " + name)
for m in re.finditer(r'"(?:goto|room)":\s*"([^"]+)"', txt):
    if m.group(1) not in rooms and m.group(1) not in dialogs: err.append("neznámý odkaz " + m.group(1))
for m in re.finditer(r'"(?:give|take_away)":\s*"([^"]+)"', txt + json.dumps(dialogs)):
    if m.group(1) not in items: err.append("neznámý předmět " + m.group(1))
print("\n".join(err) or "data OK")
sys.exit(1 if err else 0)
