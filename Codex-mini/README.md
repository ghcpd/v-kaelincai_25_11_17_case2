# City Public Art Installations API Change Evaluation

## Projects at a Glance
- **Project A – Baseline** (`Project_A_BaselineInstallations`): simple `handle_get_installations` returning a static list of `id`, `name`, `location`, and `status`. No filters, expansions, or predictive logic.
- **Project B – Enhanced** (`Project_B_EnhancedInstallations`): evolved GET endpoint with filtering (district, featureTag, minHealthScore, hasLiveProgram), pagination, multi-field sorting (max two keys), optional expansions (`metrics`, `program`, `next_maintenance`), richer `operationalState`, and weak-network precautions.
- **Shared artifacts**: `test_data.json`, `run_all.sh`, `compare_report.md`, and aggregated `/results` folder capturing pre/post outcomes.

## Running the Projects
1. Prepare the environment per project:
   - `bash Project_A_BaselineInstallations/setup.sh`
   - `bash Project_B_EnhancedInstallations/setup.sh`
2. Run project-specific tests:
   - Baseline: `bash Project_A_BaselineInstallations/run_tests.sh` (outputs `results/results_pre.json`, `logs/log_pre.txt`)
   - Enhanced: `bash Project_B_EnhancedInstallations/run_tests.sh` (outputs `results/results_post.json`, `logs/log_post.txt`)
3. Execute everything in one go: `bash run_all.sh`, which reruns both suites, copies results/logs into `/results`, and refreshes `compare_report.md`.

## Handler Input/Output Format
- **Input**: `{"query": {...}, "headers": {...}, "flags": {...}}`
  - `query` may include filters (`district`, `featureTag`, `minHealthScore`, `hasLiveProgram`), pagination (`page`, `pageSize`), sorting (`sort`), and expansion (`expand`).
  - `flags` toggle behavior (`enablePredictiveFields`, `operationalStateFullRollout`).
- **Output**:
  ```
  {
    "meta": {page, pageSize, total, totalPages, truncated, queryExecutionMs, expansionsRequested, programIncluded},
    "data": [ ... ],
    "warnings": [...],
    "error": "..." // only on invalid input
  }
  ```
  - Each `data` entry always includes `id`, `name`, `location`, `status`, and optionally `operationalState`/`degradationReason`, `metrics`, `program`, `next_maintenance`.

## Feature Flags
- `enablePredictiveFields` (default `true`): when `false`, the `next_maintenance` expansion is silently omitted and emits a warning instead of raising errors.
- `operationalStateFullRollout` (default `false`): controls how liberally `operationalState` is exposed. When enabled, every record carries `operationalState`; otherwise only non-`NORMAL` states surface while still keeping the last known degradation reason for `CRITICAL`.

## Test Cases (`test_data.json`)
Each entry below maps to a test scenario used by both suites (if `projects` includes the relevant project):
1. **Normal retrieval with metrics expand** – verifies filtering by district/featureTag, metrics expansion, and sorted pagination.
2. **Cross-filter with program schedules** – asserts combined filters (`minHealthScore`, `hasLiveProgram`, `featureTag`) plus simultaneous `metrics` and `program` expansions.
3. **Weak-network program expansion drop** – exercises the pageSize > 50 optimization; metrics should survive while program is omitted and a warning surfaces.
4. **Multi-field sorting order** – confirms two-field sorting (`healthScore:desc`, `lastInteractionAt:asc`) preserves deterministic ordering.
5. **Single-field sort for recent interactions** – ensures `lastInteractionAt:desc` surfaces the freshest installations.
6. **Predictive fields disabled via flag** – toggles `enablePredictiveFields=false` to verify `next_maintenance` is dropped without errors.
7. **Invalid sort parameter** – ensures the handler rejects unsupported sort fields before touching data.
8. **Invalid filters reject payload** – validates that non-string `featureTag` or negative `minHealthScore` values fail safely.
9. **Invalid expansion input handling** – rejects unknown expansion tokens.
10. **Backward compatibility no expand** – confirms the enhanced handler without `expand` sticks to base fields plus `operationalState`.
11. **Baseline simple retrieval** – baseline-focused case to check the legacy API still returns the minimal tuple.

## Common Pitfalls Highlighted
- **Backward compatibility regresses quickly** if new fields leak to legacy clients; the enhanced handler only adds `operationalState` (and optionally `degradationReason`) when safe and requires explicit expansion requests for heavier payloads.
- **Unsafe parsing of sort/expand strings** can lead to injection vulnerabilities; the code enforces whitelists, limits sort keys to two fields, and rejects unrecognized tokens.
- **Incorrect pagination** (off-by-one or negative pages) is guarded through strict positive integer parsing and truncated page handling.
- **Unbounded expansions** are tamed via explicit expand parameters, optional feature flags, and weak-network program omission to prevent bloated payloads.
- **Misconfigured feature flags** could expose inconsistent `operationalState` or `next_maintenance`; flags are documented and handled gracefully (warnings rather than crashes).

## Limitations & Mocked Components
- External health scores, program schedules, and predictive maintenance details are mocked with in-memory dictionaries (`data.py`) to keep the environment reproducible.
- Real-time load (e.g., P95 latency) is not simulated; the `queryExecutionMs` metric is a wall-time measurement from the handler.
- Scheduling providers and predictive models are stubbed and do not reflect streaming data pipelines (Kafka, Flink, gRPC services).

## Next Steps (after running tests)
1. Inspect `results/results_pre.json` and `results/results_post.json` for per-case pass/fail details.
2. Review `/results/log_pre.txt` and `/results/log_post.txt` for logs when understanding failures or warnings.
3. Use `compare_report.md` to trace behavioral differences between the two projects and confirm compatibility assurances.
