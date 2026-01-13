import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from main import handle_get_installations


def test_baseline_basic_fields():
    req = {'query': {'page': 1, 'pageSize': 5}}
    resp = handle_get_installations(req)
    assert 'data' in resp
    assert isinstance(resp['data'], list)
    if len(resp['data']) > 0:
        assert set(['id', 'name', 'location', 'status']).issubset(set(resp['data'][0].keys()))


def test_baseline_ignore_expand():
    req = {'query': {'expand': 'metrics,program', 'page':1, 'pageSize':5}}
    resp = handle_get_installations(req)
    if len(resp['data']) > 0:
        # baseline must not provide metrics or program
        assert 'metrics' not in resp['data'][0]
        assert 'program' not in resp['data'][0]
