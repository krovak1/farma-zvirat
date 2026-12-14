import json, math, numpy as np
from PIL import Image, ImageDraw
POS = json.load(open('pos.json'))
P = {k: Image.open(f'part_{k}.png').convert('RGBA') for k in POS}
# korekce rozložení: sblížení dílů
SHIFT = {'uarm_l': (14, -1), 'larm_l': (14, -12), 'hand_l': (14, -24), 'uarm_r': (-14, -1), 'larm_r': (-14, -12), 'hand_r': (-14, -24),
         'pelvis': (0, -23), 'uleg_l': (3, -25), 'uleg_r': (-3, -25), 'lleg_l': (3, -45), 'lleg_r': (-3, -45)}
for k, (dx, dy) in SHIFT.items(): POS[k] = (POS[k][0] + dx, POS[k][1] + dy)

def topc(img, rows=6):
    a = np.asarray(img)[:rows, :, 3]
    xs = np.nonzero(a.max(0) > 60)[0]
    return (xs.mean() if len(xs) else img.width / 2)

def pivot(k):
    """pivot ve světových souřadnicích rozložení"""
    x, y = POS[k]; im = P[k]
    if k == 'head': return (x + im.width * .52, y + im.height - 8)
    if k == 'torso': return (x + im.width * .5, y + im.height - 8)
    if k == 'pelvis': return (x + im.width * .5, y + 8)
    return (x + topc(im), y + 5)
PIV = {k: pivot(k) for k in POS}

def rot(vec, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return (vec[0] * c - vec[1] * s, vec[0] * s + vec[1] * c)

def paste(canvas, k, world_pivot, deg, off):
    im = P[k]; lp = (PIV[k][0] - POS[k][0], PIV[k][1] - POS[k][1])     # pivot v lokálních px
    r = im.rotate(-deg, resample=Image.BICUBIC, expand=True)
    # střed obrázku -> po rotaci kolem pivotu
    cx, cy = im.width / 2, im.height / 2
    v = rot((cx - lp[0], cy - lp[1]), deg)
    ncx, ncy = world_pivot[0] + v[0] + off[0], world_pivot[1] + v[1] + off[1]
    canvas.alpha_composite(r, (int(round(ncx - r.width / 2)), int(round(ncy - r.height / 2))))

def world(k_child, parent_k, parent_world, parent_deg):
    """světová pozice pivotu dítěte při otočení rodiče"""
    d = (PIV[k_child][0] - PIV[parent_k][0], PIV[k_child][1] - PIV[parent_k][1])
    r = rot(d, parent_deg)
    return (parent_world[0] + r[0], parent_world[1] + r[1])

def frame(phi=0.0, idle=False, breath=0.0, blink=False, S=0.80):
    W, H = 560, 700
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ox, oy = W / 2 - PIV['pelvis'][0], 120 - PIV['head'][1] + 0      # posun layoutu do plátna
    sw = 0 if idle else math.sin(2 * math.pi * phi)
    bob = (0 if idle else 3.2 * math.cos(4 * math.pi * phi) - 1.6)
    bo = (ox, oy + bob)
    wp = lambda k: (PIV[k][0] + bo[0], PIV[k][1] + bo[1])
    legA = 12.5 * sw
    lift_l = 0 if idle else 9 * max(0, math.cos(2 * math.pi * phi))
    lift_r = 0 if idle else 9 * max(0, -math.cos(2 * math.pi * phi))
    # nohy (při pohybu: levá a pravá opačně)
    for side, lift, ang in (('r', lift_r, -legA), ('l', lift_l, legA)):
        u, l = 'uleg_' + side, 'lleg_' + side
        wu = wp(u); wu = (wu[0], wu[1] - lift)
        kn = world(l, u, wu, ang)
        bend = (0 if idle else (10 if side == 'l' else -10) * (lift / 9.0))
        paste(cv, l, kn, ang + bend, (0, 0)); paste(cv, u, wu, ang, (0, 0))
    # pánev
    tilt = 0 if idle else 1.6 * sw
    paste(cv, 'pelvis', wp('pelvis'), tilt, (0, 0))
    # trup
    tdeg = (0 if idle else -2.4 * sw)
    tw = (wp('torso')[0], wp('torso')[1] - (1.2 * breath if idle else 0))
    # trup se otáčí kolem pasu: pivot je dole, takže jeho „střed“ se posune
    paste(cv, 'torso', tw, tdeg, (0, 0))
    # ruce (vzadu levá, vpředu pravá)
    asw = 0 if idle else 13 * sw
    for side, ang in (('l', -asw), ('r', asw)):
        ua, la, ha = 'uarm_' + side, 'larm_' + side, 'hand_' + side
        sh = world(ua, 'torso', tw, tdeg)
        sh = (sh[0], sh[1])
        paste_ang = ang + tdeg
        el = world(la, ua, sh, paste_ang)
        elbow_bend = (0 if idle else 7 + 8 * max(0, (-1 if side == 'l' else 1) * sw)) * (1 if side == 'l' else -1)
        wr = world(ha, la, el, paste_ang + elbow_bend)
        paste(cv, ha, wr, paste_ang + elbow_bend * 1.2, (0, 0))
        paste(cv, la, el, paste_ang + elbow_bend, (0, 0))
        paste(cv, ua, sh, paste_ang, (0, 0))
    # hlava
    hw = world('head', 'torso', tw, tdeg)
    hdeg = (0 if idle else 1.6 * sw) + (.6 if breath > .5 else 0)
    if blink:
        hp = P['head'].copy(); d = ImageDraw.Draw(hp)
        for (ex, ey) in ((15, 51), (39, 51)):
            d.ellipse([ex - 7, ey - 5, ex + 7, ey + 5], fill=(226, 176, 138, 255))
            d.line([ex - 6, ey + 1, ex + 6, ey + 1], fill=(60, 44, 40, 255), width=2)
        saved = P['head']; P['head'] = hp
        paste(cv, 'head', hw, hdeg, (0, 0)); P['head'] = saved
    else:
        paste(cv, 'head', hw, hdeg, (0, 0))
    # ořez a měřítko: spodek nejnižší boty na zem
    bb = cv.getbbox()
    cv = cv.crop((bb[0] - 4, bb[1] - 4, bb[2] + 4, bb[3] + 4)) if False else cv
    sc = cv.resize((int(W * S), int(H * S)), Image.LANCZOS)
    b = sc.getbbox()
    out = Image.new('RGBA', (200, 320), (0, 0, 0, 0))
    # střed podle pánve
    cxp = (PIV['pelvis'][0] + bo[0]) * S
    out.alpha_composite(sc.crop(b), (int(round(100 - (cxp - b[0]))), 308 - (b[3] - b[1])))
    return out

if __name__ == '__main__':
    import sys
    outdir = sys.argv[1] if len(sys.argv) > 1 else '.'
    for i in range(8): frame(i / 8).save(f'{outdir}/venda_walk_{i}.png')
    frame(idle=True).save(f'{outdir}/venda_idle.png')
    frame(idle=True, breath=1).save(f'{outdir}/venda_idle2.png')
    frame(idle=True, breath=.5, blink=True).save(f'{outdir}/venda_idle3.png')
    print('ok')
