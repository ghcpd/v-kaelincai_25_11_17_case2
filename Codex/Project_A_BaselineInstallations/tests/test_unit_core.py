from __future__ import annotations

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.api import handle_get_installations


def _build_request(query=None):
    return {"query": query or {}, "headers": {}, "flags": {}}


def test_returns_only_baseline_fields():
    response = handle_get_installations(_build_request())
    assert response["errors"] == []
    assert response["data"], "Expected non-empty dataset"
    first = response["data"][0]
    assert set(first.keys()) == {"id", "name", "location", "status"}


def test_pagination_respects_page_size():
    response = handle_get_installations(_build_request({"page": 1, "pageSize": 2}))
    assert len(response["data"]) == 2

    response_page_two = handle_get_installations(_build_request({"page": 2, "pageSize": 2}))
    assert len(response_page_two["data"]) == 2
    assert response_page_two["data"][0]["id"] != response["data"][0]["id"]


def test_out_of_range_page_generates_warning():
    response = handle_get_installations(_build_request({"page": 999, "pageSize": 10}))
    assert response["data"] == []
    assert response["warnings"], "Expected warning for out of range page"
