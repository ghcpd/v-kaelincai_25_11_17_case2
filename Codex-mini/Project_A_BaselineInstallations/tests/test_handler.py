import pytest

from Project_A_BaselineInstallations.handler import handle_get_installations


def test_handler_returns_required_fields():
    response = handle_get_installations({})
    assert "meta" in response
    assert "data" in response
    assert isinstance(response["data"], list)
    for item in response["data"]:
        assert set(item.keys()) == {"id", "name", "location", "status"}
    assert response["meta"]["total"] == len(response["data"])


def test_handler_returns_consistent_meta():
    response = handle_get_installations({})
    assert response["meta"]["page"] == 1
    assert response["meta"]["pageSize"] == len(response["data"])
    assert response["meta"]["totalPages"] == 1


def test_handler_multiple_calls_consistent():
    first = handle_get_installations({"query": {"district": "Riverside"}})
    second = handle_get_installations({})
    assert first["data"] == second["data"]


def test_handler_warning_list_empty():
    response = handle_get_installations({})
    assert response["warnings"] == []
