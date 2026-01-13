import json
import sys
from pathlib import Path
from typing import Any, Dict

# Add project root to sys.path so imports work
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from main import handle_get_installations

SHARED = Path(str(Path(__file__).resolve().parents[2]) + "/shared/test_data.json")
OUT_DIR = Path(__file__).resolve().parents[0].joinpath('../results')
LOG_DIR = Path(__file__).resolve().parents[0].joinpath('../logs')
OUT_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)


def check_post(resp, expected):
    data = resp.get('data', [])
    ok = True
    details = []
    if 'expansion_present' in expected:
        exp_pres = expected['expansion_present']
        exp_fields = any(any(k in item for k in ['operationalState','metrics','program','next_maintenance']) for item in data)
        if exp_fields != exp_pres:
            ok = False
            details.append(f"expand presence expected {exp_pres} got {exp_fields}")
    if 'program_present' in expected:
        pp = expected['program_present']
        pr = any('program' in item and item['program'].get('upcomingSlots') for item in data)
        if pr != pp:
            ok = False
            details.append(f"program presence expected {pp} got {pr}")
    if 'next_maintenance_present' in expected:
        nmp = expected['next_maintenance_present']
        nm = any('next_maintenance' in item for item in data)
        if nm != nmp:
            ok = False
            details.append(f"next_maintenance expected {nmp} got {nm}")
    if 'warnings_contains' in expected:
        wc = expected['warnings_contains']
        wfound = any(wc in w for w in resp.get('warnings', []))
        if not wfound:
            ok = False
            details.append(f"Expected warning '{wc}' not found in {resp.get('warnings',[])}")
    if 'sort_is_applied' in expected and expected['sort_is_applied']:
        # verify descending healthScore for first two items if metrics present
        if len(data) >= 2 and 'metrics' in data[0] and 'metrics' in data[1]:
            if data[0]['metrics']['healthScore'] < data[1]['metrics']['healthScore']:
                # Not sorted properly
                ok = False
                details.append('Sort order expected descending healthScore')
    return ok, details


def run_tests():
    with open(SHARED, 'r', encoding='utf-8') as f:
        tests = json.load(f)

    results = []
    passed = 0
    failed = 0

    for t in tests:
        req = t['request']
        exp = t['expected'].get('post', {})
        try:
            resp = handle_get_installations(req)
            if 'error' in resp:
                ok = not exp.get('error', False)  # if error exists but expected no error, fail
                details = [resp['error']['message']]
            else:
                ok, details = check_post(resp, exp)
            results.append({'id': t['id'], 'ok': ok, 'details': details})
            if ok:
                passed += 1
            else:
                failed += 1
        except Exception as e:
            results.append({'id': t['id'], 'ok': False, 'details': [str(e)]})
            failed += 1

    summary = {'total': len(tests), 'passed': passed, 'failed': failed}

    with open(OUT_DIR / 'results_post.json', 'w', encoding='utf-8') as wf:
        json.dump({'summary': summary, 'results': results}, wf, indent=2)

    with open(LOG_DIR / 'log_post.txt', 'w', encoding='utf-8') as lf:
        lf.write(f"Total: {len(tests)}, Passed: {passed}, Failed: {failed}\n")
        for r in results:
            lf.write(json.dumps(r) + '\n')

    if failed > 0:
        print("Some tests failed")
        sys.exit(1)


if __name__ == '__main__':
    run_tests()
