# Postavy z návrhu (cutout loutka)
`cut.py` vyřízne díly z koncept-listu (koncept_inspektor.jpg), `assemble.py <výstupní složka>` je poskládá a vyrenderuje
8 fází chůze + 3 klidové snímky (venda_walk_0..7, venda_idle, venda_idle2, venda_idle3) do art/.
Pro další postavy: nový koncept-list ve stejném stylu (díly zvlášť), upravit BOX v cut.py a SHIFT v assemble.py.

## Prasata (Bonifác = Napoleon, Šeptal = prase v buřince)
`python3 rigchar.py napoleon ../../art` / `python3 rigchar.py prase ../../art` (spouštět ze složky tools/rig).
Listy jsou v chars/, vyříznuté díly v chars/*_parts/, původní sprity v old/.
Všechny listy mají stejné rozložení dílů, takže další postava = jen nový list + položka v CHARS.

## Zvířata (kůň Zdeněk, ovce, slepice)
Z listů se vyřízne hlavní boční kresba: `python3 cutanimal.py <ovce|slepice|kun> ../../art` (ze složky tools/rig).
Druhý snímek je jen nádech (natažení o 1,8 %). Původní sprity jsou v old/.

## Lidé (Ludva, hospodský, Kalous = byznysák)
`python3 rigchar.py <ludva|hospodsky|byznysak> ../../art`. Hospodský má v ruce půllitr (recolor kalhot do indiga),
Kalous má variantu `kalous_med` (opilý: nakloněný, s pivem). Pak `mv art/hospodsky_0.png art/hospodsky.png`.

## Cyril (opilec)
`python3 rigchar.py opilec ../../art && rm ../../art/opilec_*` (jen kvůli dílům v chars/opilec_parts), pak z tools/artgen
`python3 akt4_cyril.py` složí spícího Cyrila v kůlně (art/cyril_0/1.png).
Hospodský se po vyrenderování ořízne na horní 80 % (stojí za pultem; sprite y=290).

## Koza Karla a slepice Božena
`python3 cutanimal.py koza ../../art` (řez + odstranění stínu mezi nohama, čárky od popisku).
`python3 cutanimal.py bozena ../../art` = oranžová slepice přebarvená na bílou (hřebínek, zobák, nohy zůstávají).

## Animace a stíny (v2)
Každá postava má 3 fáze dýchání (_0, _h, _1) a ve hře se přehrávají jako 0,h,1,h (period 0,45 s). Kalous opilý: kalous_med/medh/med2.
Stín pod postavou přidává shade.py (jednotný pro všechny). Horní paže jsou za trupem, aby nebyly vidět kloubové kotouče.

## Hlavní kresba místo loutky (v3, doporučeno)
Loutka (rigchar.py) vypadala rozstříhaně, proto se Venda, Bonifác, Šeptal, Ludva a hospodský řežou z hlavní kresby listu:
`python3 central.py <venda|napoleon|prase|ludva|hospodsky> ../../art` (odstraní popisky a vodicí čáry, přidá stín).
Venda: idle, dýchání, mrknutí a 8 snímků chůze (houpání + vlnění nohou). Sprity jsou kresleny čelem doprava.
Loutka zůstává u Kalouse (list má pozadí hospody) a u Cyrila.
