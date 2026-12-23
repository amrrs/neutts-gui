#!/bin/sh
set -eu
cd "$(dirname "$0")"
if ! command -v uv >/dev/null; then
  echo "Install uv first. See README.md." >&2
  exit 1
fi
if [ ! -x .venv/bin/python ]; then uv venv --python 3.12 .venv; fi
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python model_files.py
