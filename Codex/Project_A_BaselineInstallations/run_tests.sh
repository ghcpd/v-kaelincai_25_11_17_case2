#!/usr/bin/env bash
set -euo pipefail
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PATH="$PROJECT_ROOT/.venv"

if [ ! -d "$VENV_PATH" ]; then
  "$PROJECT_ROOT/setup.sh"
fi

# shellcheck disable=SC1090
source "$VENV_PATH/bin/activate"

mkdir -p "$PROJECT_ROOT/logs" "$PROJECT_ROOT/results"

pytest -q "$PROJECT_ROOT/tests"

python "$PROJECT_ROOT/tests/run_cases.py"
