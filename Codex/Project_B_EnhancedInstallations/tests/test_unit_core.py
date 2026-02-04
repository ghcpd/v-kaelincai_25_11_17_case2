from __future__ import annotations

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.api import handle_get_installations


def _req(query=None, flags=None):
    return {"query": query or {}, "headers": {}, "flags": flags or {}}


def test_filtering_and_metrics_expansion():
    query = {
        "district": "Riverside",
        "featureTag": "light",
        "minHealthScore": 60,
        "hasLiveProgram": True,
        "expand": "metrics",
    }
    response = handle_get_installations(_req(query))
    assert response["errors"] == []
    assert response["data"]
    for item in response["data"]:
        assert item["location"]["district"] == "Riverside"
        assert "metrics" in item
        assert item["metrics"]["healthScore"] >= 60


def test_sorting_multi_field_respects_order():
    response = handle_get_installations(
        _req({"sort": "healthScore:desc,lastInteractionAt:asc"})
    )
    assert response["errors"] == []
    scores = [item["metrics"]["healthScore"] if "metrics" in item else 0 for item in response["data"]]
    assert scores == sorted(scores, reverse=True), "healthScore should be descending"


def test_sort_limit_and_validation():
    response = handle_get_installations(
        _req({"sort": "healthScore:desc,name:asc,status:asc"})
    )
    assert response["errors"], "Expected validation error for >2 sort fields"
    assert response["errors"][0]["code"] == "INVALID_SORT"


def test_expand_whitelist_enforced():
    response = handle_get_installations(
        _req({"expand": "metrics,unknown"})
    )
    assert response["errors"]
    assert response["errors"][0]["code"] == "INVALID_EXPAND"


def test_weak_network_program_omitted():
    response = handle_get_installations(
        _req({"pageSize": 60, "expand": "program"})
    )
    assert response["errors"] == []
    assert response["meta"].get("programExpansionOmitted")
    assert not any("program" in item for item in response["data"])


def test_predictive_fields_flag():
    response = handle_get_installations(
        _req({"expand": "next_maintenance"}, {"enablePredictiveFields": False})
    )
    assert response["errors"] == []
    assert not any("next_maintenance" in item for item in response["data"])
    assert any("Predictive fields disabled" in warning for warning in response["warnings"])


def test_backward_compatibility_payload_shape():
    response = handle_get_installations(_req({}))
    assert response["errors"] == []
    item = response["data"][0]
    assert "operationalState" in item
    assert "metrics" not in item
    assert "program" not in item


def test_operational_state_flag_can_disable_field():
    response = handle_get_installations(_req({}, {"operationalStateFullRollout": False}))
    assert response["errors"] == []
    assert all("operationalState" not in item for item in response["data"])
