"""Static data sources for the baseline installation API."""

from __future__ import annotations

INSTALLATIONS = [
    {
        "id": "inst_1001",
        "name": "Aurora Ribbon",
        "location": {"lat": 40.7128, "lng": -74.0060, "district": "Riverside"},
        "status": "ACTIVE",
        "featureTags": ["light", "interactive"],
        "hasLiveProgram": True,
        "lastInteractionAt": "2025-11-17T09:15:00Z",
    },
    {
        "id": "inst_1002",
        "name": "Sonic Bloom",
        "location": {"lat": 40.7135, "lng": -74.0021, "district": "Downtown"},
        "status": "ACTIVE",
        "featureTags": ["sound"],
        "hasLiveProgram": False,
        "lastInteractionAt": "2025-11-17T07:25:00Z",
    },
    {
        "id": "inst_1003",
        "name": "Horizon Loop",
        "location": {"lat": 40.7421, "lng": -73.9876, "district": "Midtown"},
        "status": "INACTIVE",
        "featureTags": ["interactive"],
        "hasLiveProgram": False,
        "lastInteractionAt": "2025-11-17T03:45:00Z",
    },
    {
        "id": "inst_1004",
        "name": "Chromatic Tide",
        "location": {"lat": 40.7011, "lng": -74.0125, "district": "Riverside"},
        "status": "ACTIVE",
        "featureTags": ["light", "sound"],
        "hasLiveProgram": True,
        "lastInteractionAt": "2025-11-17T08:45:00Z",
    },
    {
        "id": "inst_1005",
        "name": "Pulse Corridor",
        "location": {"lat": 40.7501, "lng": -74.0040, "district": "Harbor"},
        "status": "INACTIVE",
        "featureTags": ["interactive", "sound"],
        "hasLiveProgram": False,
        "lastInteractionAt": "2025-11-16T23:05:00Z",
    },
]


def get_installations() -> list[dict]:
    """Return all installations for the baseline project."""

    # The baseline API operates on a static snapshot and therefore simply
    # exposes the raw in-memory data without additional processing.
    return INSTALLATIONS.copy()
