"""
Project B: Enhanced Installations API
Implements:
- Filtering: featureTag, district, minHealthScore, hasLiveProgram
- Expansion mechanism: metrics, program, next_maintenance
- Pagination & sorting: page, pageSize, sort with max 2 fields
- Enhanced status: operationalState with degradationReason
- Weak-network optimization: pageSize > 50 omits program
- Backward compatibility: no expand = baseline fields + operationalState
"""

import json
import re
from typing import Any, Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict

# ==================== Mock Data & Configuration ====================

@dataclass
class Installation:
    id: str
    name: str
    location: Dict[str, Any]
    status: str
    operationalState: str
    degradationReason: Optional[str] = None
    featureTags: Optional[List[str]] = None
    healthScore: float = 85.0
    avgInteractionPerHour: float = 150.0
    currentPowerLoadKw: float = 2.5
    lastFirmwareVersion: str = "2.7.1"
    predictedFailureInHours: Optional[int] = None
    recommendedAction: Optional[str] = None
    modelVersion: Optional[str] = None
    
    def __post_init__(self):
        if self.featureTags is None:
            self.featureTags = []


# Installation dataset with features
INSTALLATIONS_DATA = [
    Installation(
        id="inst_9042",
        name="Aurora Ribbon",
        location={"lat": 40.1242, "lng": -74.1231, "district": "Riverside"},
        status="ACTIVE",
        operationalState="DEGRADED",
        degradationReason="Power load exceeds threshold",
        featureTags=["light", "interactive"],
        healthScore=72.0,
        avgInteractionPerHour=184.0,
        currentPowerLoadKw=3.4,
        predictedFailureInHours=48,
        recommendedAction="Check power supply",
        modelVersion="v1.2",
    ),
    Installation(
        id="inst_8801",
        name="Crystal Cascade",
        location={"lat": 40.7128, "lng": -74.0060, "district": "Downtown"},
        status="ACTIVE",
        operationalState="NORMAL",
        featureTags=["sound", "light"],
        healthScore=92.0,
        avgInteractionPerHour=267.0,
        currentPowerLoadKw=2.1,
        predictedFailureInHours=720,
        recommendedAction="Routine maintenance",
        modelVersion="v1.2",
    ),
    Installation(
        id="inst_7654",
        name="Light Echo",
        location={"lat": 40.6892, "lng": -74.0445, "district": "Brooklyn"},
        status="INACTIVE",
        operationalState="OFFLINE",
        degradationReason="Offline for repairs",
        featureTags=["light"],
        healthScore=15.0,
        avgInteractionPerHour=0.0,
        currentPowerLoadKw=0.0,
        predictedFailureInHours=0,
        recommendedAction="Emergency repair",
        modelVersion="v1.1",
    ),
    Installation(
        id="inst_5523",
        name="Sound Garden",
        location={"lat": 40.7489, "lng": -73.9680, "district": "Midtown"},
        status="ACTIVE",
        operationalState="NORMAL",
        featureTags=["sound", "interactive"],
        healthScore=88.0,
        avgInteractionPerHour=156.0,
        currentPowerLoadKw=2.3,
        predictedFailureInHours=240,
        recommendedAction="Update firmware",
        modelVersion="v1.3",
    ),
    Installation(
        id="inst_4412",
        name="Pulse Generator",
        location={"lat": 40.7282, "lng": -73.7949, "district": "Queens"},
        status="ACTIVE",
        operationalState="CRITICAL",
        degradationReason="Health score critically low, communication timeouts",
        featureTags=["light", "interactive", "screen"],
        healthScore=35.0,
        avgInteractionPerHour=12.0,
        currentPowerLoadKw=1.8,
        predictedFailureInHours=6,
        recommendedAction="Immediate intervention required",
        modelVersion="v1.0",
    ),
    Installation(
        id="inst_3301",
        name="Ambient Glow",
        location={"lat": 40.6501, "lng": -73.9496, "district": "Brooklyn"},
        status="ACTIVE",
        operationalState="NORMAL",
        featureTags=["light"],
        healthScore=79.0,
        avgInteractionPerHour=98.0,
        currentPowerLoadKw=2.0,
        predictedFailureInHours=360,
        recommendedAction="Monitor temperature",
        modelVersion="v1.2",
    ),
    Installation(
        id="inst_2210",
        name="Interactive Canvas",
        location={"lat": 40.7549, "lng": -73.9840, "district": "Downtown"},
        status="ACTIVE",
        operationalState="NORMAL",
        featureTags=["interactive", "screen"],
        healthScore=86.0,
        avgInteractionPerHour=423.0,
        currentPowerLoadKw=4.2,
        predictedFailureInHours=168,
        recommendedAction="Screen replacement scheduled",
        modelVersion="v1.3",
    ),
]

# Program schedule (upcoming slots for the next ~2 hours)
PROGRAM_SCHEDULES = {
    "inst_9042": [
        {"start": "2025-11-17T10:00:00Z", "end": "2025-11-17T10:15:00Z", "title": "Morning Pulse", "interactive": True},
        {"start": "2025-11-17T10:30:00Z", "end": "2025-11-17T11:00:00Z", "title": "Energy Flow", "interactive": False},
    ],
    "inst_8801": [
        {"start": "2025-11-17T10:15:00Z", "end": "2025-11-17T10:45:00Z", "title": "Crystal Cascade Show", "interactive": False},
    ],
    "inst_5523": [
        {"start": "2025-11-17T10:00:00Z", "end": "2025-11-17T11:00:00Z", "title": "Sound Garden Concert", "interactive": True},
    ],
    "inst_2210": [
        {"start": "2025-11-17T10:05:00Z", "end": "2025-11-17T10:20:00Z", "title": "Interactive Art", "interactive": True},
        {"start": "2025-11-17T10:35:00Z", "end": "2025-11-17T11:30:00Z", "title": "Digital Canvas", "interactive": True},
    ],
}

# Configuration
CONFIG = {
    "enablePredictiveFields": True,
    "operationalStateFullRollout": True,
    "maxSortFields": 2,
    "maxPageSize": 100,
    "defaultPageSize": 20,
    "weakNetworkThreshold": 50,  # pageSize > 50 triggers weak-network optimization
    "expandedFields": {
        "metrics": {"healthScore", "avgInteractionPerHour", "currentPowerLoadKw", "lastFirmwareVersion"},
        "program": {"upcomingSlots"},
        "next_maintenance": {"predictedFailureInHours", "recommendedAction", "modelVersion"},
    },
}


# ==================== Parsing & Validation ====================

def parse_sort_string(sort_str: str) -> Tuple[List[Tuple[str, str]], List[str]]:
    """
    Parse sort string like 'healthScore:desc,lastInteractionAt:asc'
    Returns: (list of (field, direction), list of errors)
    """
    errors = []
    sort_fields = []
    
    if not sort_str or not isinstance(sort_str, str):
        return sort_fields, errors
    
    pairs = sort_str.split(",")
    
    if len(pairs) > CONFIG["maxSortFields"]:
        errors.append(f"Sort limit exceeded: {len(pairs)} > {CONFIG['maxSortFields']}")
        pairs = pairs[:CONFIG["maxSortFields"]]
    
    for pair in pairs:
        pair = pair.strip()
        if ":" in pair:
            field, direction = pair.rsplit(":", 1)
            field = field.strip()
            direction = direction.strip().lower()
            
            if direction not in ["asc", "desc"]:
                errors.append(f"Invalid sort direction: {direction}")
                continue
            
            if not field or not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", field):
                errors.append(f"Invalid sort field name: {field}")
                continue
            
            sort_fields.append((field, direction))
        else:
            errors.append(f"Invalid sort format (use 'field:direction'): {pair}")
    
    return sort_fields, errors


def parse_expand_string(expand_str: str) -> Tuple[set, List[str]]:
    """
    Parse expand string like 'metrics,program,next_maintenance'
    Returns: (set of expansions, list of errors)
    """
    errors = []
    expansions = set()
    
    if not expand_str or not isinstance(expand_str, str):
        return expansions, errors
    
    valid_expansions = set(CONFIG["expandedFields"].keys())
    tokens = [t.strip() for t in expand_str.split(",")]
    
    for token in tokens:
        if token not in valid_expansions:
            errors.append(f"Unknown expansion: {token}")
        else:
            expansions.add(token)
    
    return expansions, errors


def validate_filters(query: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:
    """
    Validate and normalize filter values.
    Returns: (cleaned filters, list of errors)
    """
    errors = []
    filters = {}
    
    # featureTag - string
    if "featureTag" in query:
        if not isinstance(query["featureTag"], str):
            errors.append(f"featureTag must be string, got {type(query['featureTag'])}")
        else:
            filters["featureTag"] = query["featureTag"].lower()
    
    # district - string
    if "district" in query:
        if not isinstance(query["district"], str):
            errors.append(f"district must be string, got {type(query['district'])}")
        else:
            filters["district"] = query["district"]
    
    # minHealthScore - float, 0-100
    if "minHealthScore" in query:
        try:
            score = float(query["minHealthScore"])
            if score < 0 or score > 100:
                errors.append(f"minHealthScore out of range: {score}")
            else:
                filters["minHealthScore"] = score
        except (ValueError, TypeError):
            errors.append(f"minHealthScore must be numeric, got {query['minHealthScore']}")
    
    # hasLiveProgram - boolean
    if "hasLiveProgram" in query:
        val = query["hasLiveProgram"]
        if isinstance(val, bool):
            filters["hasLiveProgram"] = val
        elif isinstance(val, str):
            if val.lower() in ["true", "1", "yes"]:
                filters["hasLiveProgram"] = True
            elif val.lower() in ["false", "0", "no"]:
                filters["hasLiveProgram"] = False
            else:
                errors.append(f"Invalid boolean: {val}")
        else:
            errors.append(f"hasLiveProgram must be boolean, got {type(val)}")
    
    return filters, errors


# ==================== Filtering & Sorting ====================

def apply_filters(data: List[Installation], filters: Dict[str, Any]) -> List[Installation]:
    """Apply filters to installations"""
    result = data
    
    if "featureTag" in filters:
        tag = filters["featureTag"].lower()
        result = [i for i in result if tag in [t.lower() for t in (i.featureTags or [])]]
    
    if "district" in filters:
        district = filters["district"]
        result = [i for i in result if i.location.get("district") == district]
    
    if "minHealthScore" in filters:
        score = filters["minHealthScore"]
        result = [i for i in result if i.healthScore >= score]
    
    if "hasLiveProgram" in filters and filters["hasLiveProgram"]:
        result = [i for i in result if i.id in PROGRAM_SCHEDULES]
    
    return result


def apply_sorting(data: List[Installation], sort_fields: List[Tuple[str, str]]) -> List[Installation]:
    """Apply multi-field sorting"""
    result = sorted(data, key=lambda x: _get_sort_key(x, sort_fields), reverse=False)
    return result


def _get_sort_key(inst: Installation, sort_fields: List[Tuple[str, str]]) -> tuple:
    """Generate sort key for an installation"""
    keys = []
    for field, direction in reversed(sort_fields):  # Reverse for stable sort
        val = getattr(inst, field, None)
        if val is None:
            val = "" if isinstance(val, str) else float('inf')
        if direction == "desc":
            # For descending, negate numbers
            if isinstance(val, (int, float)):
                keys.append(-val)
            else:
                # For strings, use reverse comparison (crude approximation)
                keys.append((1, val))
        else:
            if isinstance(val, (int, float)):
                keys.append(val)
            else:
                keys.append((0, val))
    return tuple(keys)


# ==================== Response Building ====================

def get_metrics(inst: Installation) -> Dict[str, Any]:
    """Get metrics expansion for an installation"""
    return {
        "healthScore": inst.healthScore,
        "avgInteractionPerHour": inst.avgInteractionPerHour,
        "currentPowerLoadKw": inst.currentPowerLoadKw,
        "lastFirmwareVersion": inst.lastFirmwareVersion,
    }


def get_program(inst: Installation) -> Dict[str, Any]:
    """Get program expansion for an installation"""
    return {
        "upcomingSlots": PROGRAM_SCHEDULES.get(inst.id, [])
    }


def get_next_maintenance(inst: Installation) -> Dict[str, Any]:
    """Get next_maintenance expansion for an installation"""
    return {
        "predictedFailureInHours": inst.predictedFailureInHours,
        "recommendedAction": inst.recommendedAction,
        "modelVersion": inst.modelVersion,
    }


def build_installation_response(inst: Installation, expansions: set, enable_predictive: bool,
                                weak_network: bool = False) -> Dict[str, Any]:
    """Build response object for a single installation"""
    response = {
        "id": inst.id,
        "name": inst.name,
        "location": inst.location,
        "status": inst.status,
        "operationalState": inst.operationalState,
    }
    
    # Add degradationReason if operationalState is not NORMAL
    if inst.operationalState != "NORMAL":
        response["degradationReason"] = inst.degradationReason
    
    # Add expansions
    if "metrics" in expansions:
        response["metrics"] = get_metrics(inst)
    
    # Weak-network optimization: omit program if pageSize > 50
    if "program" in expansions and not weak_network:
        response["program"] = get_program(inst)
    
    if "next_maintenance" in expansions and enable_predictive:
        response["next_maintenance"] = get_next_maintenance(inst)
    
    return response


# ==================== Main Handler ====================

def handle_get_installations(request: Dict[str, Any]) -> Dict[str, Any]:
    """
    Enhanced GET /api/v1/installations handler
    
    Args:
        request: {
            "query": {...},
            "headers": {...},
            "flags": {...}
        }
    
    Returns:
        {
            "meta": {...},
            "data": [...],
            "warnings": [...]
        }
    """
    start_time = datetime.now()
    warnings = []
    
    try:
        # Extract request components
        query = request.get("query", {})
        headers = request.get("headers", {})
        flags = request.get("flags", {})
        
        # Extract pagination
        try:
            page = int(query.get("page", 1))
            page_size = int(query.get("pageSize", CONFIG["defaultPageSize"]))
        except (ValueError, TypeError):
            return {
                "error": "Invalid page or pageSize",
                "data": [],
                "meta": {"total": 0},
                "warnings": ["Invalid pagination parameters"],
            }
        
        # Validate pagination
        if page < 1:
            page = 1
            warnings.append("page < 1, reset to 1")
        if page_size < 1 or page_size > CONFIG["maxPageSize"]:
            page_size = min(max(1, page_size), CONFIG["maxPageSize"])
            warnings.append(f"pageSize adjusted to {page_size}")
        
        # Check weak-network condition
        weak_network = page_size > CONFIG["weakNetworkThreshold"]
        
        # Validate filters
        filters, filter_errors = validate_filters(query)
        warnings.extend(filter_errors)
        
        # Parse sort
        sort_str = query.get("sort", "")
        sort_fields, sort_errors = parse_sort_string(sort_str)
        warnings.extend(sort_errors)
        
        # Parse expand
        expand_str = query.get("expand", "")
        expansions, expand_errors = parse_expand_string(expand_str)
        warnings.extend(expand_errors)
        
        # Get feature flags
        enable_predictive = flags.get("enablePredictiveFields", CONFIG["enablePredictiveFields"])
        
        # Apply filters
        filtered_data = apply_filters(INSTALLATIONS_DATA, filters)
        
        # Apply sorting
        if sort_fields:
            try:
                filtered_data = apply_sorting(filtered_data, sort_fields)
            except Exception as e:
                warnings.append(f"Sort error: {str(e)}")
        
        # Calculate pagination
        total = len(filtered_data)
        total_pages = (total + page_size - 1) // page_size if page_size > 0 else 1
        
        if page > total_pages and total > 0:
            warnings.append(f"page {page} out of range (max {total_pages})")
            page = total_pages
        
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_data = filtered_data[start_idx:end_idx]
        
        # Build response data
        response_data = [
            build_installation_response(inst, expansions, enable_predictive, weak_network)
            for inst in paginated_data
        ]
        
        # Add weak-network flag if applicable
        if weak_network and "program" in expansions:
            warnings.append("pageSize > 50: program expansion omitted due to weak-network optimization")
        
        # Build response
        execution_ms = int((datetime.now() - start_time).total_seconds() * 1000)
        
        response = {
            "meta": {
                "page": page,
                "pageSize": page_size,
                "total": total,
                "totalPages": total_pages,
                "truncated": weak_network and "program" in expansions,
                "queryExecutionMs": execution_ms,
            },
            "data": response_data,
            "warnings": warnings if warnings else [],
        }
        
        return response
        
    except Exception as e:
        return {
            "error": f"Internal server error: {str(e)}",
            "data": [],
            "meta": {"total": 0},
            "warnings": [str(e)],
        }
