#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
command -v ffmpeg
command -v ffprobe
"${PYTHON:-python3.12}" -m venv .venv-coaster
PY=.venv-coaster/bin/python
"$PY" -m pip install -r requirements-coaster.txt
if [[ -z "${CHROMIUM:-}" ]]; then "$PY" -m playwright install chromium; fi
"$PY" studio.py doctor
"$PY" studio.py verify
