"""Zapojení malovaných pozadí (Gemini) do hry: pozadí 1920x940 + vystřižené stavové předměty.
Spuštění: python3 build_all.py [místnost ...]   (bez argumentu = vše)"""
from common import *
from PIL import Image, ImageDraw, ImageFont
FS = '/usr/share/fonts/truetype/dejavu/'
def font(sz, bold=False, it=False):
    n = 'DejaVuSerifCondensed-Bold.ttf' if bold else ('DejaVuSansCondensed-Oblique.ttf' if it else 'DejaVuSansCondensed.ttf'); return ImageFont.truetype(FS+n, sz)
def save_sprite(name, im): im.save(f'{ART}/{name}.png')
def out(room, img): save_bg(room, img); print('bg', room, flush=True)

def mlynv():
    img = load('mlynv')
    rough = ell_mask(img.shape, [(1262,1103,250,64),(1262,1152,250,62)]); rough[1103:1152,1012:1512] = 255
    m = refine(img, rough, None)
    st, anc = cutout(img, m)
    save_sprite('mlynv_kamen', st); save_sprite('mlynv_kamen2', st)
    shadow = cv2.dilate(m, np.ones((61,61),np.uint8)); shadow[:1100]=np.where(shadow[:1100]>0,m[:1100],0)
    img2 = erase(img, shadow, 4)
    out('mlynv', img2)
    # poklop pod kamenem (2x textura)
    w,h = 330,96; p = Image.new('RGBA',(w,h),(0,0,0,0)); d = ImageDraw.Draw(p)
    d.polygon([(28,10),(w-28,10),(w-4,h-6),(4,h-6)], fill=(70,44,26,255), outline=(30,18,10,255))
    for i in range(1,5):
        x0 = 28+(w-56)*i/5; x1 = 4+(w-8)*i/5; d.line([(x0,10),(x1,h-6)], fill=(40,25,14,255), width=3)
    d.ellipse([w//2-16,h//2-6,w//2+16,h//2+12], outline=(170,170,175,255), width=5)
    d.rectangle([w//2-8,h//2-12,w//2+8,h//2-4], fill=(120,120,125,255))
    save_sprite('mlynv_poklop', p)
    print('mlynv kamen anchor', anc)
    return anc

def sypka():
    img = load('sypka')
    rough = np.zeros(img.shape[:2],np.uint8); rough[1000:1122,1625:1822] = 255
    m = refine(img, rough, None, 10)
    cr, anc = cutout(img, m)
    save_sprite('bedna_closed', cr)
    w,h = cr.size; op = Image.new('RGBA',(w, h+int(h*.55)),(0,0,0,0)); d = ImageDraw.Draw(op)
    op.alpha_composite(cr,(0,int(h*.55)))
    # tmavý otvor + víko + vejce
    top = int(h*.55)
    d.polygon([(8,top+4),(w-8,top+4),(w-14,top+22),(14,top+22)], fill=(40,25,12,255))
    for i,x in enumerate(range(26,w-30,32)):
        d.ellipse([x,top-10-(i%2)*6,x+26,top+14-(i%2)*6], fill=(250,246,235,255), outline=(120,110,90,255))
    d.polygon([(14,top-6),(w-14,top-6),(w-30,2),(30,2)], fill=(176,120,60,255), outline=(70,40,18,255), width=2)
    save_sprite('bedna_open', op)
    img2 = erase(img, m, 14)
    out('sypka', img2); print('bedna anchor', anc, cr.size, op.size)

def kancelar():
    img = load('kancelar')
    rough = np.zeros(img.shape[:2],np.uint8)
    cv2.fillPoly(rough,[np.array([(620,1095),(820,1005),(930,1005),(990,1050),(975,1085),(800,1175),(700,1195),(605,1195)])],255)
    m = refine(img, rough, None, 12)
    rg, anc = cutout(img, m); save_sprite('rug_moved', rg)
    img2 = erase(img, m, 12); out('kancelar', img2)
    # rovný koberec přes poklop
    ys,xs = np.where(m>0); patch = img[1030:1110, 780:900]  # červená tkanina
    patch = img[1035:1095, 800:880]
    tile = np.tile(patch,(4,5,1))[:300,:420]
    W,H = 560,160; X0,Y0 = 955,1085
    poly = np.array([(55,0),(W-55,0),(W,H),(0,H)])
    canvas = np.zeros((H,W,3),np.uint8); canvas[:] = cv2.resize(tile,(W,H)); 
    msk = np.zeros((H,W),np.uint8); cv2.fillPoly(msk,[poly],255)
    cv2.polylines(canvas,[poly],True,(25,20,60),5)               # tmavý obrys (BGR)
    for yy,inset in ((22,50),(H-24,8)):                          # zlaté pruhy
        cv2.line(canvas,(int(inset+ (55-inset*55/ (H or 1)) *0),yy),(W-int(inset),yy),(110,170,215),6)
    for i in range(8,W-8,24): cv2.line(canvas,(i,H-6),(i,H+2),(110,170,215),3)
    for i,x in enumerate(range(110,W-100,70)):
        cv2.drawMarker(canvas,(x,H//2),(110,170,215),cv2.MARKER_DIAMOND,34,4)
    a = cv2.GaussianBlur(msk,(0,0),1.2)
    rgba = np.dstack([cv2.cvtColor(canvas,cv2.COLOR_BGR2RGB),a])
    im = Image.fromarray(rgba,'RGBA'); im = im.resize((round(W*K),round(H*K)),Image.LANCZOS); save_sprite('rug', im)
    print('rug_moved anchor', anc, 'rug center', (X0+W/2)*K/2/K, (Y0+H))

def stodola():
    img = load('stodola')
    x0,y0,x1,y1 = 268,508,650,812
    g = cv2.cvtColor(img[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY)
    tm = np.zeros(img.shape[:2],np.uint8); tm[y0:y1,x0:x1] = (g<150).astype(np.uint8)*255
    tm = cv2.dilate(tm,np.ones((7,7),np.uint8))
    img2 = clean(img, tm); out('stodola', img2)
    W,H = round((x1-x0)*K), round((y1-y0)*K)
    def txt(lines, name, colors):
        p = Image.new('RGBA',(W,H),(0,0,0,0)); d = ImageDraw.Draw(p); y = 8
        for i,l in enumerate(lines):
            f = font(18,True) if i==0 else font(16,False,True); d.text((10,y),l,font=f,fill=colors.get(i,(62,42,30,255))); y += 30 if i==0 else 27
        save_sprite(name,p)
    txt(['HESLA FARMY (psal Ludva)','1. Farma patří těm, kdo na ní dřou.','2. Žádné zvíře není víc než jiné.','3. Kdo píše hesla, píše dějiny,','    tak čtěte, co tu stálo dřív.','7. Zmizím-li, hledejte pod kobercem','    v kanceláři. Ludva.'],'hesla_old',{5:(150,30,30,255),6:(150,30,30,255)})
    txt(['HESLA FARMY ZLATÝ KLAS','1. Výběr rozhoduje, ostatní souhlasí.','2. Co není zakázáno, povolí výběr.','3. Všichni jsou si rovni,','    jen někdo více dohlíží.','4. Práce je radost. Radost je povinná.','5. Farmář odjel. Neptejte se.'],'hesla_new',{})
    print('hesla sprite bottom-center stage', ((x0+x1)/2*K/2/K, y1*K/2/K), (W,H))

def sklep():
    img = load('sklep')
    hsv = cv2.cvtColor(img,cv2.COLOR_BGR2HSV)
    x0,y0,x1,y1 = 1535,275,2400,925
    sel = np.zeros(img.shape[:2],np.uint8)
    reg = hsv[y0:y1,x0:x1]; s=reg[...,1]; v=reg[...,2]
    sel[y0:y1,x0:x1] = ((s<70)&(v>70)).astype(np.uint8)*255
    sel = cv2.morphologyEx(sel, cv2.MORPH_OPEN, np.ones((3,3),np.uint8))
    # rám a zámek + mříže: vše kovové uvnitř obdélníku klece
    a = cv2.GaussianBlur(sel,(0,0),1.0)
    rgba = np.dstack([cv2.cvtColor(img,cv2.COLOR_BGR2RGB),a])
    full = np.zeros((img.shape[0],img.shape[1],4),np.uint8); full[y0:y1,x0:x1] = rgba[y0:y1,x0:x1]
    fg = Image.fromarray(full,'RGBA').resize((1920,940),Image.LANCZOS); fg.save(f'{ART}/sklep_fg.png')
    out('sklep', img)

def kaple():
    img = load('kaple'); out('kaple', img)
    W,H = 380,130; p = Image.new('RGBA',(W,H),(0,0,0,0)); d = ImageDraw.Draw(p)
    d.ellipse([0,34,W,H-2], fill=(104,66,38,255), outline=(40,24,14,255), width=3)
    d.ellipse([60,28,W-60,H-30], fill=(24,14,9,255), outline=(70,42,24,255), width=4)
    d.polygon([(120,52),(W-130,46),(W-120,64),(130,70)], fill=(92,60,34,255), outline=(30,18,10,255))
    d.ellipse([16,44,70,66], fill=(124,84,50,255)); d.ellipse([W-76,46,W-16,70], fill=(124,84,50,255))
    save_sprite('kaple_hrob_dug', p)
    for n in ('cyril_0','cyril_1'):
        c = Image.open(f'{ART}/{n}.png') if os.path.exists(f'{ART}/{n}_orig.png')==False else Image.open(f'{ART}/{n}_orig.png')
        if not os.path.exists(f'{ART}/{n}_orig.png'): c.save(f'{ART}/{n}_orig.png')
        c = c.resize((150,160), Image.LANCZOS); save_sprite(n, c)

def chlev():
    img = load('chlev')
    x0,y0,x1,y1 = 1060,548,1290,592
    g = cv2.cvtColor(img[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY); tm = np.zeros(img.shape[:2],np.uint8)
    tm[y0:y1,x0:x1] = (g<150).astype(np.uint8)*255; tm = cv2.dilate(tm,np.ones((7,7),np.uint8))
    img2 = clean(img, tm)
    pil = Image.fromarray(cv2.cvtColor(img2,cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil)
    d.text((1076,551),'(ovce jsou pro)',font=ImageFont.truetype(FS+'DejaVuSerif.ttf',28),fill=(70,45,35))
    out('chlev', cv2.cvtColor(np.array(pil),cv2.COLOR_RGB2BGR))

def simple(room): out(room, load(room))

if __name__ == '__main__':
    todo = sys.argv[1:] or ['mlynv','sypka','kancelar','stodola','sklep','kaple','chlev','mlyn','sklipek','rozcesti','dvorek','hospoda']
    for r in todo:
        f = globals().get(r)
        (f() if f and r not in ('simple',) else simple(r))
