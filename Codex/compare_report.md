# City Installations API Comparison

## Summary Statistics
- Project A (baseline): 10 / 10 tests passed.
- Project B (enhanced): 10 / 10 tests passed.
- Edge-case coverage (post-change): 1.0
- Invalid-input handling rate (post-change): 1.0

## Per-Test Outcomes
| Test Case | Classification | Baseline | Enhanced | Notes |
| --- | --- | --- | --- | --- |
| basic_backward_compatibility | normal | PASS | PASS | Legacy clients pull first page without expansions and expect baseline shape. |
| cross_filter_metrics_program | normal | PASS | PASS | Filter on Riverside lights with live programs and expand metrics+program. |
| weak_network_program_omission | edge | PASS | PASS | Large page size triggers automatic program omission. |
| sorting_multi_field | edge | PASS | PASS | Validate deterministic ordering by healthScore desc then lastInteraction asc. |
| sorting_last_interaction_desc | edge | PASS | PASS | Single-field sort by last interaction timestamp. |
| predictive_flag_disabled | edge | PASS | PASS | Explicitly disable predictive maintenance expansion. |
| full_expansion_interactive | normal | PASS | PASS | Interactive installations request metrics, program, and predictive maintenance. |
| invalid_sort_field | invalid | PASS | PASS | More than two sort directives should be rejected. |
| invalid_expand_token | invalid | PASS | PASS | Unknown expansion key should cause a validation error. |
| invalid_min_health_score | invalid | PASS | PASS | Negative minHealthScore should be rejected. |

## Behavioral Highlights
- **basic_backward_compatibility**: Project B keeps the legacy payload shape but augments it with operationalState so older clients continue to parse id/name/location/status without encountering metrics/program blobs.
- **cross_filter_metrics_program**: The enhanced API enforces combined filters (district + featureTag + minHealthScore + hasLiveProgram) and returns metrics/program only when explicitly requested, solving the static list problem.
- **weak_network_program_omission**: Program expansion is automatically omitted for pageSize > 50, reducing payloads for weak networks and surfacing a warning/flag so clients know data was trimmed.
- **sorting_multi_field**: Dual-field sorting is honored only by Project B, guaranteeing consistent healthScore ordering while clamping the sort string to two safe fields.
- **sorting_last_interaction_desc**: Project B's timestamp parsing ensures recency-based pagination without custom logic on the client.
- **predictive_flag_disabled**: Predictive maintenance fields respect the enablePredictiveFields flag, allowing rollouts without 500s even when upstream models are unavailable.
- **full_expansion_interactive**: Combined expansions (metrics + program + next_maintenance) stay bounded, while CRITICAL installations surface explicit degradationReason values.
- **invalid_sort_field**: The evolved API rejects unsafe sort expressions (>2 fields), preventing resource exhaustion.
- **invalid_expand_token**: Unknown expand tokens are blocked rather than ignored, avoiding surprise payload bloat.
- **invalid_min_health_score**: Numeric filters are validated so negative or non-numeric data cannot bypass guards.

## Backward Compatibility Notes
- Requests without `expand` still receive only the baseline fields plus `operationalState`, and no existing clients are forced to parse metrics/program payloads.
- Weak-network safeguards ensure that payload size stays bounded when `pageSize > 50`, and callers are notified via warnings/meta flags.
- Feature flags (`enablePredictiveFields`, `operationalStateFullRollout`) provide safe rollout levers without diverging schema contracts.