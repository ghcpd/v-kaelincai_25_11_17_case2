# Simple baseline handler for GET /api/v1/installations

SAMPLE_INSTALLATIONS = [
    {"id": "inst_1", "name": "Aurora Ribbon", "location": {"lat": 40.1242, "lng": -74.1231, "district":"Riverside"}, "status": "ACTIVE"},
    {"id": "inst_2", "name": "Holo Tree", "location": {"lat": 40.5232, "lng": -74.2231, "district":"Midtown"}, "status": "INACTIVE"},
    {"id": "inst_3", "name": "Soundfall", "location": {"lat": 40.2232, "lng": -74.3231, "district":"Riverside"}, "status": "ACTIVE"},
]


def handle_get_installations(request: dict) -> dict:
    """Baseline handler returning only id, name, location, status for all installations.
    Expects request dict format but ignores query for baseline.
    """
    data = [ {"id": i["id"], "name": i["name"], "location": i["location"], "status": i["status"]} for i in SAMPLE_INSTALLATIONS ]
    return {"meta": {"page": 1, "pageSize": len(data), "total": len(data), "totalPages": 1}, "data": data}
