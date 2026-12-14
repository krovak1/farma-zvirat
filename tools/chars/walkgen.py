"""Animace chůze pro postavy z jednoho obrázku: nohy (spodní část) se dělí na levou a pravou polovinu a kývou se okolo boků,
trup se kymácí. Výstup: art/<jmeno>_w0..w5.png.  python3 walkgen.py bonifac_0 bonifac 0.60 [0.5]"""
import sys, os, math
from PIL import Image
ART = os.path.join(os.path.dirname(__file__), '..', '..', 'art')
def make(src, out, hip=0.62, split=0.5, n=6, amp=8.0):
    im = Image.open(f'{ART}/{src}.png').convert('RGBA'); w, h = im.size
    hy = int(h * hip); sx = int(w * split)
    pad = 14
    for i in range(n):
        ph = 2 * math.pi * i / n
        canvas = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
        for side, (x0, x1) in enumerate(((0, sx), (sx, w))):
            leg = im.crop((x0, hy - 12, x1, h))
            ang = amp * math.sin(ph + side * math.pi)
            lift = max(0.0, math.cos(ph + side * math.pi)) * 5
            piv = (( (sx if side == 0 else sx) - x0) if False else (x1 - x0) / 2, 0)
            big = Image.new('RGBA', (leg.width * 3, leg.height * 2), (0, 0, 0, 0)); big.paste(leg, (leg.width, 0))
            r = big.rotate(ang, resample=Image.BICUBIC, center=(leg.width + piv[0], 12))
            canvas.alpha_composite(r, (x0 - leg.width + pad, hy - 12 + pad - int(lift)))
        bob = abs(math.sin(ph)) * 3
        body = im.crop((0, 0, w, hy + 2)).copy()
        body = body.rotate(math.sin(ph) * 1.5, resample=Image.BICUBIC, center=(w / 2, hy))
        canvas.alpha_composite(body, (pad, pad - int(bob)))
        canvas = canvas.crop((pad, pad - 4, pad + w, pad - 4 + h + 8))
        canvas.save(f'{ART}/{out}_w{i}.png')
    print(out, 'ok')
if __name__ == '__main__':
    make(sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]) if len(sys.argv) > 4 else 0.5)
