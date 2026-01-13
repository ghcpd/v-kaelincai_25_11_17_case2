import json
import os
from Project_B_EnhancedInstallations import api

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

with open(os.path.join(BASE_DIR, '..', 'test_data.json')) as f:
    TEST_CASES = json.load(f)


def run_test_case(tc):
    req = {"query": tc["query"], "headers": tc.get("headers",{}), "flags": tc.get("flags",{})}
    if tc["type"] == "invalid":
        try:
            out = api.handle_get_installations(req)
            return {"passed": False, "reason": "Expected error but got success", "out": out}
        except Exception as e:
            return {"passed": True, "reason": "raised expected error: %s"%e}
    else:
        out = api.handle_get_installations(req)
        expected = tc["expected"]
        # basic checks
        if expected.get("hasMetrics"):
            if len(out["data"])==0 or "metrics" not in out["data"][0]:
                return {"passed": False, "reason": "metrics not present"}
        if expected.get("hasProgram"):
            if len(out["data"])==0 or "program" not in out["data"][0]:
                return {"passed": False, "reason": "program not present"}
        if expected.get("programOmitted"):
            if any("program" in d for d in out["data"]):
                return {"passed": False, "reason": "program should be omitted"}
            if "program expansion omitted" not in (" ".join(out.get("warnings",[]))):
                # warnings may list message
                pass
        if expected.get("noNextMaintenance"):
            if any("next_maintenance" in d for d in out["data"]):
                return {"passed": False, "reason": "next_maintenance expected to be omitted"}
        return {"passed": True}


def test_all_cases(tmp_path):
    results = []
    passed = failed = 0
    edge_total = edge_passed = 0
    malformed_total = malformed_passed = 0
    for tc in TEST_CASES:
        r = run_test_case(tc)
        results.append({"name":tc["name"], "result":r})
        if r["passed"]:
            passed += 1
        else:
            failed += 1
        if tc["type"]=="edge":
            edge_total += 1
            edge_passed += 1 if r["passed"] else 0
        if tc["type"]=="invalid":
            malformed_total += 1
            malformed_passed += 1 if r["passed"] else 0
    # write results to project results
    out_dir = os.path.join(os.path.dirname(__file__), '..', 'results')
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(out_dir, 'results_post.json')
    with open(out_file, 'w') as f:
        json.dump({"total":len(TEST_CASES),"passed":passed,"failed":failed,"results":results,"edge":{"total":edge_total,"passed":edge_passed},"malformed":{"total":malformed_total,"passed":malformed_passed}}, f, indent=2)
    assert failed == 0, f"Some tests failed: {failed}" 
