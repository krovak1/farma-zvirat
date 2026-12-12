"""Náhled místností: pozadí + sprity + hotspoty (kontrola po zapojení nových pozadí)."""
import json, sys, os
from PIL import Image, ImageDraw
R = os.path.join(os.path.dirname(__file__), '..', '..')
rooms = json.load(open(f'{R}/data/rooms.json')); rooms = rooms.get('rooms', rooms)
def tex(n): return Image.open(f'{R}/art/{n}.png').convert('RGBA')
def render(rid, hs=True, scale=1.0, flags=()):
    r = rooms[rid]; im = Image.new('RGBA',(960,470),(0,0,0,255))
    if 'sky_img' in r: im.alpha_composite(tex(r['sky_img']).resize((960,470)))
    im.alpha_composite(tex(r['bg_img']).resize((960,470), Image.LANCZOS))
    for s in r.get('sprites',[]):
        c = s.get('if','')
        if c and not ((c[1:] not in flags) if c.startswith('!') else (c in flags)): continue
        t = tex(s['frames'][0]); t = t.resize((t.width//2, t.height//2), Image.LANCZOS)
        im.alpha_composite(t, (round(s['x']-t.width/2), round(s['y']-t.height)))
    st = r.get('start',[100,430]); v = tex('venda_idle'); v = v.resize((v.width//2,v.height//2), Image.LANCZOS)
    if 'fg_img' in r: im.alpha_composite(tex(r['fg_img']).resize((960,470), Image.LANCZOS))
    im.alpha_composite(v,(round(st[0]-v.width/2), round(st[1]-v.height)))
    d = ImageDraw.Draw(im)
    if hs:
        w = r['walk']; d.rectangle([w[0],w[1],w[2],w[3]], outline=(0,255,255,255))
        for h in r.get('hotspots',[]):
            x,y,ww,hh = h['rect']; col = (255,40,40,255) if not h.get('if') else (255,200,0,255)
            d.rectangle([x,y,x+ww,y+hh], outline=col, width=2); d.text((x+2,y+2), h['id'], fill=(255,255,255,255))
            if h.get('walk_to'): wx,wy = h['walk_to']; d.ellipse([wx-3,wy-3,wx+3,wy+3], fill=(0,255,0,255))
    return im.convert('RGB')
if __name__ == '__main__':
    ids = sys.argv[1:] or list(rooms)
    for i in ids: render(i).save(f'/tmp/bgn/w/pv_{i}.png')
