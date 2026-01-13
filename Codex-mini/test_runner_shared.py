import importlib
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple


def _expansion_present(item: Dict[str, Any], expansion: str) -> bool:
    if expansion == "metrics":
        return "metrics" in item
    if expansion == "program":
        return "program" in item
    if expansion == "next_maintenance":
        return "next_maintenance" in item
    return False


def _evaluate_case(response: Dict[str, Any], expected: Dict[str, Any]) -> Tuple[bool, str]:
    if expected.get("error_contains"):
        error_text = response.get("error", "")
        substring = expected["error_contains"]
        if substring not in error_text:
            return False, f"Expected error containing '{substring}', got '{error_text}'"
        return True, "Expected error returned"

    if "error" in response:
        return False, f"Unexpected error returned: {response['error']}"

    data_items = response.get("data", [])
    min_items = expected.get("min_data_items")
    if min_items is not None and len(data_items) < min_items:
        return False, f"Expected at least {min_items} data items, got {len(data_items)}"

    max_items = expected.get("max_data_items")
    if max_items is not None and len(data_items) > max_items:
        return False, f"Expected at most {max_items} data items, got {len(data_items)}"

    required_fields = expected.get("required_fields", [])
    for field in required_fields:
        if any(field not in item for item in data_items):
            return False, f"Field '{field}' missing in one of the response records"

    for expansion in expected.get("required_expansions", []):
        if not all(_expansion_present(item, expansion) for item in data_items):
            return False, f"Expansion '{expansion}' missing in some records"

    for expansion in expected.get("forbidden_expansions", []):
        if any(_expansion_present(item, expansion) for item in data_items):
            return False, f"Expansion '{expansion}' should be absent"

    expected_order = expected.get("expected_order")
    if expected_order and len(data_items) >= len(expected_order):
        actual_order = [item.get("id") for item in data_items[: len(expected_order)]]
        if actual_order != expected_order:
            return (
                False,
                f"Expected order {expected_order}, got {actual_order}",
            )

    warnings = response.get("warnings", [])
    for substr in expected.get("warnings_contains", []):
        if not any(substr in warning for warning in warnings):
            return False, f"Warning containing '{substr}' not found"

    pagination = expected.get("pagination")
    if pagination:
        meta = response.get("meta", {})
        for key, value in pagination.items():
            if meta.get(key) != value:
                return False, f"meta['{key}'] expected {value}, got {meta.get(key)}"

    return True, "All assertions satisfied"


def run_test_suite(
    project_key: str,
    handler_module_path: str,
    results_path: Path,
    log_path: Path,
) -> bool:
    repo_root = Path(__file__).resolve().parent
    test_cases_path = repo_root / "test_data.json"
    if not test_cases_path.exists():
        raise FileNotFoundError(f"Missing test_data.json at {test_cases_path}")

    with test_cases_path.open() as stream:
        payload = json.load(stream)

    module = importlib.import_module(handler_module_path)
    handler = getattr(module, "handle_get_installations")

    cases = [case for case in payload.get("cases", []) if project_key in case.get("projects", [])]
    results: List[Dict[str, Any]] = []
    stats = {
        "total": 0,
        "passed": 0,
        "failed": 0,
        "edge_total": 0,
        "edge_passed": 0,
        "malformed_total": 0,
        "malformed_passed": 0,
    }

    log_lines: List[str] = []
    for case in cases:
        stats["total"] += 1
        classification = case.get("classification", "normal").lower()
        if classification == "edge":
            stats["edge_total"] += 1
        if classification == "invalid":
            stats["malformed_total"] += 1

        request = case.get("request", {})
        try:
            response = handler(request)
            passed, note = _evaluate_case(response, case.get("expected", {}))
        except Exception as exc:
            response = {}
            passed = False
            note = f"Unhandled exception: {exc}"

        if passed:
            stats["passed"] += 1
            if classification == "edge":
                stats["edge_passed"] += 1
            if classification == "invalid":
                stats["malformed_passed"] += 1
            status = "PASS"
        else:
            stats["failed"] += 1
            status = "FAIL"

        results.append(
            {
                "name": case.get("name"),
                "classification": classification,
                "status": status,
                "details": note,
            }
        )

        log_lines.append(f"Test: {case.get('name')} ({classification}) - {status}")
        log_lines.append(f"Request: {json.dumps(request)}")
        log_lines.append(f"Response snapshot: {json.dumps(response)}")
        log_lines.append(f"Notes: {note}")
        log_lines.append("-" * 60)

    edge_coverage = (
        stats["edge_passed"] / stats["edge_total"] if stats["edge_total"] else 1.0
    )
    malformed_coverage = (
        stats["malformed_passed"] / stats["malformed_total"]
        if stats["malformed_total"]
        else 1.0
    )

    summary = {
        "project": project_key,
        "total_tests": stats["total"],
        "passed": stats["passed"],
        "failed": stats["failed"],
        "edge_case_coverage": edge_coverage,
        "malformed_case_coverage": malformed_coverage,
    }

    results_payload = {
        "summary": summary,
        "stats": stats,
        "tests": results,
    }

    results_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    results_path.write_text(json.dumps(results_payload, indent=2), encoding="utf-8")
    log_path.write_text("\n".join(log_lines), encoding="utf-8")

    return stats["failed"] == 0
