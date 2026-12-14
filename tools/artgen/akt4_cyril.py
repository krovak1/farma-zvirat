"""Cyril (opilec z konceptu) spí v otevřené kůlně: interiér (A) + postava z riggu + stůl s příslušenstvím (C).
Spouštět z tools/artgen po `python3 ../rig/rigchar.py opilec ../../art` (kvůli chars/opilec_parts)."""
import os
from akt4_lib import *
from PIL import Image
ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
PARTS = os.path.join(ROOT, 'tools', 'rig', 'chars', 'opilec_parts')
SIZE = (180, 192)

def layer_a():
    c = Cv(90, 96, 8)
    c.rect(2, 6, 70, 86, ((34, 26, 22), (56, 42, 32)))
    c.poly([(2, 6), (72, 6), (72, 30), (2, 20)], (20, 14, 12), alpha=.5)
    c.rect(6, 22, 24, 2.4, (110, 78, 50)); c.rect(10, 12, 3, 10, (180, 190, 196)); c.ell(20, 17, 5, 5, (150, 110, 70)); c.rect(24, 14, 4, 8, (200, 60, 60))
    c.glow(58, 40, 36, (255, 190, 100), .5, 1.6); c.rect(56, 30, 4, 12, (60, 50, 44)); c.ell(58, 42, 5, 6, (255, 214, 120))
    return c

def layer_c(frame):
    c = Cv(90, 96, 8)
    c.shadow([(8, 86), (70, 86), (80, 92), (14, 92)], 0, 0, 2, .5, (8, 6, 6))
    c.rect(6, 60, 66, 7, ((160, 118, 76), (118, 84, 52)), tex=.2)
    for x in (10, 64): c.rect(x, 66, 5, 24, (96, 66, 42))
    c.rect(6, 60, 66, 1.4, (214, 176, 126), alpha=.7)
    c.rect(60, 46, 7, 14, ((96, 140, 96), (60, 96, 64))); c.rect(62, 40, 3, 7, (96, 140, 96)); c.rect(62, 38, 3, 2, (170, 50, 50)); c.rect(61, 50, 5, 5, (240, 230, 200))
    c.rect(16, 52, 9, 8, (232, 226, 205)); c.ell(20.5, 52, 4.5, 1.6, (255, 250, 232)); c.rect(24.5, 54, 3.6, 4, (210, 200, 170))
    for k, (x, y, sz) in enumerate(((62, 22, 7), (68, 14, 9), (74, 6, 11))):
        c.text(x, y - frame * 2, "z", sz, (246, 246, 255))
    return c

def part(n): return Image.open(os.path.join(PARTS, n + '.png')).convert('RGBA')

def figure(frame):
    """Spící horní polovina těla: trup, hlava nachýlená na ruce."""
    s = 0.62
    torso, head = part('torso'), part('head')
    tw = int(torso.width * s); torso = torso.resize((tw, int(torso.height * s)), Image.LANCZOS)
    head = head.resize((int(head.width * s), int(head.height * s)), Image.LANCZOS)
    cv = Image.new('RGBA', SIZE, (0, 0, 0, 0))
    b = frame * 2
    tx, ty = 72 - tw // 2, 88 + b
    torso = torso.crop((0, 0, torso.width, 124 - ty + 2))
    cv.alpha_composite(torso, (tx, ty))
    hr = head.rotate(24, resample=Image.BICUBIC, expand=True, center=(head.width * .5, head.height * .9))
    cv.alpha_composite(hr, (int(72 - hr.width / 2 - 4), int(ty - hr.height + 40 + b)))
    return cv

def arms(frame):
    """předloktí položená na stole před trupem"""
    cv = Image.new('RGBA', SIZE, (0, 0, 0, 0))
    s = 0.62
    for k, (x, rot) in (('larm_l', (26, 80)), ('larm_r', (64, -80))):
        im = part(k); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS).rotate(rot, expand=True, resample=Image.BICUBIC)
        cv.alpha_composite(im, (x, 108))
    return cv

if __name__ == '__main__':
    out = os.path.join(ROOT, 'art')
    for f in (0, 1):
        A = layer_a(); A.save('/tmp/_a.png', SIZE); C = layer_c(f); C.save('/tmp/_c.png', SIZE)
        im = Image.open('/tmp/_a.png').convert('RGBA')
        im.alpha_composite(figure(f)); C_im = Image.open('/tmp/_c.png').convert('RGBA')
        # stůl přes trup; předloktí na stůl
        im.alpha_composite(C_im); im.alpha_composite(arms(f))
        im.save(os.path.join(out, 'cyril_%d.png' % f)); print('cyril', f)
