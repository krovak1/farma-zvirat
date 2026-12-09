# Zadání pro ruční nebo AI grafiku

Hra používá vrstvy v PNG. Každý soubor v `art/` lze nahradit lepší kresbou **se stejným názvem a stejným poměrem stran**; engine ho
načte beze změny kódu (obrázky se ve hře zobrazují v poloviční velikosti, tj. 1920x940 px = scéna 960x470).
Postavy a předměty musí mít průhledné pozadí, stojí „nohama“ na spodním okraji obrázku (u Vendy 154/160 výšky).

## Styl (návrh promptu pro generátor nebo zadání ilustrátorovi)
Ručně malovaná česká venkovská adventura, černý humor, jižní Morava v létě. Teplé barvy, měkké světlo, jemná textura plátna,
čitelné siluety, tenký tmavý obrys u postav, pozadí bez obrysů. Perspektiva čelní, pohled lehce shora (jako Machinarium, Samorost, Broken Sword).
Všechny postavy ve stejném stylu a stejném měřítku (Venda ≈ 135 px na výšku při 960x470).

## Soubory
| soubor | rozměr (px) | co to je |
|---|---|---|
| `dvorek_bg.png` | 1920x940 | Dvůr farmy: chalupa vlevo (dveře uprostřed, dvě okna), studna uprostřed, ořešák vpravo, schránka vlevo, cedule vpravo. Průhledná obloha. |
| `dvorek_sky.png` | 1920x940 | Obloha s gradientem (celá plocha, bez průhlednosti). |
| `dvorek_clouds.png` | 1920x400 | Pruh mraků, musí jít zacyklit vodorovně (délka 2x šířka scény, 1920x400). |
| `dvorek_fg.png` | 1920x940 | Popředí: tráva a květiny u spodního okraje, průhledné. |
| `stodola_bg.png` | 1920x940 | Červená stodola, vlevo bílá tabule na hesla (96,188 až 330,316 ve hře), uprostřed velká vrata. |
| `kancelar_bg.png` | 1920x940 | Kancelář: police vlevo, skříň, portrét kance, stůl, okno vpravo, dveře vlevo. V podlaze poklop (398..518,402..452). |
| `sklep_bg.png` | 1920x940 | Klenutý sklep, schody vlevo, police a sudy, vpravo cela. Mříže jsou zvlášť (sklep_fg). |
| `sklep_fg.png` | 1920x940 | Jen železné mříže cely, průhledné. |
| `chlev_bg.png` | 1920x940 | Interiér chléva se slámou, výjezd vlevo, hromada slámy uprostřed. |
| `hospoda_bg.png` | 1920x940 | Hospoda: dveře vlevo, tabule s jídelníčkem, barový pult vpravo, stoly. |
| `sypka_bg.png` | 1920x940 | Interiér sýpky: přihrádky na obilí, váha, žebřík. |
| `snem_bg.png` | 1920x940 | Sál valné hromady: pódium s pultem, transparent, vlaječky. |
| `venda_walk_0.png` | 200x320 | Venda (inspektor, mladý muž, oranžové tričko, džíny, batoh) v cyklu chůze doprava, 8 snímků venda_walk_0..7. Nohy na dolním okraji, střed kolem x=100. |
| `venda_idle.png` | 200x320 | Venda stojí (idle) a venda_idle2 (lehký nádech). |
| `septal_0.png` | 220x300 | Šeptal, prase v buřince, vestě a brýlích, drží podložku (2 snímky). |
| `bonifac_0.png` | 240x340 | Bonifác, kanec v zeleném kabátě, šerpa, cylindr, hůl (2 snímky). |
| `zdenek_0.png` | 340x260 | Zdeněk, kůň s chomoutem, hlava dole (2 snímky). |
| `goat_0.png` | 220x180 | Koza Karla, bílá, rohy a vous (2 snímky). |
| `ludva_0.png` | 200x270 | Ludva, starší farmář, kšandy, knír, kšiltovka, pohled zepředu (2 snímky). |
| `ovce_0.png` | 140x128 | Ovce (2 snímky: stojí, pase se). |
| `kalous_0.png` | 200x300 | Dr. Kalous, hotelový agent v obleku, aktovka u nohou (kalous_0/1, kalous_med = zavřené oči). |
| `hospodsky.png` | 180x200 | Hospodský za pultem, jen horní polovina těla. |
| `bozena_0.png` | 140x140 | Slepice Božena, bílá (2 snímky), slepice_0/1 je hnědá. |
| `vrana_0.png` | 100x112 | Vrána na komíně (2 snímky). |
| `bedna_closed.png` | 160x120 | Bedna s nápisem HOTEL zavřená/otevřená (bedna_open, uvnitř vejce). |
| `hesla_new.png` | 468x248 | Text hesel výboru na tabuli (průhledné, 468x248 px). |
| `hesla_old.png` | 468x248 | Ludvův starý rukopis hesel (průhledné, 468x248 px). |
| `rug.png` | 600x200 | Koberec v kanceláři a rug_moved = odsunutý. |
| `rake.png` | 220x60 | Hrábě ležící na zemi. |
| `hadr.png` | 80x80 | Hadr na plotě. |
| `shadow.png` | 200x60 | Měkký stín pod postavou (průhledný). |

## Jak vyměnit
1. Nahraď soubor v `art/` (stejné jméno).
2. Pokud nechceš moje dokončovací filtry, nespouštěj `tools/artgen/build_art.sh` (přepsal by `art/`), jen soubory ručně nahraď.
3. Pro animace chůze potřebuje Venda všech 8 snímků `venda_walk_0..7` a `venda_idle`, `venda_idle2`.

## Generování vlastním skriptem
`tools/artgen/build_art.sh` vyrobí všechno od nuly (Python, Pillow, numpy, scipy): surová kresba do `art_raw/`, hotová do `art/`.

## Aktuální stav grafiky
- Postavy jsou 2D (generátory v `tools/artgen/`); kůň Zdeněk (`kun.py`) a koza Karla (`koza.py`) jsou překreslené plynulými křivkami.
- 3D varianta postav (Blender) je ponechaná jako experiment v `tools/art3d/` (`chars.py` + `fit3d.py`), ve hře se nepoužívá.
- Ikony inventáře (`art/icon_<id>.png`) generuje `tools/artgen/icons.py`; každý předmět v `items.json` musí mít ikonu.
