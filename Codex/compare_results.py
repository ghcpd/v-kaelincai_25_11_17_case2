"""Generate compare_report.md from baseline/enhanced test outputs."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASELINE_RESULTS = ROOT / "Project_A_BaselineInstallations" / "results" / "results_pre.json"
ENHANCED_RESULTS = ROOT / "Project_B_EnhancedInstallations" / "results" / "results_post.json"
TEST_DATA_PATH = ROOT / "test_data.json"
REPORT_PATH = ROOT / "compare_report.md"
RESULTS_DIR = ROOT / "results"

INSIGHTS = {
    "basic_backward_compatibility": "Project B keeps the legacy payload shape but augments it with operationalState "
    "so older clients continue to parse id/name/location/status without encountering metrics/program blobs.",
    "cross_filter_metrics_program": "The enhanced API enforces combined filters (district + featureTag + minHealthScore "
    "+ hasLiveProgram) and returns metrics/program only when explicitly requested, solving the static list problem.",
    "weak_network_program_omission": "Program expansion is automatically omitted for pageSize > 50, reducing payloads "
    "for weak networks and surfacing a warning/flag so clients know data was trimmed.",
    "sorting_multi_field": "Dual-field sorting is honored only by Project B, guaranteeing consistent healthScore "
    "ordering while clamping the sort string to two safe fields.",
    "sorting_last_interaction_desc": "Project B's timestamp parsing ensures recency-based pagination without custom logic "
    "on the client.",
    "predictive_flag_disabled": "Predictive maintenance fields respect the enablePredictiveFields flag, allowing rollouts "
    "without 500s even when upstream models are unavailable.",
    "full_expansion_interactive": "Combined expansions (metrics + program + next_maintenance) stay bounded, while "
    "CRITICAL installations surface explicit degradationReason values.",
    "invalid_sort_field": "The evolved API rejects unsafe sort expressions (>2 fields), preventing resource exhaustion.",
    "invalid_expand_token": "Unknown expand tokens are blocked rather than ignored, avoiding surprise payload bloat.",
    "invalid_min_health_score": "Numeric filters are validated so negative or non-numeric data cannot bypass guards.",
}


def _load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    baseline = _load_json(BASELINE_RESULTS)
    enhanced = _load_json(ENHANCED_RESULTS)
    test_data = _load_json(TEST_DATA_PATH)

    baseline_cases = {case["name"]: case for case in baseline["cases"]}
    enhanced_cases = {case["name"]: case for case in enhanced["cases"]}

    lines = [
        "# City Installations API Comparison",
        "",
        "## Summary Statistics",
        f"- Project A (baseline): {baseline['summary']['stats']['passed']} / "
        f"{baseline['summary']['stats']['total']} tests passed.",
        f"- Project B (enhanced): {enhanced['summary']['stats']['passed']} / "
        f"{enhanced['summary']['stats']['total']} tests passed.",
        f"- Edge-case coverage (post-change): {enhanced['summary']['stats']['edgePassRatio']}",
        f"- Invalid-input handling rate (post-change): {enhanced['summary']['stats']['invalidHandlingRate']}",
        "",
        "## Per-Test Outcomes",
        "| Test Case | Classification | Baseline | Enhanced | Notes |",
        "| --- | --- | --- | --- | --- |",
    ]

    for case in test_data:
        name = case["name"]
        classification = case["classification"]
        baseline_result = baseline_cases.get(name, {})
        enhanced_result = enhanced_cases.get(name, {})
        baseline_status = "PASS" if baseline_result.get("passed") else "FAIL"
        enhanced_status = "PASS" if enhanced_result.get("passed") else "FAIL"
        note = case.get("description", "")
        lines.append(
            f"| {name} | {classification} | {baseline_status} | {enhanced_status} | {note} |"
        )

    lines.append("")
    lines.append("## Behavioral Highlights")
    for case_name, note in INSIGHTS.items():
        lines.append(f"- **{case_name}**: {note}")

    lines.append("")
    lines.append("## Backward Compatibility Notes")
    lines.append(
        "- Requests without `expand` still receive only the baseline fields plus `operationalState`, "
        "and no existing clients are forced to parse metrics/program payloads."
    )
    lines.append(
        "- Weak-network safeguards ensure that payload size stays bounded when `pageSize > 50`, "
        "and callers are notified via warnings/meta flags."
    )
    lines.append(
        "- Feature flags (`enablePredictiveFields`, `operationalStateFullRollout`) provide safe rollout levers "
        "without diverging schema contracts."
    )

    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
