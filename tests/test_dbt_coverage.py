import dbt_coverage as tc


def test_compute_coverage_small_manifest():
    manifest = {
        "nodes": {
            "model.p.a": {"resource_type": "model", "name": "a", "fqn": ["p", "marts", "a"],
                          "columns": {"id": {}, "x": {}}, "description": "d", "contract": {"enforced": True}},
            "model.p.b": {"resource_type": "model", "name": "b", "fqn": ["p", "staging", "b"],
                          "columns": {"id": {}}, "description": "", "contract": {"enforced": False}},
            "test.p.t1": {"resource_type": "test", "attached_node": "model.p.a", "column_name": "id"},
            "test.p.t2": {"resource_type": "test", "attached_node": "model.p.a", "column_name": "id"},
            "test.p.singular": {"resource_type": "test", "depends_on": {"nodes": ["model.p.b"]}},
        }
    }
    cov = tc.compute_coverage(manifest)
    assert cov["models"] == 2
    assert cov["columns_documented"] == 3
    assert cov["columns_tested"] == 1
    assert cov["column_test_coverage_pct"] == 33.3
    assert cov["models_with_tests"] == 2
    assert cov["contracts_enforced"] == ["a"]
    assert cov["data_tests_total"] == 3
