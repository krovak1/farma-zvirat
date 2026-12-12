# Malovaná pozadí (Gemini) → hra
Pozadí 12 lokací jsou hotové obrázky (art/<místnost>_bg.png, 1920x940). Skripty artgen je NEpřepisují (VSE.sh je nespouští).
- `clean.py`     – GrabCut maska + LaMa inpainting (vymazání postav z obrázků)
- `common.py`    – cesty ke zdrojům, cutout/erase pomocné funkce
- `build_all.py` – zapojení: pozadí + vystřižené stavové předměty (kámen, bedna, koberec, hrob, text hesel, mříže jako fg)
- `preview.py`   – náhled místností s hotspoty (`python3 preview.py [místnost]` → /tmp/bgn/w)
Sněm (`snem_bg`) zůstává ze starého generátoru – k němu nebyl malovaný obrázek.
