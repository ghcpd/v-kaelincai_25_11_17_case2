"""Baseline GET /api/v1/installations handler."""

from __future__ import annotations

import time
from typing import Any, Dict, List

from .data_sources import get_installations

DEFAULT_PAGE_SIZE = 25


def _coerce_positive_int(value: Any, default: int) -> int:
    try:
        value_int = int(value)
    except (TypeError, ValueError):
        return default
    return value_int if value_int > 0 else default


def handle_get_installations(request: Dict[str, Any]) -> Dict[str, Any]:
    """Return a paginated subset of installations with baseline fields."""

    started = time.time()
    query = request.get("query") or {}
    page = _coerce_positive_int(query.get("page"), 1)
    page_size = _coerce_positive_int(query.get("pageSize"), DEFAULT_PAGE_SIZE)

    installations = get_installations()
    total = len(installations)
    start = (page - 1) * page_size
    slice_ = installations[start : start + page_size]

    baseline_payload: List[Dict[str, Any]] = [
        {
            "id": inst["id"],
            "name": inst["name"],
            "location": inst["location"],
            "status": inst["status"],
        }
        for inst in slice_
    ]

    warnings: List[str] = []
    if not slice_ and total > 0:
        warnings.append("Page out of range for baseline API.")

    meta = {
        "page": page,
        "pageSize": page_size,
        "total": total,
        "totalPages": (total + page_size - 1) // page_size if page_size else 0,
        "truncated": page * page_size < total,
        "queryExecutionMs": int((time.time() - started) * 1000),
    }

    return {
        "meta": meta,
        "data": baseline_payload,
        "warnings": warnings,
        "errors": [],
    }
