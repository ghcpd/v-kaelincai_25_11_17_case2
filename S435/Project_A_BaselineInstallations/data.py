"""
In-memory sample dataset for baseline project
"""
from datetime import datetime, timedelta

BASE_TIME = datetime(2025, 11, 17, 10, 0, 0)

INSTALLATIONS = []
for i in range(1, 31):
    inst = {
        "id": f"inst_{1000 + i}",
        "name": f"Installation {i}",
        "location": {
            "lat": 40.0 + (i * 0.01),
            "lng": -74.0 - (i * 0.01),
            "district": ["Riverside","Downtown","Uptown"][i % 3],
        },
        "status": "ACTIVE" if i % 6 != 0 else "INACTIVE",
        # Advanced fields intentionally present but baseline ignores them
        "metrics": {
            "healthScore": 50 + (i % 50),
            "avgInteractionPerHour": (i * 10) % 200,
            "currentPowerLoadKw": 1.5 + (i % 10) * 0.2,
            "lastFirmwareVersion": f"2.{i%5}.{i%10}",
        },
        "program": {
            "upcomingSlots": [
                {
                    "start": (BASE_TIME + timedelta(minutes=15 * (i % 4))).isoformat() + "Z",
                    "end": (BASE_TIME + timedelta(minutes=15 * (i % 4) + 10)).isoformat() + "Z",
                    "title": "Demo Slot",
                    "interactive": i % 2 == 0,
                }
            ]
        },
        "lastInteractionAt": (BASE_TIME - timedelta(minutes=i * 7)).isoformat() + "Z",
    }
    INSTALLATIONS.append(inst)
