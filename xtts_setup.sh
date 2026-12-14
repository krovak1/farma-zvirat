#!/usr/bin/env bash
# Všechno-v-jednom: nainstaluje XTTS-v2 a vygeneruje dabing. Použití: ./xtts_setup.sh   (bezpečné spouštět opakovaně)
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:$PATH" COQUI_TOS_AGREED=1 PYTHONWARNINGS=ignore
say() { echo; echo "=== $* ==="; }

say "1/6 uv"
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
command -v uv >/dev/null || { echo "uv se nenainstaloval"; exit 1; }

say "2/6 ffmpeg"
if ! command -v ffmpeg >/dev/null; then
  sudo dnf install -y ffmpeg 2>/dev/null || { sudo dnf install -y "https://mirrors.rpmfusion.org/free/fedora/rpmfusion-free-release-$(rpm -E %fedora).noarch.rpm" && sudo dnf install -y ffmpeg; }
fi
command -v ffmpeg >/dev/null || { echo "ffmpeg se nenainstaloval"; exit 1; }

say "3/6 Python 3.12 + prostředí"
uv python install 3.12 || exit 1
[ -x .venv-xtts/bin/python ] || uv venv --python 3.12 .venv-xtts || exit 1
source .venv-xtts/bin/activate
grep -qx ".venv-xtts/" .gitignore 2>/dev/null || echo ".venv-xtts/" >> .gitignore

say "4/6 Balíčky (PyTorch, coqui-tts, edge-tts)"
if command -v nvidia-smi >/dev/null && nvidia-smi >/dev/null 2>&1; then
  uv pip install torch torchaudio
else
  uv pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
fi
uv pip install "coqui-tts[codec]" edge-tts --extra-index-url https://download.pytorch.org/whl/cpu

say "5/6 Kontrola XTTS (s automatickou opravou)"
OK=0
for round in 1 2 3 4; do
  ERR=$(python -W ignore -c "from TTS.api import TTS; import torch; print('GPU' if torch.cuda.is_available() else 'CPU')" 2>&1)
  if [ $? -eq 0 ]; then OK=1; echo "XTTS OK ($(echo "$ERR" | tail -1))"; break; fi
  echo "Pokus $round selhal:"; echo "$ERR" | tail -6
  if echo "$ERR" | grep -qiE "libavutil|libtorchcodec|libavcodec|libavformat"; then
    echo "-> doinstaluji knihovny ffmpeg"; sudo dnf install -y ffmpeg-free-devel ffmpeg-libs 2>/dev/null || sudo dnf install -y ffmpeg-devel 2>/dev/null
  elif echo "$ERR" | grep -qiE "torchcodec"; then
    echo "-> torchcodec"; uv pip install torchcodec --extra-index-url https://download.pytorch.org/whl/cpu
  elif echo "$ERR" | grep -qiE "transformers|isin_mps|GPT2PreTrainedModel|BeamSearch|generation"; then
    echo "-> snižuji verzi transformers"; uv pip install "transformers>=4.43,<4.57" || uv pip install "transformers<5"
  elif echo "$ERR" | grep -qiE "No module named"; then
    M=$(echo "$ERR" | grep -oE "No module named '[^']+'" | tail -1 | sed "s/.*'\(.*\)'/\1/" | cut -d. -f1)
    echo "-> doinstaluji $M"; uv pip install "$M"
  else
    echo "Neznámá chyba, zkouším přeinstalovat coqui-tts"; uv pip install --reinstall "coqui-tts[codec]" --extra-index-url https://download.pytorch.org/whl/cpu
  fi
done
[ $OK = 1 ] || { echo; echo "XTTS se nepodařilo zprovoznit. Pošli posledních 15 řádků výpisu výše. Zatím dobře poslouží Edge:"; (cd tools/dabing && python generate_voices.py); exit 1; }

say "6/6 Dabing (XTTS, pak Edge doplní co chybí)"
(cd tools/dabing && python generate_xtts.py && python generate_voices.py)
echo; echo "HOTOVO. Teď: ./VSE.sh (push na GitHub)"
