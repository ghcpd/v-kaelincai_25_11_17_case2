"""
Project A: Baseline Installations API
Simple implementation returning only: id, name, location, status
"""

import json
from typing import Any, Dict, List
from datetime import datetime

# In-memory mock data
INSTALLATIONS_DATA = [
    {
        "id": "inst_9042",
        "name": "Aurora Ribbon",
        "location": {"lat": 40.1242, "lng": -74.1231, "district": "Riverside"},
        "status": "ACTIVE",
    },
    {
        "id": "inst_8801",
        "name": "Crystal Cascade",
        "location": {"lat": 40.7128, "lng": -74.0060, "district": "Downtown"},
        "status": "ACTIVE",
    },
    {
        "id": "inst_7654",
        "name": "Light Echo",
        "location": {"lat": 40.6892, "lng": -74.0445, "district": "Brooklyn"},
        "status": "INACTIVE",
    },
    {
        "id": "inst_5523",
        "name": "Sound Garden",
        "location": {"lat": 40.7489, "lng": -73.9680, "district": "Midtown"},
        "status": "ACTIVE",
    },
    {
        "id": "inst_4412",
        "name": "Pulse Generator",
        "location": {"lat": 40.7282, "lng": -73.7949, "district": "Queens"},
        "status": "ACTIVE",
    },
]


def handle_get_installations(request: Dict[str, Any]) -> Dict[str, Any]:
    """
    Project A baseline handler: returns only basic fields (id, name, location, status).
    No filtering, pagination, sorting, or expansions.
    
    Args:
        request: dict with optional 'query' and 'headers' keys
        
    Returns:
        dict with 'data' list of installations and 'meta' info
    """
    try:
        # Extract query params (in a real API, these would come from URL/body)
        query = request.get("query", {})
        
        # For baseline, we simply return all installations
        data = INSTALLATIONS_DATA.copy()
        
        # Simple response structure
        response = {
            "meta": {
                "total": len(data),
                "queryExecutionMs": 10,
            },
            "data": data,
            "warnings": [],
        }
        
        return response
        
    except Exception as e:
        return {
            "error": f"Internal server error: {str(e)}",
            "data": [],
            "meta": {"total": 0},
            "warnings": [],
        }
