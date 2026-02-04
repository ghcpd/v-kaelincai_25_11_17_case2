"""Static but structured data sources for the enhanced API."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

INSTALLATIONS: List[Dict] = [
    {
        "id": "inst_1001",
        "name": "Aurora Ribbon",
        "location": {"lat": 40.7128, "lng": -74.0060, "district": "Riverside"},
        "status": "ACTIVE",
        "featureTags": ["light", "interactive"],
        "hasLiveProgram": True,
        "lastInteractionAt": "2025-11-17T09:15:00Z",
        "operationalState": "DEGRADED",
        "degradationReason": "Ambient light sensor out of calibration",
    },
    {
        "id": "inst_1002",
        "name": "Sonic Bloom",
        "location": {"lat": 40.7135, "lng": -74.0021, "district": "Downtown"},
        "status": "ACTIVE",
        "featureTags": ["sound"],
        "hasLiveProgram": False,
        "lastInteractionAt": "2025-11-17T07:25:00Z",
        "operationalState": "NORMAL",
        "degradationReason": "",
    },
    {
        "id": "inst_1003",
        "name": "Horizon Loop",
        "location": {"lat": 40.7421, "lng": -73.9876, "district": "Midtown"},
        "status": "INACTIVE",
        "featureTags": ["interactive"],
        "hasLiveProgram": False,
        "lastInteractionAt": "2025-11-17T03:45:00Z",
        "operationalState": "CRITICAL",
        "degradationReason": "Controller unreachable",
    },
    {
        "id": "inst_1004",
        "name": "Chromatic Tide",
        "location": {"lat": 40.7011, "lng": -74.0125, "district": "Riverside"},
        "status": "ACTIVE",
        "featureTags": ["light", "sound"],
        "hasLiveProgram": True,
        "lastInteractionAt": "2025-11-17T08:45:00Z",
        "operationalState": "NORMAL",
        "degradationReason": "",
    },
    {
        "id": "inst_1005",
        "name": "Pulse Corridor",
        "location": {"lat": 40.7501, "lng": -74.0040, "district": "Harbor"},
        "status": "INACTIVE",
        "featureTags": ["interactive", "sound"],
        "hasLiveProgram": False,
        "lastInteractionAt": "2025-11-16T23:05:00Z",
        "operationalState": "OFFLINE",
        "degradationReason": "",
    },
]

HEALTH_METRICS: Dict[str, Dict[str, float]] = {
    "inst_1001": {
        "healthScore": 72,
        "avgInteractionPerHour": 184,
        "currentPowerLoadKw": 3.4,
        "lastFirmwareVersion": "2.7.1",
    },
    "inst_1002": {
        "healthScore": 90,
        "avgInteractionPerHour": 98,
        "currentPowerLoadKw": 1.9,
        "lastFirmwareVersion": "2.8.0",
    },
    "inst_1003": {
        "healthScore": 41,
        "avgInteractionPerHour": 12,
        "currentPowerLoadKw": 0.3,
        "lastFirmwareVersion": "1.9.4",
    },
    "inst_1004": {
        "healthScore": 81,
        "avgInteractionPerHour": 201,
        "currentPowerLoadKw": 3.8,
        "lastFirmwareVersion": "2.7.1",
    },
    "inst_1005": {
        "healthScore": 55,
        "avgInteractionPerHour": 44,
        "currentPowerLoadKw": 2.0,
        "lastFirmwareVersion": "2.3.0",
    },
}

PROGRAM_SCHEDULES: Dict[str, List[Dict[str, str]]] = {
    "inst_1001": [
        {
            "start": "2025-11-17T10:00:00Z",
            "end": "2025-11-17T10:15:00Z",
            "title": "Morning Pulse",
            "interactive": True,
        }
    ],
    "inst_1002": [
        {
            "start": "2025-11-17T11:00:00Z",
            "end": "2025-11-17T11:45:00Z",
            "title": "Sound Bath",
            "interactive": False,
        }
    ],
    "inst_1004": [
        {
            "start": "2025-11-17T09:30:00Z",
            "end": "2025-11-17T09:45:00Z",
            "title": "Spectrum Shift",
            "interactive": True,
        }
    ],
}

PREDICTIVE_MAINTENANCE: Dict[str, Dict[str, str]] = {
    "inst_1001": {
        "predictedFailureInHours": 76,
        "recommendedAction": "Schedule optical sensor recalibration",
        "modelVersion": "pm-v3.2",
    },
    "inst_1003": {
        "predictedFailureInHours": 6,
        "recommendedAction": "Dispatch technician to controller cabinet",
        "modelVersion": "pm-v3.2",
    },
}


def get_installations() -> List[Dict[str, Any]]:  # type: ignore[name-defined]
    return INSTALLATIONS.copy()


def get_health_metrics(installation_id: str) -> Optional[Dict[str, float]]:
    return HEALTH_METRICS.get(installation_id)


def get_program_schedule(installation_id: str) -> List[Dict[str, Any]]:  # type: ignore[name-defined]
    return PROGRAM_SCHEDULES.get(installation_id, [])


def get_predictive_maintenance(installation_id: str) -> Optional[Dict[str, str]]:
    return PREDICTIVE_MAINTENANCE.get(installation_id)
