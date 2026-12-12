"""Celé obsazení hry jako 3D modely -> sprity. Použití:
blender -b -P chars.py -- <jméno|all> <výstupní_adresář> <vzorky>
Jména: venda_w0..7, venda_i0, venda_i1, septal_0/1, bonifac_0/1, ludva_0/1, kalous_0/1/med, hospodsky,
       zdenek_0/1, goat_0/1, ovce_0/1, bozena_0/1, slepice_0/1, vrana_0/1"""
import bpy, math, sys, os
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import reset, mat, Rig, stage, render

m = math
def rad(x): return m.radians(x)

class R(Rig):
    def box(self, loc, size, mt, rot=(0, 0, 0)):
        bpy.ops.mesh.primitive_cube_add(location=loc)
        o = bpy.context.object; o.scale = size; o.rotation_euler = Euler(rot)
        bpy.ops.object.transform_apply(scale=True, rotation=False)
        bpy.ops.object.shade_flat(); o.data.materials.append(mt); o.parent = self.cur
        o.matrix_parent_inverse = self.cur.matrix_world.inverted()
        return o
    def cone(self, p0, p1, r0, r1, mt):
        p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r0, radius2=r1, depth=d.length, location=(p0 + p1) / 2)
        o = bpy.context.object; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        return self._fin(o, mt)
    def ring(self, loc, R_, r_, mt, rot=(m.pi / 2, 0, 0)):
        bpy.ops.mesh.primitive_torus_add(major_radius=R_, minor_radius=r_, location=loc, major_segments=32, minor_segments=10)
        o = bpy.context.object; o.rotation_euler = Euler(rot)
        return self._fin(o, mt)

# ---------- materiály (sytější než v prototypu)
def M():
    d = {}
    d["skin"] = mat("skin", (.90, .58, .42), .5, .35, 0, .4)
    d["skin_d"] = mat("skin_d", (.70, .42, .30), .55, .3)
    d["white"] = mat("white", (.98, .98, .96), .25); d["black"] = mat("black", (.02, .02, .03), .15)
    d["brw"] = mat("brw", (.20, .11, .07), .7)
    d["gold"] = mat("gold", (.95, .70, .15), .25, 0, 0, .8)
    return d

def eyes(r, mt, y, z, x, big=1.0, look=0.0):
    for s in (-1, 1):
        r.ell((s * x, y, z), (.14 * big, .07, .16 * big), mt["white"])
        r.ell((s * x - look * .02, y - .06, z), (.07 * big, .03, .08 * big), mt["black"], segs=24)
        r.ell((s * x - .02, y - .09, z + .04), (.022, .012, .022), mt["white"], segs=8)

# ================= LIDÉ =================
def human(r, phase=0.0, idle=False, who="venda", blink=False, front=False):
    mt = M()
    P = dict(
        venda=dict(skin=(.90, .60, .44), shirt=(.95, .38, .08), pants=(.10, .17, .38), hair=(.22, .12, .07), shoe=(.95, .95, .97), sole=(.75, .12, .12)),
        ludva=dict(skin=(.86, .52, .40), shirt=(.80, .78, .70), pants=(.30, .27, .22), hair=(.78, .78, .78), shoe=(.22, .15, .10), sole=(.1, .08, .06)),
        kalous=dict(skin=(.92, .62, .48), shirt=(.95, .95, .95), pants=(.26, .30, .38), hair=(.12, .09, .08), shoe=(.07, .06, .07), sole=(.03, .03, .03)),
        hospodsky=dict(skin=(.88, .56, .42), shirt=(.93, .92, .88), pants=(.15, .13, .13), hair=(.28, .16, .08), shoe=(.07, .06, .07), sole=(.03, .03, .03)),
    )[who]
    SKIN = mat("sk", P["skin"], .5, .35, 0, .4); SKIN_D = mat("skd", tuple(v * .8 for v in P["skin"]), .55, .3)
    SHIRT = mat("sh", P["shirt"], .8, 0, .7); PANTS = mat("pa", P["pants"], .85, 0, .6)
    SHOE = mat("shoe", P["shoe"], .5); SOLE = mat("sole", P["sole"], .6); HAIR = mat("hair", P["hair"], .45, 0, .3)
    BELT = mat("belt", (.12, .08, .05), .5)
    hip = (0, 0, 2.5); bob = 0 if idle else abs(m.sin(phase)) * .07
    for side, ph in ((-.30, phase + m.pi), (.30, phase)):
        a = 0 if idle else .55 * m.sin(ph); kb = 0 if idle else .7 * max(0, m.cos(ph))
        h = (side, 0, hip[2] - bob); k = (side, -1.25 * m.sin(a), h[2] - 1.25 * m.cos(a)); a2 = a - kb
        f = (side, k[1] - 1.2 * m.sin(a2), k[2] - 1.2 * m.cos(a2)); f = (f[0], f[1], max(f[2], .24))
        r.limb(h, k, .34, .27, PANTS); r.limb(k, f, .27, .22, PANTS)
        r.ell((side, f[1] - .22, f[2] - .08), (.36, .66, .27), SHOE); r.ell((side, f[1] - .22, f[2] - .27), (.37, .67, .07), SOLE)
    # trup
    r.ell((0, 0, 2.55 - bob), (.70, .46, .42), PANTS)
    r.ell((0, 0, 3.0 - bob), (.66, .44, .6), SHIRT)
    r.ell((0, 0, 3.7 - bob), (.76, .48, .88), SHIRT)
    r.ell((0, 0, 2.84 - bob), (.69, .465, .07), BELT)
    r.ell((0, -.455, 2.84 - bob), (.1, .03, .08), mt["gold"], segs=12)
    if who == "venda":
        r.ell((0, .44, 3.6 - bob), (.5, .26, .75), mat("pack", (.20, .36, .20), .85, 0, .6))
        for s in (-1, 1): r.ell((s * .36, -.4, 3.8 - bob), (.07, .08, .7), mat("strap", (.15, .26, .15), .8))
    if who == "ludva":
        for s in (-1, 1): r.ell((s * .34, -.42, 3.8 - bob), (.09, .07, .85), mat("kr", (.5, .15, .1), .7))
        r.ell((0, -.4, 3.9 - bob), (.5, .1, .08), mat("kr", (.5, .15, .1), .7))
    if who == "kalous":
        suit = mat("suit", (.20, .30, .52), .7, 0, .6)
        r.ell((0, -.02, 3.55 - bob), (.80, .52, 1.0), suit); r.ell((0, -.02, 2.85 - bob), (.74, .5, .5), suit)
        r.ell((0, -.46, 3.9 - bob), (.12, .05, .62), SHIRT); r.ell((0, -.5, 3.95 - bob), (.06, .04, .6), mat("tie", (.1, .5, .55), .5))
    if who == "hospodsky":
        r.ell((0, -.3, 2.9 - bob), (.66, .22, .7), mat("apron", (.95, .95, .92), .8))
    for s in (-1, 1): r.ell((s * .8, 0, 4.3 - bob), (.31, .3, .3), SHIRT if who != "kalous" else mat("suit", (.20, .30, .52), .7))
    # ruce
    for side, ph in ((-.84, phase), (.84, phase + m.pi)):
        a = 0 if idle else -.5 * m.sin(ph)
        sh = (side, 0, 4.25 - bob); el = (side * 1.1, -1.0 * m.sin(a) * .8, sh[2] - 1.05 * m.cos(a)); hd = (side * 1.12, el[1] - .5 * m.sin(a + .5), el[2] - .95)
        sl = SHIRT if who != "kalous" else mat("suit", (.20, .30, .52), .7)
        r.limb(sh, el, .26, .22, sl); r.limb(el, hd, .21, .17, SKIN if who != "venda" else SKIN); r.ell(hd, (.2, .2, .2), SKIN)
    if who == "kalous":
        r.box((.95, -.1, .5), (.5, .15, .38), mat("case", (.45, .25, .12), .5))
    r.ell((0, -.02, 4.78 - bob), (.22, .2, .32), SKIN_D)
    hy = 5.35 - bob
    r.group((0, -.05, hy))
    r.ell((0, -.05, hy), (.6, .54, .64), SKIN)
    r.ell((0, -.3, hy - .1), (.5, .36, .5), SKIN)  # tváře / brada
    for s in (-1, 1):
        r.ell((s * .6, -.05, hy - .02), (.1, .09, .18), SKIN)
        r.ell((s * .22, -.5, hy + .04), (.15, .07, .17), mt["white"])
        if not blink:
            r.ell((s * .22, -.56, hy + .04), (.075, .03, .085), mt["black"], segs=24)
            r.ell((s * .2, -.59, hy + .08), (.022, .01, .022), mt["white"], segs=8)
        else:
            r.ell((s * .22, -.55, hy + .04), (.16, .05, .03), SKIN_D)
        r.ell((s * .22, -.52, hy + .24), (.19, .05, .04), mat("br", (.18, .1, .07), .7) if who != "ludva" else HAIR, rot=(0, m.radians(s * -8), 0))
    r.ell((0, -.58, hy - .1), (.11, .14, .13), SKIN_D)
    r.ell((0, -.5, hy - .38), (.22, .07, .05), mat("mouth", (.6, .25, .25), .6))
    if who == "venda":
        r.ell((0, -.1, hy + .34), (.66, .6, .42), HAIR); r.ell((.14, -.42, hy + .52), (.36, .3, .2), HAIR, rot=(m.radians(-20), 0, 0))
    elif who == "ludva":
        r.ell((0, -.14, hy + .3), (.64, .58, .3), HAIR)
        r.ell((0, -.53, hy - .26), (.36, .1, .09), HAIR); r.ell((0, -.5, hy - .24), (.3, .07, .07), HAIR)  # knír
        cap = mat("cap", (.25, .30, .20), .8)
        r.ell((0, -.1, hy + .46), (.66, .6, .28), cap); r.ell((0, -.62, hy + .38), (.5, .3, .05), cap)
    elif who == "kalous":
        r.ell((0, -.1, hy + .34), (.62, .56, .36), HAIR)
        for s in (-1, 1): r.ring((s * .22, -.56, hy + .04), .17, .022, mat("fr", (.9, .75, .2), .25, 0, 0, .8))
        r.ell((0, -.6, hy + .04), (.06, .02, .02), mat("fr", (.9, .75, .2), .25))
    elif who == "hospodsky":
        r.ell((0, -.1, hy + .36), (.62, .56, .3), HAIR)
        r.ell((0, -.5, hy - .28), (.34, .11, .09), mat("stache", (.3, .18, .1), .7))
    r.endgroup(1.3)

# ================= PRASATA =================
def pig(r, who="septal", blink=False, alt=False):
    boar = who == "bonifac"
    sk = (.86, .50, .50) if not boar else (.55, .40, .34)
    SKIN = mat("sk", sk, .5, .35 if not boar else 0.0, 0, .45); SKIN_D = mat("skd", tuple(v * .75 for v in sk), .55, .3)
    INNER = mat("in", (.95, .55, .6) if not boar else (.78, .50, .48), .6, .4)
    mt = M()
    if boar:
        COAT = mat("coat", (.10, .36, .20), .8, 0, .7); VEST = mat("vst", (.85, .70, .25), .6)
    else:
        COAT = mat("vest", (.14, .22, .50), .85, 0, .7)
    SHIRT = mat("shirt", (.96, .94, .88), .85, 0, .5); TRS = mat("trs", (.16, .16, .22) if not boar else (.35, .22, .12), .85, 0, .6)
    BROWN = mat("brown", (.30, .17, .10), .5); HAT = mat("hat", (.10, .09, .12), .6); RED = mat("red", (.65, .10, .14), .6)
    k = 1.0 if not boar else 1.18
    r.ell((0, 0, 2.55 * k), (.86 * k, .68 * k, 1.04 * k), COAT)
    r.ell((0, -.35, 3.0 * k), (.30, .22, .60), SHIRT)
    for z in (3.0, 2.55, 2.1): r.ell((0, -.62 * k, z * k), (.075, .04, .075), mt["gold"], segs=16)
    r.ell((0, -.05, 2.0 * k), (.8 * k, .7 * k, .62 * k), COAT)
    if boar:
        r.ell((.1, -.58, 3.3 * k), (.15, .06, 1.1), mat("sash", (.7, .1, .15), .6), rot=(0, rad(18), 0))
    for x in (-.36 * k, .36 * k):
        r.limb((x, 0, 1.5 * k), (x, 0, .35), .27 * k, .23 * k, TRS); r.ell((x, -.14, .16), (.31, .5, .17), BROWN)
    sw = 0.0 if not alt else .35
    r.limb((-.85 * k, 0, 3.35 * k), (-1.05 * k, -.08, 2.4 * k), .22 * k, .18 * k, COAT); r.ell((-1.08 * k, -.1, 2.15 * k), (.2, .2, .2), SKIN)
    r.limb((.85 * k, 0, 3.35 * k), (1.15 * k, -.5, 2.7 * k + sw), .22 * k, .18 * k, COAT); r.ell((1.22 * k, -.6, 2.5 * k + sw), (.2, .2, .2), SKIN)
    if who == "septal":
        r.box((1.3, -.72, 2.5), (.36, .03, .46), mat("clip", (.5, .35, .2), .6), rot=(0, rad(-10), rad(-10)))
        r.box((1.3, -.76, 2.5), (.3, .01, .4), mat("pap", (.96, .94, .86), .8), rot=(0, rad(-10), rad(-10)))
    if boar:
        r.cone((-1.2, -.1, 0.1), (-1.1, -.1, 2.35 * k), .06, .07, mat("cane", (.22, .14, .08), .5))
        r.ell((-1.1, -.1, 2.4 * k), (.13, .13, .13), mt["gold"])
    r.ell((0, -.05, 3.85 * k), (.38 * k, .34 * k, .3), SKIN)
    hz = 4.42 * k
    r.group((0, -.1, hz))
    hs = (.66, .6, .6) if not boar else (.78, .72, .66)
    r.ell((0, -.1, hz), hs, SKIN)
    for s in (-1, 1):
        r.ell((s * .4 * hs[0] / .66, -.45, hz - .12), (.27, .2, .25), SKIN)
        r.ell((s * .52 * hs[0] / .66, -.05, hz + .46), (.26, .08, .34), SKIN_D, rot=(rad(10), rad(s * 20), rad(s * -25)))
        r.ell((s * .25, -.57 * hs[1] / .6, hz + .16), (.15, .08, .16), mt["white"])
        if not blink:
            r.ell((s * .24, -.64 * hs[1] / .6, hz + .16), (.075, .03, .085), mt["black"], segs=24)
            r.ell((s * .22, -.67 * hs[1] / .6, hz + .21), (.022, .012, .022), mt["white"], segs=8)
        else:
            r.ell((s * .25, -.62 * hs[1] / .6, hz + .16), (.16, .05, .03), SKIN_D)
        r.ell((s * .25, -.6 * hs[1] / .6, hz + .36), (.18, .05, .04), mat("br", (.3, .15, .15), .7), rot=(0, rad(s * -10), 0))
    r.ell((0, -.66 * hs[1] / .6, hz - .17), (.32, .27, .22), INNER)
    r.ell((-.11, -.9 * hs[1] / .6, hz - .17), (.06, .03, .085), mt["black"], segs=16); r.ell((.11, -.9 * hs[1] / .6, hz - .17), (.06, .03, .085), mt["black"], segs=16)
    r.ell((0, -.62 * hs[1] / .6, hz - .42), (.18, .06, .05), SKIN_D)
    if boar:
        for s in (-1, 1): r.cone((s * .2, -.86 * hs[1] / .6, hz - .3), (s * .3, -1.0, hz + .1), .06, .01, mt["white"])
    if who == "septal":
        gl = mat("gl", (.1, .1, .1), .3)
        for s in (-1, 1): r.ring((s * .25, -.65, hz + .16), .19, .025, gl)
        r.ell((0, -.68, hz + .18), (.06, .02, .02), gl)
        r.ell((0, -.1, hz + .52), (.78, .72, .08), HAT); r.ell((0, -.1, hz + .85), (.5, .46, .36), HAT); r.ell((0, -.1, hz + .64), (.52, .48, .09), RED)
    else:
        r.ell((0, -.1, hz + .66), (.62, .58, .07), mat("top", (.08, .08, .1), .5)); r.ell((0, -.1, hz + 1.15), (.46, .42, .5), mat("top", (.08, .08, .1), .5)); r.ell((0, -.1, hz + .78), (.48, .44, .08), mat("band", (.8, .65, .2), .4))
    r.endgroup(1.3)

# ================= ZVÍŘATA =================
def quad(r, kind, alt=False):
    mt = M()
    col = {"horse": (.42, .24, .12), "goat": (.95, .93, .88), "sheep": (.95, .94, .9)}[kind]
    BODY = mat("body", col, .75 if kind != "sheep" else .95, 0, .8 if kind == "sheep" else .3)
    DARK = mat("dark", tuple(v * .6 for v in col) if kind != "sheep" else (.22, .2, .2), .6)
    sc = {"horse": 1.5, "goat": 1.0, "sheep": 1.0}[kind]
    leg_h = {"horse": 1.6, "goat": 1.1, "sheep": .9}[kind]
    bz = leg_h + .8 * sc
    r.ell((0, 0, bz), (.5 * sc, 1.2 * sc, .62 * sc), BODY)
    for (x, y) in ((-.28, -.75), (.28, -.75), (-.28, .8), (.28, .8)):
        sw = (.12 if (x > 0) == (y > 0) else -.12) if alt else 0
        r.limb((x * sc, (y + sw) * sc, bz - .3), (x * sc, (y + sw * 2) * sc, .08), .16 * sc, .11 * sc, BODY if kind != "sheep" else DARK)
        r.ell((x * sc, (y + sw * 2) * sc, .06), (.12 * sc, .15 * sc, .08), DARK)
    hd = {"horse": (0, -1.6, bz + 1.0), "goat": (0, -1.25, bz + .75), "sheep": (0, -1.15, bz + .3)}[kind]
    if alt and kind in ("horse", "sheep"): hd = (hd[0], hd[1] - .25, hd[2] - (1.2 if kind == "horse" else .5))
    r.limb((0, -.95 * sc, bz + .25 * sc), hd, .3 * sc, .24 * sc, BODY)
    hs = {"horse": (.28, .55, .32), "goat": (.22, .4, .25), "sheep": (.3, .38, .3)}[kind]
    r.ell((hd[0], hd[1] - .25, hd[2] - .1), hs, BODY if kind != "sheep" else DARK)
    if kind == "sheep":
        for p in ((0, 0, 0), (.5, .2, .1), (-.5, .2, .1), (.3, -.5, .15), (-.3, -.5, .15), (0, .7, .1)):
            r.ell((p[0], p[1], bz + p[2]), (.55, .55, .55), BODY)
        r.ell((hd[0], hd[1] + .1, hd[2] + .25), (.3, .3, .25), BODY)
    for s in (-1, 1):
        r.ell((hd[0] + s * .16, hd[1] - .3, hd[2] + .08), (.05, .04, .06), mt["black"], segs=12)
        r.ell((hd[0] + s * .2, hd[1] + .05, hd[2] + .3), (.07, .1, .18), BODY if kind != "sheep" else DARK, rot=(0, rad(s * 30), 0))
    if kind == "horse":
        r.ell((0, 1.4, bz + .3), (.12, .14, .9), mat("mane", (.12, .08, .06), .7), rot=(rad(-20), 0, 0))
        r.ell((0, -1.0, bz + .85), (.07, .12, .5), mat("mane", (.12, .08, .06), .7))
        r.ell((0, -.35, bz + .55), (.62, .3, .5), mat("coll", (.4, .25, .15), .7))  # chomout
    if kind == "goat":
        for s in (-1, 1): r.cone((hd[0] + s * .1, hd[1] - .05, hd[2] + .3), (hd[0] + s * .22, hd[1] + .15, hd[2] + .8), .06, .02, mat("horn", (.8, .75, .6), .5))
        r.cone((hd[0], hd[1] - .45, hd[2] - .3), (hd[0], hd[1] - .45, hd[2] - .75), .07, .02, BODY)

def hen(r, white=True, alt=False):
    mt = M()
    col = (.97, .96, .92) if white else (.62, .32, .14)
    B = mat("b", col, .8, 0, .6); RED = mat("r", (.85, .10, .12), .5); YEL = mat("y", (.95, .72, .15), .5)
    r.ell((0, 0, 1.2), (.7, .95, .75), B, rot=(rad(-15), 0, 0))
    r.ell((0, 1.0, 1.7), (.28, .5, .6), B, rot=(rad(-30), 0, 0))
    r.ell((0, -.7, 1.75), (.4, .42, .45), B)
    r.ell((0, -.7, 2.2), (.07, .22, .2), RED); r.cone((0, -1.0, 1.75), (0, -1.35, 1.68), .12, .01, YEL); r.ell((0, -1.0, 1.5), (.06, .08, .12), RED)
    for s in (-1, 1):
        r.ell((s * .26, -.95, 1.85), (.05, .04, .05), mt["black"], segs=12)
        r.limb((s * .25, -.05, .6), (s * .25, -.1 + (.1 if alt and s > 0 else 0), .05), .07, .05, YEL)
        r.ell((s * .25, -.25, .04), (.14, .3, .04), YEL)
        r.ell((s * .6, 0, 1.25), (.15, .6, .45), B, rot=(rad(-10), 0, rad(s * 10)))

def crow(r, alt=False):
    mt = M(); B = mat("b", (.04, .04, .07), .35, 0, .4); Y = mat("y", (.25, .22, .2), .5)
    r.ell((0, 0, 1.2), (.55, .9, .55), B, rot=(rad(-20), 0, 0))
    r.ell((0, 1.0, 1.0), (.3, .6, .12), B, rot=(rad(-10), 0, 0))
    r.ell((0, -.75, 1.75), (.35, .4, .35), B)
    r.cone((0, -1.0, 1.75), (0, -1.6, 1.65), .17, .02, Y)
    for s in (-1, 1):
        r.ell((s * .2, -1.0, 1.85), (.05, .04, .05), mt["white"], segs=12)
        r.ell((s * .55, .1, 1.3 + (.25 if alt else 0)), (.12, .7, .4), B, rot=(rad(-10), 0, rad(s * (10 + (25 if alt else 0)))))
        r.limb((s * .2, 0, .7), (s * .2, 0, .05), .05, .04, Y)

# ================= obsazení snímků =================
def jobs():
    J = {}
    for i in range(8):
        J["venda_w%d" % i] = ("human", dict(phase=i * m.pi / 4 * 1.0 * 1, who="venda"), 68, 6.8)
    J["venda_i0"] = ("human", dict(idle=True, who="venda"), 38, 6.8)
    J["venda_i1"] = ("human", dict(idle=True, who="venda", blink=True), 38, 6.8)
    for i in (0, 1):
        J["septal_%d" % i] = ("pig", dict(who="septal", blink=bool(i), alt=bool(i)), 30, 6.8)
        J["bonifac_%d" % i] = ("pig", dict(who="bonifac", blink=bool(i), alt=bool(i)), 30, 8.2)
        J["ludva_%d" % i] = ("human", dict(idle=True, who="ludva", blink=bool(i)), 12, 6.8)
        J["kalous_%d" % i] = ("human", dict(idle=True, who="kalous", blink=bool(i)), 30, 6.8)
        J["zdenek_%d" % i] = ("quad", dict(kind="horse", alt=bool(i)), 78, 6.6)
        J["goat_%d" % i] = ("quad", dict(kind="goat", alt=bool(i)), 78, 4.6)
        J["ovce_%d" % i] = ("quad", dict(kind="sheep", alt=bool(i)), 78, 4.0)
        J["bozena_%d" % i] = ("hen", dict(white=True, alt=bool(i)), 70, 3.4)
        J["slepice_%d" % i] = ("hen", dict(white=False, alt=bool(i)), 70, 3.4)
        J["vrana_%d" % i] = ("crow", dict(alt=bool(i)), 65, 3.4)
    J["kalous_med"] = ("human", dict(idle=True, who="kalous", blink=True), 30, 6.8)
    J["hospodsky"] = ("human", dict(idle=True, who="hospodsky"), 20, 6.8)
    return J

FN = dict(human=human, pig=pig, quad=quad, hen=hen, crow=crow)

if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    which, outd, samples = a[0], a[1], int(a[2])
    J = jobs()
    names = list(J) if which == "all" else which.split(",")
    os.makedirs(outd, exist_ok=True)
    for n in names:
        fn, kw, ang, ortho = J[n]
        sc = reset(); r = R()
        FN[fn](r, **kw)
        r.face(ang)
        stage(ortho=ortho, target_z=ortho * .47)
        sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.42, .50, .72, 1)
        sc.world.node_tree.nodes["Background"].inputs[1].default_value = .45
        render(sc, os.path.join(outd, n + ".png"), 560, 760, samples)
