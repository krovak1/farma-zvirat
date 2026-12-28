# Farma zvířat

[![Kontrola](https://github.com/krovak1/farma-zvirat/actions/workflows/check.yml/badge.svg)](https://github.com/krovak1/farma-zvirat/actions/workflows/check.yml)
[![Vydání](https://img.shields.io/github/v/release/krovak1/farma-zvirat)](https://github.com/krovak1/farma-zvirat/releases/latest)

## Stažení
Hotové balíčky jsou na stránce [Releases](https://github.com/krovak1/farma-zvirat/releases/latest):
- **Windows:** `farma-zvirat_<verze>_setup.exe` (instalátor) nebo `farma-zvirat_<verze>_windows_x64.zip` (stačí rozbalit a spustit `farma-zvirat.exe`)
- **Android:** `farma-zvirat_<verze>_android.apk` (arm64, povol instalaci z neznámých zdrojů). Na dotykovém displeji je tlačítko „Prohlédnout“ – nahrazuje pravé tlačítko myši.
- **Debian / Ubuntu:** `sudo apt install ./farma-zvirat_<verze>_amd64.deb`
- **Fedora / openSUSE:** `sudo dnf install ./farma-zvirat-<verze>-1.x86_64.rpm`

## Vydání nové verze
`git tag v2.0.1 && git push origin v2.0.1` – GitHub Actions (`.github/workflows/release.yml`) hru exportuje a na Releases nahraje EXE, instalátor, DEB a RPM.
Lokálně: `VERSION=2.0.1 GODOT=/cesta/k/godot ./packaging/build_all.sh` (Godot 4.3 + export šablony).

Open-source detektivní point-and-click adventura v Godot 4.3+ (GDScript), volně inspirovaná
knihou Farma zvířat. Příběh, postavy, grafika i texty jsou původní. Osnova: `docs/PRIBEH.md`. Grafika se generuje skripty v `tools/artgen/` (Python + Pillow + numpy: `python3 dvorek.py`, `python3 sprites.py`)
do složky `art/`. Všechny tři místnosti jsou malované.

## Spuštění
1. Nainstaluj Godot 4.3 nebo novější (godotengine.org, případně `flatpak install org.godotengine.Godot`).
2. Importuj `project.godot` a spusť (F5).

## Ovládání
- Levé tlačítko: jít / použít. Pravé tlačítko: prohlédnout.
- Klik na předmět v inventáři ho vybere, pak klikni na cíl. Pravý klik na předmět = popis.
- Mezerník / klik posune text, v dialogu volíš myší nebo klávesami 1–4.
- Uložit / Načíst: tlačítka vpravo dole. F1: zobrazí aktivní oblasti (debug).

## Struktura
- `scripts/Main.gd` – engine (kreslení, pohyb, hotspoty, inventář, dialogy, interpret akcí)
- `scripts/GameState.gd` – stav hry, podmínky, ukládání
- `art/` – hotové PNG (pozadí, postavy, sprity), `tools/artgen/` – generátor grafiky
- `data/rooms.json` – místnosti (tvary, hotspoty, akce), `items.json` – předměty, `dialogs.json` – dialogy

## Akce v datech
`say`, `set`, `unset`, `give`, `take_away`, `hide`, `show`, `if` (then/else), `goto` (at), `dialog`, `walk`, `end`.
Podmínky: `flag`, `!flag`, `item:id`, `!item:id`.

## Hra (akt I až III, tři konce)
Osm místností (dvůr, stodola, kancelář výboru, sklep, chlév, hospoda, sýpka, sál valné hromady). Postup v `docs/POSTUP.md`. Dříve bylo hotových: dvůr, stodola, kancelář výboru, sklep, chlév a sál valné hromady. Akt I: schránka → hrábě → studna → hadr → smazat nová hesla
ve stodole → koberec v kanceláři → poklop. Akt II: Ludva ve sklepě, naučit ovce hesla, najít pravou knihu v chlévě,
pak se na dvoře objeví Bonifác. Akt III: valná hromada se třemi konci (pravda, dohoda, kariéra). Grafika je generovaná skripty v `tools/artgen/` (`build_art.sh`), zadání pro ruční nebo AI grafiku je v `docs/ART_BRIEF.md`.

## Dabing
Nejlépe zní Edge TTS: `tools/dabing/edge.sh` (potřebuje internet) vygeneruje `.mp3`, která mají ve hře přednost před `.ogg`.

V balíčku je hotový dabing (199 řádků, asi 21 minut, `audio/voice/`): český neuronový hlas Piper „Jirka“, každé postavě upravená výška
a tempo (`data/voices.json`). Vyrobil ho `tools/dabing/generate_neural.py` (offline, `pip install "sherpa-onnx==1.12.26" numpy`, potřebuje ffmpeg,
model stáhne sám). Hra pro každý řádek hledá `audio/voice/<id>.ogg` (nebo `.mp3`), a když chybí, použije český hlas systému. Tlačítko „Hlas“ vpravo dole
ho vypíná. `<id>` = prvních 10 znaků md5 z „postava|text“.
- **Skuteční herci**: `python tools/dabing/lines.py` vytvoří `data/lines.csv` (id, postava, text). Nahrané soubory pojmenuj podle `id`
  a dej do `audio/voice/` (ogg nebo mp3), přepíšou syntetický hlas.
- **Jiné hlasy**: `generate_voices.py` (Microsoft Edge TTS, cs-CZ Antonín a Vlasta, potřebuje internet) nebo `generate_espeak.py` (robotický záložní hlas).
- Po změně textu v datech spusť `generate_neural.py` znovu, dogeneruje jen nové řádky.

## Balíčky DEB a RPM
1. Nainstaluj Godot 4.3+ (standardní verze) a export šablony (Editor > Manage Export Templates > Download), otevři projekt jednou v editoru (naimportuje obrázky a zvuky).
2. Export hry do jednoho souboru: `GODOT=/cesta/k/godot ./packaging/export.sh` (nebo v editoru Projekt > Exportovat > Linux, cíl `build/farma-zvirat.x86_64`).
3. `VERSION=2.0.1 ./packaging/build_deb.sh` (potřebuje `dpkg-deb`; na Fedoře `sudo dnf install dpkg`) -> `build/farma-zvirat_2.0.1_amd64.deb`
4. `VERSION=2.0.1 ./packaging/build_rpm.sh` (potřebuje `sudo dnf install rpm-build`) -> `build/farma-zvirat-2.0.1-1.x86_64.rpm`
Instalace: `sudo dnf install ./build/farma-zvirat-2.0.1-1.x86_64.rpm` nebo `sudo apt install ./build/farma-zvirat_2.0.1_amd64.deb`. Spuštění: `farma-zvirat` nebo ikona v menu.

## Licence
Kód MIT. Vlastní assety dle volby autora.

## Android – poznámky
APK se podepisuje vlastním klíčem z tajných proměnných GitHubu (`PODPIS_P12`, `PODPIS_HESLO`), v repozitáři klíč není. Verze 2.0.0 a starší měly jiný podpis, proto je potřeba je před instalací novější jednou odinstalovat.

## Verze 2.0
- Úvodní menu (Nová hra / Pokračovat / Nastavení / Konec), intro a tři outra (Pravda, Dohoda, Kariéra) + titulky.
- Akt IV „Za humny“: rozcestí, kaple s hřbitůvkem, sklípek, větrný mlýn (venku i uvnitř), 6 nových předmětů, nový dialog (Cyril).
- Motivy z Orwellovy Farmy zvířat: větrný mlýn, Sedm přikázání, „rovnější“ zvířata. Finále vyžaduje i Sedm přikázání a Knihu jízd.
- Moravský nádech a černý humor v textech (nutná korektura rodilým mluvčím).
- Nové repliky nemají hlas: spusťte `tools/dabing/edge.sh` pro dohrání dabingu.
- Tlačítko Nápověda (data/hints.json) a skryté čtvrté zakončení „Mlýn stojí“ (po získání Knihy jízd).
- Polní cesta „Za humna“ je vidět na dvoře a odemyká se po odhalení hesel ve stodole. `tools/simulate.py` ověří, že jdou dosáhnout všechny místnosti a konce.
- Akt IV má nově nakreslenou grafiku (tools/artgen/akt4_*.py, build: akt4_build.sh) a posuvný inventář.

**Rychle:** `./VSE.sh` (Linux/macOS) nebo `VSE.bat` (Windows) – dabing, kontrola, push a vydání na jedno spuštění.
