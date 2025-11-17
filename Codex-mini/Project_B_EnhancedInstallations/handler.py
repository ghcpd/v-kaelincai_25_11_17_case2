import math
import time
from datetime import datetime
from typing import Any, Dict, List, Tuple

from Project_B_EnhancedInstallations.data import (
    INSTALLATIONS,
    get_health_score,
    get_predictive_entry,
    get_program_slots,
)

ALLOWED_SORT_FIELDS = {"healthScore", "lastInteractionAt"}
ALLOWED_EXPANSIONS = {"metrics", "program", "next_maintenance"}
MAX_SORT_FIELDS = 2


def _parse_iso_timestamp(timestamp_str: str) -> float:
    if not timestamp_str:
        return 0
    normalized = timestamp_str
    if normalized.endswith("Z"):
        normalized = normalized[:-1] + "+00:00"
    try:
        return datetime.fromisoformat(normalized).timestamp()
    except ValueError:
        return 0


def _parse_positive_int(value: Any, default: int) -> int:
    if value is None:
        return default
    if isinstance(value, (int, float)):
        int_value = int(value)
    else:
        int_value = int(str(value))
    if int_value <= 0:
        raise ValueError("page and pageSize must be positive integers")
    return int_value


def _parse_boolean(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in {"1", "true", "yes"}:
        return True
    if text in {"0", "false", "no"}:
        return False
    raise ValueError("hasLiveProgram must be a boolean")


def _parse_sort_string(sort_value: Any) -> List[Tuple[str, str]]:
    if not sort_value:
        return [("healthScore", "desc")]
    raw = str(sort_value)
    entries = [entry.strip() for entry in raw.split(",") if entry.strip()]
    if not entries:
        return [("healthScore", "desc")]
    if len(entries) > MAX_SORT_FIELDS:
        raise ValueError("A maximum of 2 sort fields is allowed")
    parsed: List[Tuple[str, str]] = []
    for entry in entries:
        parts = entry.split(":")
        field = parts[0].strip()
        direction = parts[1].strip().lower() if len(parts) > 1 else "desc"
        if field not in ALLOWED_SORT_FIELDS:
            raise ValueError(f"Unsupported sort field '{field}'")
        if direction not in {"asc", "desc"}:
            raise ValueError(f"Invalid sort direction '{direction}'")
        parsed.append((field, direction))
    return parsed


def _parse_expansions(expand_value: Any) -> List[str]:
    if not expand_value:
        return []
    raw = str(expand_value)
    tokens = [token.strip() for token in raw.split(",") if token.strip()]
    expansions = []
    for token in tokens:
        if token not in ALLOWED_EXPANSIONS:
            raise ValueError(f"Unsupported expansion '{token}'")
        if token not in expansions:
            expansions.append(token)
    return expansions


def _apply_filters(installs: List[Dict], filters: Dict[str, Any]) -> List[Dict]:
    filtered = []
    for inst in installs:
        if filters["district"]:
            if inst["location"].get("district", "").lower() != filters["district"].lower():
                continue
        if filters["featureTag"]:
            tags = [tag.lower() for tag in inst.get("featureTags", [])]
            if filters["featureTag"].lower() not in tags:
                continue
        if filters["minHealthScore"] is not None:
            if inst.get("healthScore", 0) < filters["minHealthScore"]:
                continue
        if filters["hasLiveProgram"] is not None:
            if inst.get("hasLiveProgram") != filters["hasLiveProgram"]:
                continue
        filtered.append(inst)
    return filtered


def _sort_installations(installs: List[Dict], sort_order: List[Tuple[str, str]]) -> List[Dict]:
    def sort_key(inst: Dict[str, Any]) -> Tuple:
        keys = []
        for field, direction in sort_order:
            if field == "healthScore":
                value = inst.get("healthScore", 0)
            else:
                value = _parse_iso_timestamp(inst.get(field, ""))
            value = float(value)
            keys.append(-value if direction == "desc" else value)
        return tuple(keys)

    return sorted(installs, key=sort_key)


def _build_error_response(
    message: str, page: int = 1, page_size: int = 0
) -> Dict[str, Any]:
    return {
        "meta": {
            "page": page,
            "pageSize": page_size,
            "total": 0,
            "totalPages": 0,
            "truncated": False,
            "queryExecutionMs": 0,
            "expansionsRequested": [],
        },
        "data": [],
        "warnings": [],
        "error": message,
    }


def handle_get_installations(request: Dict) -> Dict:
    start_time = time.time()
    query = request.get("query", {}) or {}
    flags = request.get("flags", {}) or {}

    try:
        page = _parse_positive_int(query.get("page"), 1)
        page_size = _parse_positive_int(query.get("pageSize"), 20)
    except ValueError as error:
        return _build_error_response(str(error))

    try:
        filters = {
            "district": query.get("district"),
            "featureTag": query.get("featureTag"),
            "minHealthScore": None
            if query.get("minHealthScore") is None
            else float(query.get("minHealthScore")),
            "hasLiveProgram": None
            if query.get("hasLiveProgram") is None
            else _parse_boolean(query.get("hasLiveProgram")),
        }
    except ValueError as error:
        return _build_error_response(str(error), page, page_size)

    if filters["minHealthScore"] is not None and filters["minHealthScore"] < 0:
        return _build_error_response(
            "minHealthScore must be a non-negative number", page, page_size
        )

    try:
        expansions = _parse_expansions(query.get("expand"))
        sort_order = _parse_sort_string(query.get("sort"))
    except ValueError as error:
        return _build_error_response(str(error), page, page_size)

    filtered = _apply_filters(INSTALLATIONS, filters)
    sorted_installations = _sort_installations(filtered, sort_order)

    total = len(sorted_installations)
    total_pages = max(1, math.ceil(total / page_size)) if total else 1
    if page > total_pages:
        sliced = []
    else:
        start = (page - 1) * page_size
        end = start + page_size
        sliced = sorted_installations[start:end]

    program_requested = "program" in expansions
    program_included = program_requested and page_size <= 50
    warnings: List[str] = []
    if program_requested and not program_included:
        warnings.append(
            "program expansion omitted for large pageSize; reduce pageSize for schedules"
        )

    metadata: Dict[str, Any] = {
        "page": page,
        "pageSize": page_size,
        "total": total,
        "totalPages": total_pages,
        "truncated": page > total_pages,
        "queryExecutionMs": max(1, int((time.time() - start_time) * 1000)),
        "expansionsRequested": expansions,
        "programIncluded": program_included,
    }

    include_operational_rollout = bool(flags.get("operationalStateFullRollout", False))

    predictive_warned = False
    data = []
    for inst in sliced:
        item = {
            "id": inst["id"],
            "name": inst["name"],
            "location": inst["location"],
            "status": inst["status"],
        }
        include_operational_state = include_operational_rollout or inst.get(
            "operationalState"
        ) != "NORMAL"
        if include_operational_state:
            item["operationalState"] = inst.get("operationalState", "NORMAL")
            if item["operationalState"] == "CRITICAL":
                item["degradationReason"] = inst.get(
                    "degradationReason", "Critical degradation detected"
                )

        if "metrics" in expansions:
            item["metrics"] = {
                "healthScore": get_health_score(inst["id"]),
                "avgInteractionPerHour": inst.get("avgInteractionPerHour", 0),
                "currentPowerLoadKw": inst.get("currentPowerLoadKw", 0.0),
                "lastFirmwareVersion": inst.get("lastFirmwareVersion"),
            }

        if "program" in expansions and program_included:
            item["program"] = {"upcomingSlots": get_program_slots(inst["id"])}

        predictive_allowed = bool(flags.get("enablePredictiveFields", True))
        if "next_maintenance" in expansions:
            if predictive_allowed:
                predictive = get_predictive_entry(inst["id"])
                if predictive:
                    item["next_maintenance"] = predictive
            elif not predictive_warned:
                warnings.append("next_maintenance expansion skipped because predictive flag is off")
                predictive_warned = True

        data.append(item)

    return {
        "meta": metadata,
        "data": data,
        "warnings": warnings,
    }
