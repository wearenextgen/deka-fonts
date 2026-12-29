#!/usr/bin/env bash
# Run from any directory after installing ../requirements.txt in a virtual environment.
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1
if [ "${1:-}" != "--from-ufo" ]; then
    python3 sources/generate.py
fi
python3 sources/compile.py
