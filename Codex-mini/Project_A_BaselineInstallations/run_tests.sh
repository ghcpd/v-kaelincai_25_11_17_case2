#!/usr/bin/env bash
set -euo pipefail

python tests/run_tests.py
pytest tests/test_handler.py
