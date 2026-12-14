"""Vygeneruje ukázky mužských hlasů XTTS-v2 do složky ukazky_hlasu/ (každý jednu větu), ať si vybereš.
Použití: python zkus_hlas.py            -> ukázky 10 hlasů
         python zkus_hlas.py "Jméno hlasu" [další…]   -> jen vybrané"""
import os, sys
os.environ.setdefault("COQUI_TOS_AGREED", "1")
from TTS.api import TTS
import torch
KAND = ["Damien Black", "Craig Gutsy", "Gilberto Mathias", "Torcuato Tallis", "Wulf Carlevaro", "Aaron Dreschner",
        "Kumar Dahl", "Marcos Rudaski", "Luis Moray", "Xavier Hayasaka", "Eugenio Mataracı", "Zacharie Aimilios", "Royston Min"]
names = sys.argv[1:] or KAND
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to("cuda" if torch.cuda.is_available() else "cpu")
ok = set(tts.synthesizer.tts_model.speaker_manager.name_to_id)
out = os.path.join(os.path.dirname(__file__), "..", "..", "ukazky_hlasu"); os.makedirs(out, exist_ok=True)
for n in names:
    if n not in ok: print("není v modelu:", n); continue
    f = os.path.join(out, n.replace(" ", "_") + ".wav")
    tts.tts_to_file(text="Jsem inspektor Venda. Mám průkaz a spoustu otázek. Kdo tady zmizel?", speaker=n, language="cs", file_path=f)
    print("hotovo:", f)
