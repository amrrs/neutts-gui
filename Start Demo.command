#!/bin/zsh
set -e
cd "${0:A:h}"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:$PATH"
if curl -fsS --max-time 2 http://127.0.0.1:7869/engines 2>/dev/null | grep -q '"ane"'; then
  open http://127.0.0.1:7869
else
  if [[ ! -x .venv/bin/python ]]; then ./setup.sh; fi
  exec ./start.sh
fi
