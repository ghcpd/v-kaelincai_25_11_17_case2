import json
import sys
from pathlib import Path
from typing import Any, Dict

# Add project root to sys.path so imports work when executed directly
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from main import handle_get_installations

SHARED = Path(str(Path(__file__).resolve().parents[2]) + "/shared/test_data.json")
OUT_DIR = Path(__file__).resolve().parents[0].joinpath('../results')
LOG_DIR = Path(__file__).resolve().parents[0].joinpath('../logs')
OUT_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)


def run_tests():
    with open(SHARED, 'r', encoding='utf-8') as f:
        tests = json.load(f)

    results = []
    passed = 0
    failed = 0

    for t in tests:
        req = t['request']
        exp = t['expected'].get('pre', {})
        try:
            resp = handle_get_installations(req)
            # Basic assertions
            ok = True
            details = []
            data = resp.get('data', [])

            # check data_keys
            if 'data_keys' in exp:
                if len(data) == 0:
                    ok = ok and True
                else:
                    dk = set(data[0].keys())
                    missing = [k for k in exp['data_keys'] if k not in dk]
                    if missing:
                        ok = False
                        details.append(f"Missing keys: {missing}")

            # check expansion presence
            if 'expansion_present' in exp:
                exp_pres = exp['expansion_present']
                # expansions are fields other than baseline: operationalState, metrics, program, next_maintenance
                exp_fields = any(any(k in item for k in ['operationalState','metrics','program','next_maintenance']) for item in data)
                if exp_fields != exp_pres:
                    ok = False
                    details.append(f"expand presence expected {exp_pres} but got {exp_fields}")

            results.append({'id': t['id'], 'ok': ok, 'details': details})
            if ok:
                passed += 1
            else:
                failed += 1
        except Exception as e:
            results.append({'id': t['id'], 'ok': False, 'details': [str(e)]})
            failed += 1

    summary = {'total': len(tests), 'passed': passed, 'failed': failed}

    with open(OUT_DIR / 'results_pre.json', 'w', encoding='utf-8') as wf:
        json.dump({'summary': summary, 'results': results}, wf, indent=2)

    with open(LOG_DIR / 'log_pre.txt', 'w', encoding='utf-8') as lf:
        lf.write(f"Total: {len(tests)}, Passed: {passed}, Failed: {failed}\n")
        for r in results:
            lf.write(json.dumps(r) + '\n')

    if failed > 0:
        print("Some tests failed")
        sys.exit(1)


if __name__ == '__main__':
    run_tests()
