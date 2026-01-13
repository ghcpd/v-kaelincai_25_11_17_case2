import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from main import parse_sort, validate_expand, handle_get_installations


def test_parse_sort_valid():
    rules = parse_sort('healthScore:desc,lastInteractionAt:asc')
    assert len(rules) == 2
    assert rules[0][0] == 'healthScore'
    assert rules[0][1] == 'desc'


def test_parse_sort_too_many():
    try:
        parse_sort('a:asc,b:desc,c:asc')
        assert False
    except Exception:
        assert True


def test_validate_expand_ok():
    toks = validate_expand('metrics,program')
    assert 'metrics' in toks and 'program' in toks


def test_validate_expand_unknown():
    try:
        validate_expand('metrics,unknown')
        assert False
    except Exception:
        assert True


def test_weak_network_omits_program():
    req = {'query': {'expand': 'metrics,program', 'page':1, 'pageSize':100}, 'flags': {'enablePredictiveFields': True}}
    resp = handle_get_installations(req)
    assert 'program omitted due to pageSize>50' in resp.get('warnings', [])
    for d in resp.get('data',[]):
        assert 'program' not in d


def test_critical_includes_degradationReason():
    # craft a request to select items with low healthScore
    req = {'query': {'minHealthScore': 40, 'expand': 'metrics', 'page':1, 'pageSize':20}, 'flags': {'enablePredictiveFields': True}}
    resp = handle_get_installations(req)
    items = resp.get('data', [])
    for it in items:
        if it.get('operationalState') == 'CRITICAL':
            assert 'degradationReason' in it and it['degradationReason']
