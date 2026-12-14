"""Oživení hry: animace sprit (dýchání, kolébání, klování, chození), točící se lopatky a kola, ambientní efekty,
klec před Ludvou, příchod Bonifáce a Ludvy. Idempotentní. Spuštění: python3 tools/content/akt6_animace.py"""
import json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data')
rooms_raw = json.load(open(f'{D}/rooms.json', encoding='utf-8')); R = rooms_raw.get('rooms', rooms_raw)
for _r in R.values(): _r.setdefault('sprites', [])
dl_raw = json.load(open(f'{D}/dialogs.json', encoding='utf-8')); DL = dl_raw.get('dialogs', dl_raw)
FR = lambda n: [f'{n}_0', f'{n}_h', f'{n}_1', f'{n}_h']

def drop(room, pred):
    R[room]['sprites'] = [s for s in R[room]['sprites'] if not pred(s)]
def first(room, name, cond=None):
    for s in R[room]['sprites']:
        if s['frames'][0] == name and (cond is None or cond(s)): return s
def add(room, s, front=False):
    if s in R[room]['sprites']: return
    R[room]['sprites'].insert(0, s) if front else R[room]['sprites'].append(s)

# ---------------- mlýn venku: točící se lopatky
drop('mlyn', lambda s: s['frames'] == ['mlyn_lopatky'])
add('mlyn', {'frames': ['mlyn_lopatky'], 'x': 290, 'y': 190, 'anim': 'spin', 'speed': 0.45, 'center': True}, front=True)
# ---------------- mlýn uvnitř: ozubená kola (po namazání brzdy)
for n in ('velke', 'stredni', 'male'): drop('mlynv', lambda s, n=n: s['frames'] == [f'mlynv_kolo_{n}'])
for n, x, y, sp in (('velke', 189, 160, 0.35), ('stredni', 339, 114, -0.58), ('male', 112.5, 260, -0.62)):
    add('mlynv', {'frames': [f'mlynv_kolo_{n}'], 'x': x, 'y': y, 'anim': 'spin', 'speed': sp, 'center': True, 'spin_if': 'paka_ok'}, front=True)

# ---------------- ovce: bez překryvu, pasou se / pomalu chodí
sheep = [(260, 362, 'wander', 14.0), (440, 372, 'peck', 4.5), (620, 364, 'wander', 17.0), (800, 372, 'peck', 5.5), (350, 414, 'peck', 4.0), (560, 418, 'wander', 15.0)]
drop('chlev', lambda s: s['frames'][0].startswith('ovce'))
for i, (x, y, a, cyc) in enumerate(sheep[:5]):
    s = {'frames': FR('ovce'), 'x': x, 'y': y, 'period': 0.45, 'anim': a, 'if': '!ovce_ready'}
    if a == 'wander': s.update({'range': [x - 24, x + 24], 'cycle': cyc})
    else: s['every'] = cyc
    add('chlev', s)
drop('snem', lambda s: s['frames'][0].startswith('ovce'))
for x, y, a in ((90, 432, 'peck'), (205, 450, 'peck'), (320, 432, 'peck'), (720, 436, 'peck')):
    add('snem', {'frames': FR('ovce'), 'x': x, 'y': y, 'period': 0.45, 'anim': a, 'every': 4.0 + (x % 3)})

# ---------------- postavy: chůze, klování
g = first('dvorek', 'goat_0'); g.update({'anim': 'wander', 'range': [680, 780], 'cycle': 20.0})
for s in R['sypka']['sprites']:
    if s['frames'][0] == 'slepice_0' and s['x'] == 450: s.update({'anim': 'peck', 'every': 3.2})
    elif s['frames'][0] == 'slepice_1' and s['x'] == 290: s.update({'anim': 'peck', 'every': 4.1})
    elif s['frames'][0] == 'slepice_0': s.update({'anim': 'peck', 'every': 3.6})
z = first('stodola', 'zdenek_0'); z.update({'anim': 'wander', 'range': [660, 740], 'cycle': 24.0})
b = first('dvorek', 'bonifac_0'); b['id'] = 'bonifac'
add('snem', {'id': 'ludva', 'frames': FR('ludva'), 'x': 330, 'y': 440, 'period': 0.45, 'if': 'ludva_na_snemu'})

# ---------------- klec před Ludvou: mříže jsou mezi Ludvou a hráčem
R['sklep']['fg_behind_player'] = True

# ---------------- příchod Bonifáce (dvůr) – vnořená finálová větev
def patch(lst):
    for a in lst:
        if isinstance(a, dict):
            if a.get('if') == '!finale_done':
                th = a['then']
                if not any('move' in x for x in th):
                    i = next(i for i, x in enumerate(th) if x.get('set') == 'bonifac_here')
                    th[i + 1:i + 1] = [{'place': 'bonifac', 'at': [1060, 438], 'flip': True},
                                       {'say': 'Zpoza humen se ozvaly těžké kroky.', 'who': ''},
                                       {'move': 'bonifac', 'to': [600, 438], 'speed': 130}]
                return True
            for k in ('then', 'else'):
                if k in a and patch(a[k]): return True
    return False
patch(R['dvorek']['on_enter'])

# ---------------- Ludva přichází na sněm
for c in DL['snem']['nodes']['d2f']['choices']:
    if c['next'] == 'd3' and c.get('if') == 'ludva_free':
        c['do'] = [x for x in c['do'] if not any(k in x for k in ('place', 'move'))]
        c['do'].insert(1, {'place': 'ludva', 'at': [-60, 440]})
        c['do'].insert(2, {'move': 'ludva', 'to': [330, 440], 'speed': 140})

# ---------------- ambientní efekty
def fx(room, *items): R[room]['fx'] = list(items)
bird = lambda **k: dict({'type': 'birds', 'y0': 30, 'y1': 150, 'every': 26, 'n': 2}, **k)
fly = lambda rect, n=3: {'type': 'butterflies', 'rect': rect, 'n': n}
leaf = lambda rect, n=5: {'type': 'leaves', 'rect': rect, 'n': n}
glow = lambda x, y, r, col='#ffc060', a=0.22: {'type': 'glow', 'x': x, 'y': y, 'r': r, 'color': col, 'a': a}
motes = lambda rect, n=18: {'type': 'motes', 'rect': rect, 'n': n}
fx('dvorek', {'type': 'smoke', 'x': 357, 'y': 66, 'h': 80, 'wind': 1.0}, bird(), fly([40, 360, 330, 60]), leaf([640, 100, 220, 250]))
fx('stodola', bird(rtl=True), fly([180, 360, 400, 60]), leaf([0, 40, 170, 260], 6))
fx('rozcesti', bird(y0=40, y1=120), fly([30, 380, 420, 60], 4), leaf([830, 90, 120, 230], 4))
fx('kaple', bird(rtl=True), fly([100, 385, 400, 60]), leaf([0, 10, 160, 260], 5),
   glow(716, 394, 24, '#ff7040', 0.28), glow(793, 391, 24, '#ff7040', 0.28))
fx('mlyn', bird(), fly([40, 385, 500, 55], 4), leaf([0, 0, 260, 250], 6))
fx('sklipek', glow(230, 85, 60), glow(560, 60, 60), glow(852, 85, 60), glow(240, 378, 26, '#ffd080', 0.3))
fx('mlynv', glow(400, 98, 80), motes([680, 120, 240, 230], 22), motes([560, 300, 120, 80], 6))
fx('sypka', glow(300, 85, 70), motes([600, 150, 330, 230], 24))
fx('kancelar', glow(480, 45, 60, '#9cff8c', 0.18), glow(585, 305, 42, '#8cff9c', 0.2), motes([600, 200, 300, 180], 16))
fx('chlev', glow(300, 78, 70), motes([590, 150, 330, 200], 24))
fx('hospoda', glow(300, 62, 65), glow(640, 62, 65), motes([430, 110, 200, 240], 16))
fx('sklep', glow(480, 65, 75))

json.dump(rooms_raw, open(f'{D}/rooms.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
json.dump(dl_raw, open(f'{D}/dialogs.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('animace OK')
