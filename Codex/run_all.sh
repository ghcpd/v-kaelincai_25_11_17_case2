#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_A="$ROOT_DIR/Project_A_BaselineInstallations"
PROJECT_B="$ROOT_DIR/Project_B_EnhancedInstallations"
RESULTS_DIR="$ROOT_DIR/results"

echo "Running Project A (baseline) test suite..."
bash "$PROJECT_A/run_tests.sh"

echo "Running Project B (enhanced) test suite..."
bash "$PROJECT_B/run_tests.sh"

mkdir -p "$RESULTS_DIR"
cp "$PROJECT_A/results/results_pre.json" "$RESULTS_DIR/results_pre.json"
cp "$PROJECT_A/logs/log_pre.txt" "$RESULTS_DIR/log_pre.txt"
cp "$PROJECT_B/results/results_post.json" "$RESULTS_DIR/results_post.json"
cp "$PROJECT_B/logs/log_post.txt" "$RESULTS_DIR/log_post.txt"

python "$ROOT_DIR/compare_results.py"
cp "$ROOT_DIR/compare_report.md" "$RESULTS_DIR/compare_report.md"

echo "Artifacts written to $RESULTS_DIR and compare_report.md generated."
