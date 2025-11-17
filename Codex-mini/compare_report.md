# API Change Comparison Report

## Baseline vs Enhanced Outputs
- **Baseline** (`Project_A_BaselineInstallations`): static list returning `id`, `name`, `location`, and `status`. No advanced filters, expansions, or predictive fields are available.
- **Enhanced** (`Project_B_EnhancedInstallations`): evolved handler supporting filtering, pagination, limited multi-field sorting, richer `operationalState`, optional `metrics`/`program`/`next_maintenance` expansions, and weak-network safeguards.

## Testing Behavior
- `results_pre.json` / `log_pre.txt` capture the baseline evaluation; `results_post.json` / `log_post.txt` cover enhanced scenarios.
- The enhanced suite executes ten cases (four edge, three invalid) and asserts metadata, warnings, and compatibility when no `expand` is provided.
- Edge-case coverage is 100% (4/4) and malformed-input coverage is 100% (3/3) according to `results_post.json`.

## Compatibility Notes
- Legacy clients that omit `expand` still receive the core fields plus `operationalState`, with `CRITICAL` states providing a non-empty `degradationReason`.
- Weak-network protection drops the `program` expansion when `pageSize > 50` and surfaces a warning so clients can adapt.
- `enablePredictiveFields=false` suppresses `next_maintenance` without raising errors, while `operationalStateFullRollout` gates how aggressively the new status field is emitted.

EOF
