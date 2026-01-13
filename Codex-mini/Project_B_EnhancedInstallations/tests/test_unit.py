import pytest

from Project_B_EnhancedInstallations import data
from Project_B_EnhancedInstallations import handler


def test_filter_parsing_applies_multiple_constraints():
    filters = {
        "district": "Riverside",
        "featureTag": "light",
        "minHealthScore": 50,
        "hasLiveProgram": True,
    }
    filtered = handler._apply_filters(data.INSTALLATIONS, filters)
    assert filtered
    assert all("Riverside" in inst["location"]["district"] for inst in filtered)
    assert all("light" in [tag.lower() for tag in inst["featureTags"]] for inst in filtered)


def test_sort_parsing_limits_fields_and_directions():
    parsed = handler._parse_sort_string("healthScore:desc,lastInteractionAt:asc")
    assert parsed == [("healthScore", "desc"), ("lastInteractionAt", "asc")]
    with pytest.raises(ValueError):
        handler._parse_sort_string("healthScore:desc,lastInteractionAt:asc,status:asc")


def test_expand_parsing_whitelists_tokens():
    parsed = handler._parse_expansions("metrics,program")
    assert parsed == ["metrics", "program"]
    with pytest.raises(ValueError):
        handler._parse_expansions("metrics,unknown")


def test_weak_network_page_size_drops_program():
    request = {
        "query": {"expand": "program", "pageSize": 60},
        "flags": {"operationalStateFullRollout": True},
    }
    response = handler.handle_get_installations(request)
    assert any("program expansion omitted" in warn for warn in response["warnings"])
    assert not any("program" in item for item in response["data"])
    assert response["meta"]["programIncluded"] is False


def test_predictive_flag_removes_next_maintenance():
    request = {
        "query": {"expand": "next_maintenance"},
        "flags": {"enablePredictiveFields": False, "operationalStateFullRollout": True},
    }
    response = handler.handle_get_installations(request)
    assert all("next_maintenance" not in item for item in response["data"])
    assert any("predictive flag" in warn for warn in response["warnings"])


def test_compatibility_without_expand_limits_fields():
    request = {
        "query": {"district": "Harbor"},
        "flags": {"operationalStateFullRollout": True},
    }
    response = handler.handle_get_installations(request)
    assert response["meta"]["expansionsRequested"] == []
    assert all(
        set(item.keys()).issubset({"id", "name", "location", "status", "operationalState", "degradationReason"})
        for item in response["data"]
    )
