#!/usr/bin/env bash
set -euo pipefail
WEBSITE="${1:-all}"
PYTHON_BIN="${PYTHON_BIN:-.venv/bin/python}"

if [[ ! -x "$PYTHON_BIN" ]]; then
  PYTHON_BIN="python"
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TESTS_DIR="$(cd "$SCRIPT_DIR/../../projects/tests" && pwd)"
COMMON_ARGS=("$TESTS_DIR/test_sites.py" --confcutdir="$TESTS_DIR" -k "not hypothesis")

case "$WEBSITE" in
  ctc)
    "$PYTHON_BIN" -m pytest "${COMMON_ARGS[@]}" -k "ctc or shared"
    ;;
  structa)
    "$PYTHON_BIN" -m pytest "${COMMON_ARGS[@]}" -k "structa or shared"
    ;;
  all)
    "$PYTHON_BIN" -m pytest "${COMMON_ARGS[@]}"
    ;;
  *)
    echo "Usage: $0 [ctc|structa|all]" >&2
    exit 2
    ;;
esac
