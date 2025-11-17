from typing import Dict, List

BASE_INSTALLATIONS = [
    {
        "id": "inst_1001",
        "name": "Aurora Ribbon",
        "location": {"lat": 40.1242, "lng": -74.1231, "district": "Riverside"},
        "status": "ACTIVE",
    },
    {
        "id": "inst_1002",
        "name": "Harbor Pulse",
        "location": {"lat": 40.0921, "lng": -74.2335, "district": "Harbor"},
        "status": "INACTIVE",
    },
    {
        "id": "inst_1003",
        "name": "Sky Lattice",
        "location": {"lat": 40.1288, "lng": -74.1034, "district": "Riverside"},
        "status": "ACTIVE",
    },
]


def handle_get_installations(request: Dict) -> Dict:
    """Return the baseline installation payload ignoring advanced parameters."""
    data = [
        {
            "id": inst["id"],
            "name": inst["name"],
            "location": inst["location"],
            "status": inst["status"],
        }
        for inst in BASE_INSTALLATIONS
    ]
    return {
        "meta": {
            "page": 1,
            "pageSize": len(data),
            "total": len(data),
            "totalPages": 1,
            "queryExecutionMs": 1,
        },
        "data": data,
        "warnings": [],
    }
