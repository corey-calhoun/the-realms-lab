#!/usr/bin/env sh
set -eu
command -v python3 >/dev/null 2>&1 || { echo "ERROR: Python 3.11+ is required." >&2; exit 127; }
python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3,11) else 1)' || { echo "ERROR: Python 3.11+ is required." >&2; exit 1; }
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
python3 -m venv "$ROOT/.venv"
"$ROOT/.venv/bin/python" -m pip install --upgrade pip
"$ROOT/.venv/bin/python" -m pip install -r "$ROOT/requirements.txt"
printf '%s
' "Python environment ready. Next: $ROOT/realms preflight"
