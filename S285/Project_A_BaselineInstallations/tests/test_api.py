from Project_A_BaselineInstallations import api


def test_baseline_returns_basic_fields(tmp_path):
    req = {"query": {}, "headers": {}, "flags": {}}
    resp = api.handle_get_installations(req)
    assert "data" in resp
    assert all(set(item.keys()) == {"id","name","location","status"} for item in resp["data"]) 
    assert resp["meta"]["total"] == len(resp["data"]) 
    import os
    os.makedirs(os.path.join(os.path.dirname(__file__), '..', 'results'), exist_ok=True)
    out_file = os.path.join(os.path.dirname(__file__), '..', 'results', 'results_pre.json')
    with open(out_file, 'w') as f:
        import json
        json.dump({"total":len(resp["data"]), "items": resp["data"]}, f, indent=2)
