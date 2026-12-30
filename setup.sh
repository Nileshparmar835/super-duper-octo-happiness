#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
command -v ffmpeg
command -v ffprobe
"${PYTHON:-python3.12}" -m venv .venv-coaster
PY=.venv-coaster/bin/python
if [[ "${RYAN_BUNDLED:-}" == 1 ]]; then
  "$PY" -m pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cpu
  "$PY" -m pip install -r requirements-studio-ryan.txt
else
  "$PY" -m pip install -r requirements-coaster.txt
fi
if [[ -z "${CHROMIUM:-}" ]]; then "$PY" -m playwright install chromium; fi
"$PY" studio.py doctor
"$PY" studio.py verify
