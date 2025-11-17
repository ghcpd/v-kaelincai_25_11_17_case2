import time
from typing import List, Dict, Any

# Sample in-memory dataset with metrics, programs, and maintenance
INSTALLATIONS = [
    {"id": "inst_9042", "name": "Aurora Ribbon", "location": {"lat":40.1242, "lng":-74.1231, "district":"Riverside"}, "status":"ACTIVE", "featureTags":["light","interactive"], "healthScore":72, "avgInteractionPerHour":184, "currentPowerLoadKw":3.4, "lastFirmwareVersion":"2.7.1", "hasLiveProgram": True, "lastInteractionAt":"2025-11-17T09:58:00Z"},
    {"id": "inst_9043", "name": "Holo Tree", "location": {"lat":40.2232, "lng":-74.2231, "district":"Midtown"}, "status":"ACTIVE", "featureTags":["sound"], "healthScore":88, "avgInteractionPerHour":44, "currentPowerLoadKw":1.1, "lastFirmwareVersion":"3.1.0", "hasLiveProgram": False, "lastInteractionAt":"2025-11-17T09:40:00Z"},
    {"id": "inst_9044", "name": "Soundfall", "location": {"lat":40.3232, "lng":-74.3231, "district":"Riverside"}, "status":"INACTIVE", "featureTags":["sound"], "healthScore":55, "avgInteractionPerHour":10, "currentPowerLoadKw":0.2, "lastFirmwareVersion":"2.6.7", "hasLiveProgram": True, "lastInteractionAt":"2025-11-17T09:00:00Z"},
    {"id": "inst_9045", "name": "Glint Screen", "location": {"lat":40.4232, "lng":-74.4231, "district":"Downtown"}, "status":"ACTIVE", "featureTags":["interactive"], "healthScore":45, "avgInteractionPerHour":12, "currentPowerLoadKw":0.5, "lastFirmwareVersion":"1.2.0", "hasLiveProgram": False, "lastInteractionAt":"2025-11-17T09:53:00Z"},
    {"id": "inst_9046", "name": "Night Bloom", "location": {"lat":40.5232, "lng":-74.5231, "district":"Riverside"}, "status":"ACTIVE", "featureTags":["light"], "healthScore":95, "avgInteractionPerHour":280, "currentPowerLoadKw":4.0, "lastFirmwareVersion":"3.0.2", "hasLiveProgram": True, "lastInteractionAt":"2025-11-17T09:59:30Z"},
]

# predictive maintenance table
PREDICTIVE = {
    "inst_9042": {"predictedFailureInHours":24, "recommendedAction":"Schedule firmware check", "modelVersion":"pm-v1"},
    "inst_9043": {"predictedFailureInHours":72, "recommendedAction":"Monitor logs", "modelVersion":"pm-v1"},
}

# programs provider stub
PROGRAMS = {
    "inst_9042": [{"start":"2025-11-17T10:00:00Z","end":"2025-11-17T10:15:00Z","title":"Morning Pulse","interactive":True}],
    "inst_9043": [],
    "inst_9044": [{"start":"2025-11-17T10:30:00Z","end":"2025-11-17T10:45:00Z","title":"Sound Bath","interactive":False}],
}


ALLOWED_EXPANDS = {"metrics","program","next_maintenance"}
ALLOWED_SORT_FIELDS = {"healthScore","lastInteractionAt","id","name"}
MAX_SORT_FIELDS = 2


def parse_sort(sort_str: str) -> List[tuple]:
    if not sort_str:
        return []
    parts = sort_str.split(",")
    if len(parts) > MAX_SORT_FIELDS:
        raise ValueError("max 2 sort fields allowed")
    result = []
    for p in parts:
        if ":" in p:
            f, dir = p.split(":",1)
            dir = dir.lower()
            if dir not in ("asc","desc"):
                raise ValueError("invalid sort direction")
        else:
            f = p
            dir = "asc"
        if f not in ALLOWED_SORT_FIELDS:
            raise ValueError("invalid sort field")
        result.append((f,dir))
    return result


def apply_sort(items: List[dict], sort_keys: List[tuple]) -> List[dict]:
    def safe_key(k, x):
        val = x.get(k)
        if val is None:
            # ensure consistent compare for None values
            return "" if isinstance(val, str) else -1
        return val
    for key,dir in reversed(sort_keys):
        reverse = dir == "desc"
        items.sort(key=lambda x, k=key: safe_key(k, x), reverse=reverse)
    return items


def handle_get_installations(request: dict) -> dict:
    start_ms = time.time()
    q = request.get("query",{})
    headers = request.get("headers",{})
    flags = request.get("flags",{})
    enable_predictive = flags.get("enablePredictiveFields", True)
    operational_full = flags.get("operationalStateFullRollout", True)

    # Basic filters
    feature = q.get("featureTag")
    district = q.get("district")
    min_health = q.get("minHealthScore")
    has_live = q.get("hasLiveProgram")

    # pagination
    page = max(1,int(q.get("page",1)))
    page_size = int(q.get("pageSize",10))
    if page_size <= 0:
        page_size = 10

    # sorting
    sort = q.get("sort")
    sort_keys = []
    if sort:
        sort_keys = parse_sort(sort)

    # expand
    expand_tokens = set()
    if "expand" in q and q.get("expand"):
        for token in q.get("expand","").split(","):
            token = token.strip()
            if token:
                if token not in ALLOWED_EXPANDS:
                    raise ValueError("unknown expand token")
                expand_tokens.add(token)

    # Weak-network optimization
    warnings = []
    if page_size > 50 and "program" in expand_tokens:
        expand_tokens.remove("program")
        warnings.append("program expansion omitted due to large pageSize optimization")

    # Filter pipeline
    items = INSTALLATIONS.copy()
    def matches(item):
        hv = has_live
        if feature and feature not in item.get("featureTags",[]):
            return False
        if district and district != item.get("location",{}).get("district"):
            return False
        if min_health is not None:
            try:
                if int(min_health) > int(item.get("healthScore",0)):
                    return False
            except Exception:
                return False
        if hv is not None:
            # support string booleans
            if isinstance(hv,str):
                hv_bool = hv.lower() in ("1","true","yes")
            else:
                hv_bool = bool(hv)
            if bool(item.get("hasLiveProgram",False)) != hv_bool:
                return False
        return True
    items = [i for i in items if matches(i)]

    # Sorting
    if sort_keys:
        items = apply_sort(items, sort_keys)

    total = len(items)
    total_pages = max(1,(total + page_size -1)//page_size)
    if page > total_pages:
        page = total_pages
    start = (page-1)*page_size
    end = start + page_size
    page_items = items[start:end]

    data = []
    for it in page_items:
        base = {"id": it["id"], "name": it["name"], "location": it["location"], "status": it["status"]}
        # operational state
        hs = int(it.get("healthScore", 0))
        if hs >= 80:
            op_state = "NORMAL"
            degradation = None
        elif hs >= 60:
            op_state = "DEGRADED"
            degradation = "Reduced responsiveness"
        elif hs >= 30:
            op_state = "CRITICAL"
            degradation = "Intermittent failures"
        else:
            op_state = "OFFLINE"
            degradation = "No response"
        if not operational_full and op_state == "CRITICAL":
            op_state = "DEGRADED"
            degradation = None
        base["operationalState"] = op_state
        if op_state == "CRITICAL":
            base["degradationReason"] = degradation
        # expansions
        if "metrics" in expand_tokens:
            base["metrics"] = {
                "healthScore": it.get("healthScore"),
                "avgInteractionPerHour": it.get("avgInteractionPerHour"),
                "currentPowerLoadKw": it.get("currentPowerLoadKw"),
                "lastFirmwareVersion": it.get("lastFirmwareVersion"),
            }
        if "program" in expand_tokens:
            base["program"] = {"upcomingSlots": PROGRAMS.get(it["id"], []) }
        if "next_maintenance" in expand_tokens and enable_predictive:
            base["next_maintenance"] = PREDICTIVE.get(it["id"], None)
        data.append(base)

    meta = {"page": page, "pageSize": page_size, "total": total, "totalPages": total_pages, "queryExecutionMs": int((time.time()-start_ms)*1000)}
    return {"meta": meta, "data": data, "warnings": warnings}
