"""
Project A - Baseline Installations API
This module exposes handle_get_installations(request: dict) -> dict
It returns a static list with fields: id, name, location, status.
"""
from typing import Dict, Any, List
from datetime import datetime, timedelta
from data import INSTALLATIONS  # import local dataset


def handle_get_installations(request: Dict[str, Any]) -> Dict[str, Any]:
    """Simple baseline handler: returns id, name, location, status for installations.
    Ignores filters and expands in the baseline project.
    """
    query = request.get("query", {})
    page = int(query.get("page", 1) or 1)
    page_size = int(query.get("pageSize", 100) or 100)

    # baseline returns a static list of limited fields
    start = (page - 1) * page_size
    end = start + page_size
    items = []
    for inst in INSTALLATIONS[start:end]:
        items.append({
            "id": inst["id"],
            "name": inst["name"],
            "location": inst["location"],
            "status": inst.get("status", "ACTIVE"),
        })

    total = len(INSTALLATIONS)
    total_pages = (total + page_size - 1) // page_size if page_size > 0 else 1

    return {
        "meta": {
            "page": page,
            "pageSize": page_size,
            "total": total,
            "totalPages": total_pages,
        },
        "data": items,
        "warnings": [],
    }


if __name__ == "__main__":
    import json
    # quick sanity run
    req = {"query": {"page": 1, "pageSize": 5}}
    resp = handle_get_installations(req)
    print(json.dumps(resp, indent=2))
