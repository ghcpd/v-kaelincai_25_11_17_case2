from typing import Dict, List

INSTALLATIONS = [
    {
        "id": "inst_9042",
        "name": "Aurora Ribbon",
        "location": {"lat": 40.1242, "lng": -74.1231, "district": "Riverside"},
        "status": "ACTIVE",
        "featureTags": ["light", "interactive"],
        "hasLiveProgram": True,
        "healthScore": 72,
        "avgInteractionPerHour": 184,
        "currentPowerLoadKw": 3.4,
        "lastFirmwareVersion": "2.7.1",
        "operationalState": "DEGRADED",
        "degradationReason": "Sensor latency spikes near Riverside sensor cluster",
        "lastInteractionAt": "2025-11-17T09:45:00Z",
    },
    {
        "id": "inst_8741",
        "name": "Harbor Pulse",
        "location": {"lat": 40.0921, "lng": -74.2335, "district": "Harbor"},
        "status": "ACTIVE",
        "featureTags": ["interactive screen"],
        "hasLiveProgram": False,
        "healthScore": 88,
        "avgInteractionPerHour": 210,
        "currentPowerLoadKw": 5.1,
        "lastFirmwareVersion": "3.1.0",
        "operationalState": "NORMAL",
        "lastInteractionAt": "2025-11-17T09:12:00Z",
    },
    {
        "id": "inst_2193",
        "name": "Sky Lattice",
        "location": {"lat": 40.1288, "lng": -74.1034, "district": "Riverside"},
        "status": "ACTIVE",
        "featureTags": ["sound"],
        "hasLiveProgram": True,
        "healthScore": 65,
        "avgInteractionPerHour": 91,
        "currentPowerLoadKw": 2.8,
        "lastFirmwareVersion": "2.5.4",
        "operationalState": "NORMAL",
        "lastInteractionAt": "2025-11-17T09:30:00Z",
    },
    {
        "id": "inst_3300",
        "name": "Storm Lantern",
        "location": {"lat": 40.0812, "lng": -74.2011, "district": "Harbor"},
        "status": "INACTIVE",
        "featureTags": ["light"],
        "hasLiveProgram": False,
        "healthScore": 15,
        "avgInteractionPerHour": 12,
        "currentPowerLoadKw": 0.6,
        "lastFirmwareVersion": "1.9.8",
        "operationalState": "CRITICAL",
        "degradationReason": "Transformer fault predicted in 18 hours",
        "lastInteractionAt": "2025-11-17T08:50:00Z",
    },
    {
        "id": "inst_7765",
        "name": "Market Chimes",
        "location": {"lat": 40.1420, "lng": -74.1735, "district": "Market"},
        "status": "ACTIVE",
        "featureTags": ["sound", "interactive screen"],
        "hasLiveProgram": True,
        "healthScore": 92,
        "avgInteractionPerHour": 230,
        "currentPowerLoadKw": 4.3,
        "lastFirmwareVersion": "2.9.0",
        "operationalState": "NORMAL",
        "lastInteractionAt": "2025-11-17T09:55:00Z",
    },
]

HEALTH_SCORE_TABLE = {inst["id"]: inst["healthScore"] for inst in INSTALLATIONS}

PROGRAM_SCHEDULES: Dict[str, List[Dict]] = {
    "inst_9042": [
        {
            "start": "2025-11-17T10:00:00Z",
            "end": "2025-11-17T10:15:00Z",
            "title": "Morning Pulse",
            "interactive": True,
        },
        {
            "start": "2025-11-17T10:30:00Z",
            "end": "2025-11-17T10:45:00Z",
            "title": "Ribbon Echo",
            "interactive": False,
        },
    ],
    "inst_2193": [
        {
            "start": "2025-11-17T10:05:00Z",
            "end": "2025-11-17T10:20:00Z",
            "title": "Sound Weave",
            "interactive": True,
        }
    ],
    "inst_7765": [
        {
            "start": "2025-11-17T10:25:00Z",
            "end": "2025-11-17T10:40:00Z",
            "title": "Market Pulse",
            "interactive": True,
        }
    ],
}

PREDICTIVE_MAINTENANCE_TABLE: Dict[str, Dict] = {
    "inst_9042": {
        "predictedFailureInHours": 18,
        "recommendedAction": "Schedule sensor recalibration",
        "modelVersion": "pm_v1.2",
    },
    "inst_8741": {
        "predictedFailureInHours": 240,
        "recommendedAction": "Standard quarterly check",
        "modelVersion": "pm_v1.0",
    },
    "inst_2193": {
        "predictedFailureInHours": 96,
        "recommendedAction": "Verify power conditioning",
        "modelVersion": "pm_v1.1",
    },
    "inst_3300": {
        "predictedFailureInHours": 12,
        "recommendedAction": "Dispatch transformer crew",
        "modelVersion": "pm_v1.3",
    },
    "inst_7765": {
        "predictedFailureInHours": 180,
        "recommendedAction": "Hold firmware upgrade slot",
        "modelVersion": "pm_v1.2",
    },
}


def get_program_slots(installation_id: str) -> List[Dict]:
    """Return the cached program window schedule for the installation."""
    return PROGRAM_SCHEDULES.get(installation_id, [])


def get_predictive_entry(installation_id: str) -> Dict:
    """Return the predictive maintenance payload for the installation."""
    return PREDICTIVE_MAINTENANCE_TABLE.get(installation_id, {})


def get_health_score(installation_id: str) -> int:
    """Return the precomputed health score for the installation."""
    return HEALTH_SCORE_TABLE.get(installation_id, 50)
