"""Execute integration-style tests for the enhanced API using shared test data."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = PROJECT_ROOT.parent
RESULTS_DIR = PROJECT_ROOT / "results"
LOGS_DIR = PROJECT_ROOT / "logs"
RESULTS_FILE = RESULTS_DIR / "results_post.json"
LOG_FILE = LOGS_DIR / "log_post.txt"
TEST_DATA_PATH = WORKSPACE_ROOT / "test_data.json"

sys.path.insert(0, str(PROJECT_ROOT))

from src.api import handle_get_installations  # pylint: disable=wrong-import-position


def _bool(value: Any) -> bool:
    return bool(value)


def _evaluate_case(response: Dict[str, Any], expectations: Dict[str, Any]) -> Tuple[bool, List[str]]:
    failures: List[str] = []

    expect_success = expectations.get("expectSuccess", True)
    has_errors = bool(response.get("errors"))
    if expect_success and has_errors:
        failures.append(f"Expected success but received errors: {response['errors']}")
    if not expect_success and not has_errors:
        failures.append("Expected an error but call succeeded.")

    expected_error = expectations.get("expectedErrorCode")
    if expected_error:
        if not response.get("errors"):
            failures.append(f"Expected error code {expected_error} but no errors returned.")
        elif response["errors"][0].get("code") != expected_error:
            failures.append(
                f"Expected error code {expected_error} but received {response['errors'][0].get('code')}."
            )

    if "expectedCount" in expectations and expect_success:
        actual_count = len(response.get("data", []))
        if actual_count != expectations["expectedCount"]:
            failures.append(f"Expected {expectations['expectedCount']} items but received {actual_count}.")

    if "expectedIds" in expectations and expect_success:
        actual_ids = [item.get("id") for item in response.get("data", [])]
        if actual_ids[: len(expectations["expectedIds"])] != expectations["expectedIds"]:
            failures.append(
                f"Expected ids starting with {expectations['expectedIds']} but received {actual_ids}."
            )

    if expectations.get("expectedFields"):
        required = set(expectations["expectedFields"])
        for idx, item in enumerate(response.get("data", [])):
            missing = required - set(item.keys())
            if missing:
                failures.append(f"Item {idx} missing expected fields: {sorted(missing)}")
                break

    if expectations.get("forbiddenFields"):
        forbidden = set(expectations["forbiddenFields"])
        for idx, item in enumerate(response.get("data", [])):
            overlap = forbidden & set(item.keys())
            if overlap:
                failures.append(f"Item {idx} contained forbidden fields: {sorted(overlap)}")
                break

    flag_checks = [
        ("expectMetrics", "metrics"),
        ("expectProgram", "program"),
        ("expectNextMaintenance", "next_maintenance"),
        ("expectOperationalState", "operationalState"),
    ]
    for flag_key, field in flag_checks:
        if flag_key in expectations:
            should_exist = _bool(expectations[flag_key])
            for idx, item in enumerate(response.get("data", [])):
                exists = field in item
                if should_exist and not exists:
                    failures.append(f"Item {idx} missing required field '{field}'.")
                    break
                if not should_exist and exists:
                    failures.append(f"Item {idx} unexpectedly contained field '{field}'.")
                    break

    if expectations.get("expectProgramOmittedFlag") is not None:
        should_flag = _bool(expectations["expectProgramOmittedFlag"])
        flagged = bool(response.get("meta", {}).get("programExpansionOmitted"))
        if flagged != should_flag:
            failures.append(
                f"Expected programExpansionOmitted={should_flag} but found {flagged} in meta."
            )

    if expectations.get("expectedWarningSubstrings"):
        warnings = response.get("warnings", [])
        for snippet in expectations["expectedWarningSubstrings"]:
            if not any(snippet in warning for warning in warnings):
                failures.append(f"Warning containing '{snippet}' not found in {warnings}.")

    if expectations.get("expectCriticalHasReason"):
        for idx, item in enumerate(response.get("data", [])):
            if item.get("operationalState") == "CRITICAL" and not item.get("degradationReason"):
                failures.append(f"Item {idx} is CRITICAL but missing degradationReason.")
                break

    if expectations.get("expectedMetaFlags"):
        for key, expected_value in expectations["expectedMetaFlags"].items():
            actual = response.get("meta", {}).get(key)
            if actual != expected_value:
                failures.append(f"Meta flag {key} expected {expected_value} but received {actual}.")

    return not failures, failures


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    with TEST_DATA_PATH.open("r", encoding="utf-8") as handle:
        test_cases = json.load(handle)

    log_lines: List[str] = []
    results: List[Dict[str, Any]] = []
    stats = {
        "total": 0,
        "passed": 0,
        "failed": 0,
        "edge": {"total": 0, "passed": 0},
        "invalid": {"total": 0, "handled": 0},
    }

    for case in test_cases:
        expectations = case["expectations"].get("post") or {}
        stats["total"] += 1
        classification = case.get("classification", "normal")
        if classification == "edge":
            stats["edge"]["total"] += 1
        if classification == "invalid":
            stats["invalid"]["total"] += 1

        request_payload = case["request"]
        start = time.time()
        try:
            response = handle_get_installations(request_payload)
        except Exception as exc:  # pylint: disable=broad-except
            duration_ms = int((time.time() - start) * 1000)
            log_lines.append(f"{case['name']}: EXCEPTION after {duration_ms}ms -> {exc}")
            stats["failed"] += 1
            results.append(
                {
                    "name": case["name"],
                    "classification": classification,
                    "passed": False,
                    "failures": [f"Unhandled exception: {exc}"],
                }
            )
            continue

        passed, failures = _evaluate_case(response, expectations)
        duration_ms = int((time.time() - start) * 1000)
        if passed:
            stats["passed"] += 1
            if classification == "edge":
                stats["edge"]["passed"] += 1
            if classification == "invalid":
                stats["invalid"]["handled"] += 1
            log_lines.append(f"{case['name']}: PASS ({duration_ms}ms)")
        else:
            stats["failed"] += 1
            log_lines.append(f"{case['name']}: FAIL ({duration_ms}ms) -> {'; '.join(failures)}")

        results.append(
            {
                "name": case["name"],
                "classification": classification,
                "passed": passed,
                "failures": failures,
                "notes": expectations.get("notes", ""),
            }
        )

    summary = {
        "stats": {
            **stats,
            "edgePassRatio": (stats["edge"]["passed"] / stats["edge"]["total"])
            if stats["edge"]["total"]
            else None,
            "invalidHandlingRate": (stats["invalid"]["handled"] / stats["invalid"]["total"])
            if stats["invalid"]["total"]
            else None,
        },
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }

    with RESULTS_FILE.open("w", encoding="utf-8") as handle:
        json.dump({"summary": summary, "cases": results}, handle, indent=2)

    with LOG_FILE.open("w", encoding="utf-8") as handle:
        handle.write("\n".join(log_lines))

    if stats["failed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
