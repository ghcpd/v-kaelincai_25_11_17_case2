#!/usr/bin/env bash
set -euo pipefail

bash Project_A_BaselineInstallations/setup.sh
bash Project_B_EnhancedInstallations/setup.sh

bash Project_A_BaselineInstallations/run_tests.sh
bash Project_B_EnhancedInstallations/run_tests.sh

rm -rf results
mkdir -p results
cp Project_A_BaselineInstallations/results/results_pre.json results/
cp Project_A_BaselineInstallations/logs/log_pre.txt results/
cp Project_B_EnhancedInstallations/results/results_post.json results/
cp Project_B_EnhancedInstallations/logs/log_post.txt results/

cat <<'EOF' > compare_report.md
# API Change Comparison Report

## Baseline vs Enhanced Outputs
- **Baseline** (`Project_A_BaselineInstallations`): static list returning `id`, `name`, `location`, `status`. No filters, no expansions, and simple metadata.
- **Enhanced** (`Project_B_EnhancedInstallations`): supports filtering (feature tags, district, health score, live programs), pagination & sorting, optional expansions (`metrics`, `program`, `next_maintenance`), richer operational states, and weak-network optimizations that drop program data for large page sizes.

## Testing Behavior
- `results_pre.json` / `log_pre.txt` capture the baseline scenario evaluation; `results_post.json` / `log_post.txt` cover expanded functionality.
- Both suites load `test_data.json` to exercise normal, edge, and invalid scenarios. Enhanced tests additionally assert metadata (pagination, warnings) plus compatibility when no `expand` is requested.

## Compatibility Notes
- Legacy clients hitting the enhanced handler without `expand` still receive the original fields plus `operationalState` (guided by the `operationalStateFullRollout` flag).
- Weak-network protection automatically omits heavy `program` blocks when `pageSize > 50` and surfaces a warning.
- Predictive maintenance fields respect `enablePredictiveFields`, so disabling the flag cleanly omits `next_maintenance` without errors.

EOF
