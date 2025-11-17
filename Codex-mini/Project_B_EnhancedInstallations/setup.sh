#!/usr/bin/env bash
set -euo pipefail

if [ ! -f requirements.txt ]; then
  echo "requirements.txt not found"
  exit 1
fi

python -m pip install -r requirements.txt
