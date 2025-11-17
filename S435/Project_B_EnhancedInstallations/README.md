# Project B - Enhanced Installations

Enhanced API: supports filters, expansions (metrics, program, next_maintenance), pagination, sorting, operationalState, and weak-network optimization.

How to run tests:
- On Windows PowerShell: bash run_tests.sh

Features:
- Filters: `featureTag`, `district`, `minHealthScore`, `hasLiveProgram`
- Expansions: `expand=metrics,program,next_maintenance` (whitelisted)
- Pagination & sorting: `page`, `pageSize`, `sort` with max 2 fields
- Weak-network optimization: `pageSize > 50` removes `program` from expands and adds a warning
- Predictive maintenance fields controlled via `flags.enablePredictiveFields`

Results:
- `results/results_post.json` and `logs/log_post.txt` are generated.
