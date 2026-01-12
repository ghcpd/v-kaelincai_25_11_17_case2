"""
Project A: Test suite for baseline API
Tests basic functionality: returning id, name, location, status
"""

import json
import sys
import time
from pathlib import Path
from api_handler import handle_get_installations


def load_test_cases():
    """Load test cases from shared test_data.json"""
    test_data_path = Path(__file__).parent.parent / "test_data.json"
    if not test_data_path.exists():
        return []
    
    with open(test_data_path, 'r') as f:
        data = json.load(f)
    
    # Filter for test cases applicable to Project A
    return [tc for tc in data.get("test_cases", []) 
            if tc.get("applies_to_baseline", True)]


def validate_response_structure(response, test_case):
    """Validate basic response structure for baseline API"""
    errors = []
    
    if "meta" not in response:
        errors.append("Missing 'meta' in response")
    if "data" not in response:
        errors.append("Missing 'data' in response")
    
    # Check each installation has basic fields
    for inst in response.get("data", []):
        required_fields = ["id", "name", "location", "status"]
        for field in required_fields:
            if field not in inst:
                errors.append(f"Installation {inst.get('id')} missing field '{field}'")
        
        # Location should have lat, lng, district
        if "location" in inst:
            loc = inst["location"]
            for loc_field in ["lat", "lng", "district"]:
                if loc_field not in loc:
                    errors.append(f"Location missing '{loc_field}'")
    
    # Should NOT have expansions in baseline
    for inst in response.get("data", []):
        if "metrics" in inst:
            errors.append(f"Installation {inst.get('id')} has 'metrics' (should not exist in baseline)")
        if "program" in inst:
            errors.append(f"Installation {inst.get('id')} has 'program' (should not exist in baseline)")
        if "next_maintenance" in inst:
            errors.append(f"Installation {inst.get('id')} has 'next_maintenance' (should not exist in baseline)")
    
    return errors


def run_tests():
    """Run all test cases"""
    test_cases = load_test_cases()
    
    results = {
        "project": "Project A - Baseline",
        "timestamp": time.time(),
        "total_tests": len(test_cases),
        "passed": 0,
        "failed": 0,
        "edge_case_tests": 0,
        "edge_case_passed": 0,
        "malformed_input_tests": 0,
        "malformed_input_passed": 0,
        "test_results": [],
    }
    
    logs = []
    
    for idx, test_case in enumerate(test_cases, 1):
        test_name = test_case.get("name", f"Test {idx}")
        case_type = test_case.get("case_type", "normal")
        
        logs.append(f"\n{'='*60}")
        logs.append(f"Test {idx}: {test_name}")
        logs.append(f"Type: {case_type}")
        logs.append(f"{'='*60}")
        
        try:
            # Build request from test case
            request = {
                "query": test_case.get("request", {}).get("query", {}),
                "headers": test_case.get("request", {}).get("headers", {}),
                "flags": test_case.get("request", {}).get("flags", {}),
            }
            
            logs.append(f"Request: {json.dumps(request, indent=2)}")
            
            # Execute handler
            response = handle_get_installations(request)
            
            logs.append(f"Response: {json.dumps(response, indent=2)[:500]}...")
            
            # Validate response
            errors = validate_response_structure(response, test_case)
            
            # Check expected data count
            expected_count = test_case.get("expected_data_count")
            if expected_count is not None:
                actual_count = len(response.get("data", []))
                if actual_count < expected_count:  # Baseline returns all, so we check >= expected
                    errors.append(f"Expected >= {expected_count} items, got {actual_count}")
            
            # Track result
            test_passed = len(errors) == 0
            
            if test_passed:
                results["passed"] += 1
                logs.append("[PASS]")
            else:
                results["failed"] += 1
                logs.append(f"[FAIL]: {'; '.join(errors[:3])}")
            
            # Track edge/malformed metrics
            if case_type == "edge":
                results["edge_case_tests"] += 1
                if test_passed:
                    results["edge_case_passed"] += 1
            elif case_type == "malformed":
                results["malformed_input_tests"] += 1
                if test_passed:
                    results["malformed_input_passed"] += 1
            
            results["test_results"].append({
                "name": test_name,
                "type": case_type,
                "passed": test_passed,
                "errors": errors,
            })
            
        except Exception as e:
            logs.append(f"[EXCEPTION]: {str(e)}")
            results["failed"] += 1
            results["test_results"].append({
                "name": test_name,
                "type": case_type,
                "passed": False,
                "errors": [str(e)],
            })
    
    # Calculate statistics
    results["edge_case_pass_rate"] = (
        results["edge_case_passed"] / results["edge_case_tests"] 
        if results["edge_case_tests"] > 0 else 0
    )
    results["malformed_input_pass_rate"] = (
        results["malformed_input_passed"] / results["malformed_input_tests"]
        if results["malformed_input_tests"] > 0 else 0
    )
    results["overall_pass_rate"] = (
        results["passed"] / results["total_tests"]
        if results["total_tests"] > 0 else 0
    )
    
    # Print summary
    logs.append(f"\n{'='*60}")
    logs.append("TEST SUMMARY")
    logs.append(f"{'='*60}")
    logs.append(f"Total Tests: {results['total_tests']}")
    logs.append(f"Passed: {results['passed']}")
    logs.append(f"Failed: {results['failed']}")
    logs.append(f"Overall Pass Rate: {results['overall_pass_rate']*100:.1f}%")
    logs.append(f"Edge Case Pass Rate: {results['edge_case_pass_rate']*100:.1f}%")
    logs.append(f"Malformed Input Pass Rate: {results['malformed_input_pass_rate']*100:.1f}%")
    
    return results, logs


if __name__ == "__main__":
    results, logs = run_tests()
    
    # Save results
    Path("results").mkdir(exist_ok=True)
    Path("logs").mkdir(exist_ok=True)
    
    with open("results/results_pre.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    
    with open("logs/log_pre.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(logs))
    
    # Print summary (convert special characters)
    summary_logs = "\n".join(logs[-20:]).replace("✓", "[PASS]").replace("✗", "[FAIL]")
    print(summary_logs)
    
    # Exit with appropriate code
    sys.exit(0 if results["failed"] == 0 else 1)
