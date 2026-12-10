#!/usr/bin/env bash
# Ram Assistant bot — test runner
# Usage: bash tests/run_tests.sh
# Venv /tmp me banta hai (repo me nahi), pehli baar deps install hote hain.
set -e
cd "$(dirname "$0")/.."

VENV="${RAM_BOT_TEST_VENV:-/tmp/ram-bot-test-venv}"
if [ ! -x "$VENV/bin/python" ]; then
  echo "Test venv bana raha hun: $VENV"
  python3 -m venv "$VENV"
fi
# Deps har run par sync karo — requirements badle to venv peeche na rahe
# (pip -q already-satisfied hone par kuch nahi karta, isliye fast hai).
"$VENV/bin/pip" install -q -r requirements-render.txt pytest

STORE_BACKEND=local "$VENV/bin/python" -m pytest tests/ -v "$@"
