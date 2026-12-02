"""Procedurální 3D postavy v Blenderu (Cycles, CPU), renderované jako sprity s průhledným pozadím.
Použití: blender -b -P rig.py -- <pig|venda> <výstup.png> <vzorky>"""
import bpy, math, sys, time
from mathutils import Vector, Euler

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene

def mat(name, col, rough=.55, sss=0.0, sheen=0.0, spec=.4):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = (1.0, .35, .25)
    b.inputs["Subsurface Scale"].default_value = .1
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Sheen Weight"].default_value = sheen
    return m

class Rig:
    def __init__(self):
        bpy.ops.object.empty_add(location=(0, 0, 0)); self.root = bpy.context.object; self.cur = self.root
    def group(self, center):
        bpy.ops.object.empty_add(location=center); g = bpy.context.object; g.parent = self.root
        self.cur = g; return g
    def endgroup(self, scale):
        self.cur.scale = (scale, scale, scale); self.cur = self.root
    def _fin(self, o, m):
        bpy.ops.object.shade_smooth(); o.data.materials.append(m)
        o.parent = self.cur
        o.matrix_parent_inverse = self.cur.matrix_world.inverted()
        return o
    def ell(self, loc, scale, m, rot=(0, 0, 0), segs=40):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=segs // 2, location=loc)
        o = bpy.context.object; o.scale = scale; o.rotation_euler = Euler(rot)
        bpy.ops.object.transform_apply(scale=True, rotation=False)
        return self._fin(o, m)
    def limb(self, p0, p1, r0, r1, m):
        p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L = d.length
        bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=r0, radius2=r1, depth=L, location=(p0 + p1) / 2)
        o = bpy.context.object
        o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        self._fin(o, m)
        self.ell(p0, (r0, r0, r0), m, segs=24); self.ell(p1, (r1, r1, r1), m, segs=24)
    def face(self, deg):
        self.root.rotation_euler = Euler((0, 0, math.radians(deg)))

def stage(ortho=5.6, target_z=2.6, sun_energy=4.2):
    sc = bpy.context.scene
    bpy.ops.object.light_add(type='SUN', location=(4, -5, 6))
    sun = bpy.context.object; sun.data.energy = sun_energy; sun.data.color = (1.0, .74, .5); sun.data.angle = math.radians(7)
    sun.rotation_euler = Euler((math.radians(50), 0, math.radians(32)))
    bpy.ops.object.light_add(type='AREA', location=(-4, 4, 4))
    rim = bpy.context.object; rim.data.energy = 700; rim.data.color = (.8, .7, 1.0); rim.data.size = 4
    rim.rotation_euler = Euler((math.radians(-50), 0, math.radians(-135)))
    bpy.ops.object.light_add(type='AREA', location=(-3, -6, 2))
    fill = bpy.context.object; fill.data.energy = 150; fill.data.color = (.6, .75, 1.0); fill.data.size = 6
    fill.rotation_euler = Euler((math.radians(80), 0, math.radians(-30)))
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.60, .66, .88, 1); bg.inputs[1].default_value = .6
    bpy.ops.object.empty_add(location=(0, 0, target_z)); tgt = bpy.context.object
    bpy.ops.object.camera_add(location=(3.2, -9.0, 3.0)); cam = bpy.context.object
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho
    c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = False; sc.cycles.max_bounces = 4; sc.cycles.sample_clamp_indirect = 3.0
    sc.cycles.use_adaptive_sampling = True
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = -0.2
    return sc

def render(sc, path, w, h, samples):
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.cycles.samples = samples
    sc.render.filepath = path
    t = time.time(); bpy.ops.render.render(write_still=True); print("render %s %.1fs" % (path, time.time() - t), flush=True)

def build_pig(r, pose=0.0, hat=True):
    SKIN = mat("skin", (.94, .60, .57), .5, .6, 0, .5); SKIN_D = mat("skin_d", (.80, .42, .42), .55, .5)
    INNER = mat("inner", (.97, .58, .62), .6, .5); WHITE = mat("white", (.97, .97, .95), .25); BLACK = mat("black", (.02, .02, .03), .15)
    VEST = mat("vest", (.20, .27, .46), .85, 0, .7); SHIRT = mat("shirt", (.96, .94, .88), .85, 0, .5)
    TRS = mat("trs", (.14, .15, .22), .85, 0, .6); BROWN = mat("brown", (.32, .19, .11), .5); GOLD = mat("gold", (.9, .7, .2), .25, 0, 0, .8)
    HAT = mat("hat", (.12, .11, .15), .6); RED = mat("red", (.65, .12, .15), .6); BRW = mat("brw", (.32, .16, .16), .7)
    r.ell((0, 0, 2.55), (.82, .66, 1.02), VEST)
    r.ell((0, -.35, 3.0), (.30, .22, .60), SHIRT)
    for z in (3.0, 2.55, 2.1): r.ell((0, -.62, z), (.075, .04, .075), GOLD, segs=16)
    r.ell((0, -.05, 2.0), (.78, .68, .6), VEST)
    for x in (-.36, .36):
        r.limb((x, 0, 1.5), (x, 0, .35), .27, .23, TRS)
        r.ell((x, -.14, .16), (.31, .5, .17), BROWN)
    sw = math.sin(pose) * .25
    r.limb((-.85, 0, 3.35), (-1.05, -.08 + sw, 2.4), .22, .18, VEST); r.ell((-1.08, -.1 + sw, 2.15), (.2, .2, .2), SKIN)
    r.limb((.85, 0, 3.35), (1.15, -.5, 2.7), .22, .18, VEST); r.ell((1.22, -.6, 2.5), (.2, .2, .2), SKIN)
    r.ell((0, -.05, 3.85), (.36, .32, .3), SKIN)
    r.group((0, -.1, 4.42))
    r.ell((0, -.1, 4.42), (.66, .6, .6), SKIN)
    for s in (-1, 1):
        r.ell((s * .4, -.45, 4.3), (.27, .2, .25), SKIN)
        r.ell((s * .52, -.05, 4.88), (.26, .08, .34), SKIN_D, rot=(math.radians(10), math.radians(s * 20), math.radians(s * -25)))
        r.ell((s * .52, -.12, 4.87), (.16, .04, .23), INNER, rot=(math.radians(10), math.radians(s * 20), math.radians(s * -25)))
        r.ell((s * .25, -.57, 4.58), (.15, .08, .16), WHITE)
        r.ell((s * .24, -.64, 4.58), (.075, .03, .085), BLACK, segs=24)
        r.ell((s * .22, -.67, 4.63), (.022, .012, .022), WHITE, segs=8)
        r.ell((s * .25, -.58, 4.72), (.17, .09, .06), SKIN_D, rot=(0, math.radians(s * 12), 0))
        r.ell((s * .25, -.58, 4.8), (.18, .05, .04), BRW, rot=(0, math.radians(s * -10), 0))
    r.ell((0, -.66, 4.25), (.32, .27, .22), INNER)
    r.ell((-.11, -.9, 4.25), (.06, .03, .085), BLACK, segs=16); r.ell((.11, -.9, 4.25), (.06, .03, .085), BLACK, segs=16)
    r.ell((0, -.62, 4.0), (.18, .06, .05), SKIN_D)
    if hat:
        r.ell((0, -.1, 4.95), (.78, .72, .08), HAT); r.ell((0, -.1, 5.28), (.5, .46, .36), HAT); r.ell((0, -.1, 5.07), (.52, .48, .09), RED)
    r.endgroup(1.3)

def build_venda(r, phase=0.0, idle=False):
    m = math
    SKIN = mat("skin", (.93, .70, .55), .5, .5, 0, .45); SKIN_D = mat("skin_d", (.80, .56, .44), .55, .4)
    WHITE = mat("white", (.97, .97, .95), .25); BLACK = mat("black", (.02, .02, .03), .15)
    SHIRT = mat("shirt", (.93, .40, .15), .8, 0, .7); JEANS = mat("jeans", (.14, .22, .42), .85, 0, .6)
    SHOE = mat("shoe", (.96, .96, .98), .5); SOLE = mat("sole", (.78, .18, .18), .6); PACK = mat("pack", (.25, .38, .22), .85, 0, .6)
    HAIR = mat("hair", (.28, .17, .10), .45, 0, .3); BRW = mat("brw", (.22, .13, .09), .7)
    hip = (0, 0, 2.45); bob = 0 if idle else abs(m.sin(phase)) * .06
    for side, ph in ((-.30, phase + m.pi), (.30, phase)):
        a = 0 if idle else .55 * m.sin(ph); kb = 0 if idle else .7 * max(0, m.cos(ph))
        h = (side, 0, hip[2] - bob); k = (side, -1.25 * m.sin(a), h[2] - 1.25 * m.cos(a)); a2 = a - kb
        f = (side, k[1] - 1.2 * m.sin(a2), k[2] - 1.2 * m.cos(a2))
        f = (f[0], f[1], max(f[2], .22))
        r.limb(h, k, .33, .27, JEANS); r.limb(k, f, .27, .22, JEANS)
        r.ell((side, f[1] - .22, f[2] - .08), (.36, .66, .27), SHOE); r.ell((side, f[1] - .22, f[2] - .27), (.37, .67, .07), SOLE)
    r.ell((0, 0, 3.5 - bob), (.72, .46, .92), SHIRT)
    r.ell((0, .42, 3.55 - bob), (.52, .24, .72), PACK)
    for side, ph in ((-.82, phase), (.82, phase + m.pi)):
        a = 0 if idle else -.5 * m.sin(ph)
        sh = (side, 0, 4.25 - bob); el = (side * 1.08, -1.0 * m.sin(a) * .8, sh[2] - 1.05 * m.cos(a)); hd = (side * 1.1, el[1] - .5 * m.sin(a + .5), el[2] - .95)
        r.limb(sh, el, .24, .2, SHIRT); r.limb(el, hd, .2, .16, SKIN); r.ell(hd, (.2, .2, .2), SKIN)
    r.ell((0, -.02, 4.75 - bob), (.2, .18, .3), SKIN_D)
    hy = 5.3 - bob
    r.group((0, -.05, hy))
    r.ell((0, -.05, hy), (.6, .54, .62), SKIN)
    r.ell((0, -.1, hy + .32), (.64, .58, .42), HAIR); r.ell((.12, -.4, hy + .52), (.34, .28, .2), HAIR, rot=(m.radians(-20), 0, 0))
    for s in (-1, 1):
        r.ell((s * .6, -.05, hy - .02), (.1, .08, .17), SKIN)
        r.ell((s * .22, -.5, hy + .02), (.13, .07, .15), WHITE); r.ell((s * .22, -.56, hy + .02), (.065, .03, .075), BLACK, segs=24)
        r.ell((s * .2, -.59, hy + .06), (.02, .01, .02), WHITE, segs=8)
        r.ell((s * .22, -.52, hy + .2), (.17, .05, .035), BRW, rot=(0, m.radians(s * -8), 0))
    r.ell((0, -.58, hy - .12), (.1, .13, .12), SKIN_D); r.ell((0, -.5, hy - .36), (.2, .07, .045), mat("mouth", (.65, .30, .30), .6))
    r.endgroup(1.3)

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    which, out, samples = args[0], args[1], int(args[2])
    sc = reset(); r = Rig()
    if which == "pig": build_pig(r)
    elif which == "venda": build_venda(r, phase=1.0)
    r.face(40)
    stage(ortho=6.8, target_z=3.2)
    render(sc, out, 560, 760, samples)
