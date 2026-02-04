# City Public Art Installations API Change

This repo contains two standalone Python projects that simulate the GET `/api/v1/installations` endpoint before (Project A) and after (Project B) the feature & improvement work. Both projects are fully testable with reproducible environments, common test data, and a comparison harness.

## Repository Layout

- `Project_A_BaselineInstallations/` – legacy API returning only `id`, `name`, `location`, and `status`.
- `Project_B_EnhancedInstallations/` – evolved API with filters, sorting, pagination, expansions, operational state, predictive maintenance, and weak-network protections.
- `test_data.json` – declarative scenarios that both projects execute to demonstrate backward compatibility and enhanced capabilities.
- `run_all.sh` – orchestrates both projects, copies artifacts into `/results`, and generates `compare_report.md`.
- `compare_results.py` – helper used by `run_all.sh` to summarize outcomes.

## Environment Setup

Each project exposes `setup.sh`, `requirements.txt`, and `run_tests.sh`. All commands below are relative to the repository root.

```bash
# Baseline project
cd Project_A_BaselineInstallations
bash setup.sh        # creates .venv and installs pytest
bash run_tests.sh    # runs pytest unit tests + shared test_data harness

# Enhanced project
cd Project_B_EnhancedInstallations
bash setup.sh
bash run_tests.sh
```

To execute both suites, aggregate artifacts, and produce a comparison report:

```bash
bash run_all.sh
```

Results are copied to `results/` with `results_pre.json`, `results_post.json`, `log_pre.txt`, `log_post.txt`, and `compare_report.md`.

## Handler Contracts

Both APIs accept a dictionary payload of the form:

```json
{
  "query": {
    "district": "Riverside",
    "featureTag": "light",
    "expand": "metrics,program",
    "page": 1,
    "pageSize": 10,
    "sort": "healthScore:desc,lastInteractionAt:desc",
    "minHealthScore": 60,
    "hasLiveProgram": true
  },
  "headers": {"X-Client-Version": "1.0.0"},
  "flags": {
    "enablePredictiveFields": true,
    "operationalStateFullRollout": true
  }
}
```

- **Project A** ignores all advanced parameters and returns only the baseline fields with pagination metadata.
- **Project B** parses filters, validates sort expressions (max two fields), enforces an `expand` whitelist (`metrics`, `program`, `next_maintenance`), and surfaces `operationalState` plus optional `degradationReason`.
- Responses include `meta` (page, totals, truncation, execution ms), `warnings`, `errors`, and `data`.

## Feature Flags

- `enablePredictiveFields`: disables the `next_maintenance` expansion without erroring. Tests confirm warnings/logging rather than crashes.
- `operationalStateFullRollout`: hides the `operationalState` field when `False` to simulate staged rollouts for legacy clients.

## Test Scenarios (test_data.json)

Each case includes classification (`normal`, `edge`, `invalid`), system assumptions, full request payload, and expectations for both projects.

1. **basic_backward_compatibility** – ensures legacy clients still receive baseline fields; Project B adds `operationalState` without expanding payload.
2. **cross_filter_metrics_program** – validates combined filtering (district + featureTag + minHealthScore + hasLiveProgram) and opt-in `metrics`/`program`.
3. **weak_network_program_omission** – `pageSize > 50` omits program expansion, sets `meta.programExpansionOmitted`, and logs warnings.
4. **sorting_multi_field** & **sorting_last_interaction_desc** – enforce stable multi-field ordering and timestamp ordering (max two sort keys).
5. **predictive_flag_disabled** – verifies that disabling predictive fields removes `next_maintenance` and surfaces a warning instead of a crash.
6. **full_expansion_interactive** – exercises simultaneous expansions plus CRITICAL degradation reasons.
7. **invalid_sort_field**, **invalid_expand_token**, **invalid_min_health_score** – malformed inputs must yield explicit errors rather than silent failures.

Test harnesses (`tests/run_cases.py`) load `test_data.json`, execute every scenario, and emit `results_pre.json` / `results_post.json` plus log files summarizing each run. Pytest unit tests cover focused logic: filter parsing, sort validation, expand whitelisting, weak-network logic, predictive flags, and backward compatibility.

## Common Pitfalls & Mitigations

- **Backward compatibility** – Avoid surprising legacy clients: Project B keeps the baseline shape unless `expand` is provided, and feature flags can remove new fields entirely.
- **Unsafe parsing** – Sort strings, expand parameters, and filters are strictly validated to avoid injection-type issues or excessive field lists.
- **Pagination errors** – Negative or zero values are rejected; empty pages produce warnings to prevent silent truncation.
- **Unbounded expansions** – `expand` requires opt-in tokens, and program data is automatically skipped when `pageSize > 50`.
- **Feature flag drift** – Responses honor `enablePredictiveFields` and `operationalStateFullRollout` consistently across unit and integration tests.

## Limitations

- Data sources (health metrics, predictive maintenance, program schedules) are mocked in-memory; no Kafka/Flink pipelines or gRPC calls are simulated.
- Performance measurements (e.g., P95 latency, concurrency) are not modeled; `queryExecutionMs` is derived from local execution time only.
- Real-time telemetry such as load balancing headers or distributed tracing is out of scope for these exercises.
