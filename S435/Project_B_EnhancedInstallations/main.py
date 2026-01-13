"""
Project B - Enhanced Installations API
Exposes handle_get_installations(request: dict) -> dict
Supports filters: featureTag, district, minHealthScore, hasLiveProgram
Expands: metrics, program, next_maintenance
Pagination & sorting: page, pageSize, sort (max 2 fields)
Weak-network optimization: if pageSize > 50, omit program and warn
Backward compatibility: no expand -> baseline + operationalState
"""
from typing import Dict, Any, List, Tuple
from datetime import datetime, timedelta
import time
from data import INSTALLATIONS

ALLOWED_EXPANDS = {"metrics", "program", "next_maintenance"}
ALLOWED_SORT_FIELDS = {"healthScore", "lastInteractionAt", "name", "id"}
MAX_SORT_FIELDS = 2


class BadRequest(Exception):
    pass


def parse_sort(sort_str: str) -> List[Tuple[str, str]]:
    """Parses sort string like 'healthScore:desc,lastInteractionAt:asc' 
    Returns list of (field, dir)
    """
    if not sort_str:
        return []
    parts = sort_str.split(',')
    if len(parts) > MAX_SORT_FIELDS:
        raise BadRequest(f"Too many sort fields: {len(parts)}. Maximum is {MAX_SORT_FIELDS}")
    result = []
    for p in parts:
        if ':' not in p:
            raise BadRequest(f"Bad sort format: {p}")
        fld, direction = p.split(':', 1)
        fld = fld.strip()
        direction = direction.strip().lower()
        if fld not in ALLOWED_SORT_FIELDS:
            raise BadRequest(f"Unsupported sort field: {fld}")
        if direction not in ('asc', 'desc'):
            raise BadRequest(f"Unsupported sort direction: {direction}")
        result.append((fld, direction))
    return result


def validate_expand(expand_str: str) -> List[str]:
    if not expand_str:
        return []
    toks = [t.strip() for t in expand_str.split(',') if t.strip()]
    for t in toks:
        if t not in ALLOWED_EXPANDS:
            raise BadRequest(f"Unknown expand token: {t}")
    return toks


def to_operational_state(health: int) -> Tuple[str, str]:
    """Compute operational state and optional degradationReason"""
    if health >= 90:
        return "NORMAL", ""
    if health >= 70:
        return "DEGRADED", ""
    if health >= 40:
        return "CRITICAL", "High error rate or failing sensors detected"
    return "OFFLINE", "Power loss or no telemetry"


def apply_filters(data: List[Dict[str, Any]], query: Dict[str, Any]) -> List[Dict[str, Any]]:
    res = list(data)
    ft = query.get('featureTag')
    if ft is not None:
        if not isinstance(ft, str):
            raise BadRequest('featureTag must be a string')
        res = [d for d in res if ft in d.get('feature_tags', [])]
    district = query.get('district')
    if district:
        res = [d for d in res if d.get('location', {}).get('district') == district]
    min_health = query.get('minHealthScore')
    if min_health is not None:
        try:
            mh = float(min_health)
        except:
            raise BadRequest('minHealthScore must be a number')
        if mh < 0:
            raise BadRequest('minHealthScore must be non-negative')
        res = [d for d in res if d.get('metrics', {}).get('healthScore', 0) >= mh]
    has_live_program = query.get('hasLiveProgram')
    if has_live_program is not None:
        # support bool or string 'true'/'false'
        if isinstance(has_live_program, str):
            hlp = has_live_program.lower() in ('1','true','yes')
        else:
            hlp = bool(has_live_program)
        two_hours = datetime.utcnow() + timedelta(hours=2)
        # For simplicity, compare string timestamps
        def has_now(d):
            for s in d.get('program', {}).get('upcomingSlots', []):
                try:
                    st = datetime.fromisoformat(s['start'].replace('Z', '+00:00'))
                except Exception:
                    continue
                if st <= two_hours:
                    return True
            return False
        if hlp:
            res = [d for d in res if has_now(d)]
        else:
            res = [d for d in res if not has_now(d)]
    return res


def apply_sort(data: List[Dict[str, Any]], sort_rules: List[Tuple[str, str]]) -> List[Dict[str, Any]]:
    if not sort_rules:
        return data
    # Build a key function
    def key_fn(d):
        vals = []
        for fld, direction in sort_rules:
            if fld == 'healthScore':
                vals.append(d.get('metrics', {}).get('healthScore', 0))
            else:
                vals.append(d.get(fld, None) or d.get('lastInteractionAt') if fld=='lastInteractionAt' else d.get(fld, None))
        return tuple(vals)
    reverse = sort_rules[0][1] == 'desc'
    # If multiple fields, apply stable sort from last to first
    out = list(data)
    for fld, direction in reversed(sort_rules):
        key = None
        if fld == 'healthScore':
            key = lambda x: x.get('metrics', {}).get('healthScore', 0)
        elif fld == 'lastInteractionAt':
            key = lambda x: x.get('lastInteractionAt')
        elif fld == 'name':
            key = lambda x: x.get('name')
        else:
            key = lambda x: x.get('id')
        out.sort(key=key, reverse=(direction == 'desc'))
    return out


def build_item(d: Dict[str, Any], expands: List[str], flags: Dict[str, Any]) -> Dict[str, Any]:
    item = {
        'id': d['id'],
        'name': d['name'],
        'location': d['location'],
        'status': d.get('status', 'ACTIVE'),
    }
    # operational state always present unless explicitly in baseline
    health = d.get('metrics', {}).get('healthScore', 0)
    state, reason = to_operational_state(health)
    item['operationalState'] = state
    if state == 'CRITICAL':
        item['degradationReason'] = reason or 'CRITICAL status detected'
    if 'metrics' in expands:
        item['metrics'] = d.get('metrics', {})
    if 'program' in expands:
        # Return only upcomingSlots within next 2 hours
        now = datetime.utcnow()
        two_hours = now + timedelta(hours=2)
        upcoming = []
        for s in d.get('program', {}).get('upcomingSlots', []):
            try:
                st = datetime.fromisoformat(s['start'].replace('Z', '+00:00'))
            except Exception:
                continue
            if st <= two_hours:
                upcoming.append(s)
        item['program'] = {'upcomingSlots': upcoming}
    if 'next_maintenance' in expands and flags.get('enablePredictiveFields', False):
        item['next_maintenance'] = d.get('predictive', None)
    return item


def handle_get_installations(request: Dict[str, Any]) -> Dict[str, Any]:
    query = request.get('query', {}) or {}
    flags = request.get('flags', {}) or {}

    start_time = time.time()
    # Parse expand and sort safely
    try:
        expand_list = validate_expand(query.get('expand', ''))
        sort_rules = parse_sort(query.get('sort', ''))
    except BadRequest as e:
        return {'meta': {}, 'data': [], 'warnings': [], 'error': {'message': str(e)}}

    # Apply filters
    try:
        filtered = apply_filters(INSTALLATIONS, query)
    except BadRequest as e:
        return {'meta': {}, 'data': [], 'warnings': [], 'error': {'message': str(e)}}

    # Apply sorting
    try:
        sorted_list = apply_sort(filtered, sort_rules)
    except BadRequest as e:
        return {'meta': {}, 'data': [], 'warnings': [], 'error': {'message': str(e)}}

    # Pagination
    page = int(query.get('page', 1) or 1)
    page_size = int(query.get('pageSize', 10) or 10)
    total = len(sorted_list)
    if page_size <= 0:
        page_size = 10
    total_pages = (total + page_size - 1) // page_size if page_size > 0 else 1
    if page < 1:
        page = 1
    if page > total_pages:
        # return empty page
        page = total_pages if total_pages > 0 else 1

    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    page_items = sorted_list[start_idx:end_idx]

    warnings = []
    truncated = False
    # Weak-network optimization
    if page_size > 50 and 'program' in expand_list:
        expand_list = [e for e in expand_list if e != 'program']
        warnings.append('program omitted due to pageSize>50')
        truncated = True

    # Build results
    out_items = [build_item(d, expand_list, flags) for d in page_items]

    exec_ms = int((time.time() - start_time) * 1000)
    return {
        'meta': {
            'page': page,
            'pageSize': page_size,
            'total': total,
            'totalPages': total_pages,
            'truncated': truncated,
            'queryExecutionMs': exec_ms,
        },
        'data': out_items,
        'warnings': warnings,
    }


if __name__ == '__main__':
    import json
    req = {'query': {'district': 'Riverside', 'featureTag': 'light', 'expand': 'metrics,program', 'page': 1, 'pageSize': 10, 'sort': 'healthScore:desc'}, 'flags': {'enablePredictiveFields': True}}
    print(json.dumps(handle_get_installations(req), indent=2))
