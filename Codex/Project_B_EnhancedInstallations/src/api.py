"""Enhanced GET /api/v1/installations implementation."""

from __future__ import annotations

import datetime as dt
import time
from typing import Any, Dict, List, Sequence, Tuple

from .data_sources import (
    get_health_metrics,
    get_installations,
    get_predictive_maintenance,
    get_program_schedule,
)

ALLOWED_EXPANSIONS = {"metrics", "program", "next_maintenance"}
ALLOWED_SORT_FIELDS = {"healthScore", "lastInteractionAt", "name", "operationalState"}
MAX_SORT_FIELDS = 2


class ApiError(Exception):
    """Typed error for invalid requests."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def _parse_positive_int(value: Any, default: int, *, field_name: str) -> int:
    if value is None:
        return default
    try:
        int_value = int(value)
    except (TypeError, ValueError) as exc:  # pragma: no cover - explicit for clarity
        raise ApiError("INVALID_INTEGER", f"{field_name} must be a positive integer.") from exc
    if int_value <= 0:
        raise ApiError("INVALID_INTEGER", f"{field_name} must be > 0.")
    return int_value


def _parse_expand(raw: Any) -> List[str]:
    if not raw:
        return []
    if not isinstance(raw, str):
        raise ApiError("INVALID_EXPAND", "expand must be a comma separated string.")
    expansions = []
    seen = set()
    for token in raw.split(","):
        trimmed = token.strip()
        if not trimmed:
            continue
        if trimmed not in ALLOWED_EXPANSIONS:
            raise ApiError("INVALID_EXPAND", f"Unsupported expand token '{trimmed}'.")
        if trimmed in seen:
            continue
        seen.add(trimmed)
        expansions.append(trimmed)
    return expansions


def _parse_sort(raw: Any) -> List[Tuple[str, bool]]:
    if not raw:
        return [("name", True)]
    if not isinstance(raw, str):
        raise ApiError("INVALID_SORT", "sort must be a comma separated string.")
    parts = [segment.strip() for segment in raw.split(",") if segment.strip()]
    if len(parts) > MAX_SORT_FIELDS:
        raise ApiError("INVALID_SORT", f"At most {MAX_SORT_FIELDS} sort fields are supported.")
    parsed: List[Tuple[str, bool]] = []
    for part in parts:
        direction = True  # ASC by default
        field = part
        if ":" in part:
            field, direction_part = part.split(":", 1)
            direction_part = direction_part.lower()
            if direction_part not in {"asc", "desc"}:
                raise ApiError("INVALID_SORT", f"Unsupported sort direction '{direction_part}'.")
            direction = direction_part == "asc"
        if field not in ALLOWED_SORT_FIELDS:
            raise ApiError("INVALID_SORT", f"Unsupported sort field '{field}'.")
        parsed.append((field, direction))
    return parsed or [("name", True)]


def _parse_filters(query: Dict[str, Any]) -> Dict[str, Any]:
    filters: Dict[str, Any] = {}

    feature_tag = query.get("featureTag")
    if feature_tag is not None:
        if not isinstance(feature_tag, str):
            raise ApiError("INVALID_FILTER", "featureTag must be a string.")
        filters["featureTag"] = feature_tag

    district = query.get("district")
    if district is not None:
        if not isinstance(district, str):
            raise ApiError("INVALID_FILTER", "district must be a string.")
        filters["district"] = district

    min_health = query.get("minHealthScore")
    if min_health is not None:
        try:
            min_health_val = float(min_health)
        except (TypeError, ValueError) as exc:
            raise ApiError("INVALID_FILTER", "minHealthScore must be numeric.") from exc
        if min_health_val < 0:
            raise ApiError("INVALID_FILTER", "minHealthScore must be non-negative.")
        filters["minHealthScore"] = min_health_val

    has_live_program = query.get("hasLiveProgram")
    if has_live_program is not None:
        if isinstance(has_live_program, bool):
            filters["hasLiveProgram"] = has_live_program
        elif isinstance(has_live_program, str):
            lowered = has_live_program.strip().lower()
            if lowered not in {"true", "false"}:
                raise ApiError("INVALID_FILTER", "hasLiveProgram must be a boolean.")
            filters["hasLiveProgram"] = lowered == "true"
        elif isinstance(has_live_program, (int, float)):
            filters["hasLiveProgram"] = bool(has_live_program)
        else:
            raise ApiError("INVALID_FILTER", "hasLiveProgram must be boolean compatible.")

    return filters


def _matches_filters(installation: Dict[str, Any], filters: Dict[str, Any]) -> bool:
    if "featureTag" in filters and filters["featureTag"] not in installation.get("featureTags", []):
        return False

    if "district" in filters and filters["district"] != installation.get("location", {}).get("district"):
        return False

    if "hasLiveProgram" in filters and bool(installation.get("hasLiveProgram")) != filters["hasLiveProgram"]:
        return False

    if "minHealthScore" in filters:
        metrics = get_health_metrics(installation["id"]) or {}
        if metrics.get("healthScore", 0) < filters["minHealthScore"]:
            return False

    return True


def _health_score(installation: Dict[str, Any]) -> float:
    metrics = get_health_metrics(installation["id"])
    return float(metrics.get("healthScore", -1) if metrics else -1)


def _last_interaction(installation: Dict[str, Any]) -> float:
    value = installation.get("lastInteractionAt")
    if not value:
        return 0.0
    try:
        return dt.datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return 0.0


def _sort_installations(installations: List[Dict[str, Any]], sort_spec: Sequence[Tuple[str, bool]]) -> List[Dict[str, Any]]:
    def sort_key(installation: Dict[str, Any], field: str) -> Any:
        if field == "healthScore":
            return _health_score(installation)
        if field == "lastInteractionAt":
            return _last_interaction(installation)
        return installation.get(field)

    sorted_records = installations
    for field, asc in reversed(sort_spec):
        sorted_records = sorted(sorted_records, key=lambda inst, f=field: sort_key(inst, f), reverse=not asc)
    return sorted_records


def _build_item(
    installation: Dict[str, Any],
    *,
    expansions: Sequence[str],
    flags: Dict[str, Any],
    allow_program: bool,
    warnings: List[str],
) -> Dict[str, Any]:
    payload = {
        "id": installation["id"],
        "name": installation["name"],
        "location": installation["location"],
        "status": installation["status"],
    }

    if flags.get("operationalStateFullRollout", True):
        payload["operationalState"] = installation.get("operationalState")
        degradation_reason = installation.get("degradationReason")
        if payload["operationalState"] == "CRITICAL" and not degradation_reason:
            raise ApiError("INVALID_STATE", "CRITICAL installations must have a degradationReason.")
        if degradation_reason:
            payload["degradationReason"] = degradation_reason

    if "metrics" in expansions:
        payload["metrics"] = get_health_metrics(installation["id"]) or {}

    if "program" in expansions:
        if allow_program:
            payload["program"] = {"upcomingSlots": get_program_schedule(installation["id"])}
        else:
            warnings.append(
                f"Program expansion omitted for {installation['id']} due to weak-network safeguards."
            )

    if "next_maintenance" in expansions:
        if flags.get("enablePredictiveFields", True):
            maintenance = get_predictive_maintenance(installation["id"])
            if maintenance:
                payload["next_maintenance"] = maintenance
        else:
            warnings.append("Predictive fields disabled; next_maintenance omitted.")

    return payload


def _error_response(code: str, message: str) -> Dict[str, Any]:
    return {
        "meta": {"page": 1, "pageSize": 0, "total": 0, "totalPages": 0, "truncated": False, "queryExecutionMs": 0},
        "data": [],
        "warnings": [],
        "errors": [{"code": code, "message": message}],
    }


def handle_get_installations(request: Dict[str, Any]) -> Dict[str, Any]:
    started = time.time()
    query = request.get("query") or {}
    flags = request.get("flags") or {}

    try:
        page = _parse_positive_int(query.get("page"), 1, field_name="page")
        page_size = _parse_positive_int(query.get("pageSize"), 25, field_name="pageSize")
        expansions = _parse_expand(query.get("expand"))
        sort_spec = _parse_sort(query.get("sort"))
        filters = _parse_filters(query)
    except ApiError as err:
        return _error_response(err.code, str(err))

    installations = [inst for inst in get_installations() if _matches_filters(inst, filters)]

    installations = _sort_installations(installations, sort_spec)

    total = len(installations)
    start_index = (page - 1) * page_size
    slice_ = installations[start_index : start_index + page_size]

    warnings: List[str] = []
    allow_program = True
    if page_size > 50 and "program" in expansions:
        allow_program = False

    data: List[Dict[str, Any]] = []
    for installation in slice_:
        try:
            item = _build_item(
                installation,
                expansions=expansions,
                flags=flags,
                allow_program=allow_program,
                warnings=warnings,
            )
        except ApiError as err:
            return _error_response(err.code, str(err))
        data.append(item)

    meta = {
        "page": page,
        "pageSize": page_size,
        "total": total,
        "totalPages": (total + page_size - 1) // page_size if page_size else 0,
        "truncated": page * page_size < total,
        "queryExecutionMs": int((time.time() - started) * 1000),
    }
    if not allow_program and "program" in expansions:
        meta["programExpansionOmitted"] = True

    if start_index >= total and total > 0:
        warnings.append("Requested page exceeds available data.")

    response = {
        "meta": meta,
        "data": data,
        "warnings": warnings,
        "errors": [],
    }
    return response
