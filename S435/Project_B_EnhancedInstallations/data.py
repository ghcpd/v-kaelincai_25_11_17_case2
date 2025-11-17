"""
In-memory sample dataset for enhanced project with richer fields
"""
from datetime import datetime, timedelta

BASE_TIME = datetime(2025, 11, 17, 10, 0, 0)

INSTALLATIONS = []
for i in range(1, 61):
    inst = {
        "id": f"inst_{2000 + i}",
        "name": f"Installation {i}",
        "location": {
            "lat": 40.0 + (i * 0.01),
            "lng": -74.0 - (i * 0.01),
            "district": ["Riverside","Downtown","Uptown"][i % 3],
        },
        "status": "ACTIVE" if i % 6 != 0 else "INACTIVE",
        "metrics": {
            "healthScore": 30 + (i % 70),
            "avgInteractionPerHour": (i * 7) % 200,
            "currentPowerLoadKw": round(1.2 + (i % 10) * 0.3, 2),
            "lastFirmwareVersion": f"2.{i%5}.{i%10}",
        },
        "program": {
            "upcomingSlots": []
        },
        "feature_tags": ["light"] if i % 3 == 1 else (["sound"] if i % 3 == 2 else ["interactive"]),
        "lastInteractionAt": (BASE_TIME - timedelta(minutes=i * 7)).isoformat() + "Z",
        "predictive": {
            "predictedFailureInHours": None,
            "recommendedAction": None,
            "modelVersion": None,
        },
    }

    # some installations have programs in next 2 hours
    if i % 4 == 0:
        inst['program']['upcomingSlots'].append({
            "start": (BASE_TIME + timedelta(minutes=10 * (i % 6))).isoformat() + "Z",
            "end": (BASE_TIME + timedelta(minutes=10 * (i % 6) + 10)).isoformat() + "Z",
            "title": "Scheduled Program",
            "interactive": i % 2 == 0,
        })

    # some have predictive maintenance
    if i % 5 == 0:
        inst['predictive'] = {
            "predictedFailureInHours": float((i % 10) / 2 + 1.5),
            "recommendedAction": "Replace motor" if i % 2 == 0 else "Schedule onsite inspection",
            "modelVersion": "v1.2.3",
        }

    INSTALLATIONS.append(inst)
