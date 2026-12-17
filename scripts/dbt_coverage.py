"""Test coverage of the dbt project, from target/manifest.json.

coverage = share of columns with at least one data test (generic tests attach to a column;
singular tests attach to the models they reference and are counted per model).
Usage: python scripts/dbt_coverage.py [--manifest retail_dbt/target/manifest.json] [--out docs_data/test_coverage.json]
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path


def compute_coverage(manifest: dict) -> dict:
    nodes = manifest["nodes"]
    models = {k: v for k, v in nodes.items() if v["resource_type"] == "model"}
    col_tests: dict[str, set[str]] = defaultdict(set)
    model_tests: dict[str, int] = defaultdict(int)
    for n in nodes.values():
        if n["resource_type"] != "test":
            continue
        attached = n.get("attached_node")
        if attached and n.get("column_name"):
            col_tests[attached].add(n["column_name"])
            model_tests[attached] += 1
        elif attached:
            model_tests[attached] += 1
        else:  # singular test: credit every model it depends on
            for dep in n.get("depends_on", {}).get("nodes", []):
                if dep in models:
                    model_tests[dep] += 1
    rows = []
    for k, m in sorted(models.items(), key=lambda kv: kv[1]["name"]):
        cols = list(m.get("columns", {}))
        tested = sorted(col_tests.get(k, set()) & set(cols))
        rows.append(
            {
                "model": m["name"],
                "layer": m["fqn"][1] if len(m["fqn"]) > 2 else "other",
                "columns_documented": len(cols),
                "columns_tested": len(tested),
                "tests": model_tests.get(k, 0),
                "contract_enforced": bool(m.get("contract", {}).get("enforced")),
                "has_description": bool(m.get("description")),
            }
        )
    total_cols = sum(r["columns_documented"] for r in rows)
    tested_cols = sum(r["columns_tested"] for r in rows)
    return {
        "models": len(rows),
        "models_with_tests": sum(1 for r in rows if r["tests"] > 0),
        "models_with_tests_pct": round(100 * sum(1 for r in rows if r["tests"] > 0) / max(len(rows), 1), 1),
        "models_described_pct": round(100 * sum(1 for r in rows if r["has_description"]) / max(len(rows), 1), 1),
        "columns_documented": total_cols,
        "columns_tested": tested_cols,
        "column_test_coverage_pct": round(100 * tested_cols / max(total_cols, 1), 1),
        "data_tests_total": sum(r["tests"] for r in rows),
        "contracts_enforced": [r["model"] for r in rows if r["contract_enforced"]],
        "by_model": rows,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", type=Path, default=Path("retail_dbt/target/manifest.json"))
    ap.add_argument("--out", type=Path, default=Path("docs_data/test_coverage.json"))
    ap.add_argument("--csv-dir", type=Path, default=None, help="also write ref_test_coverage.csv / ref_test_coverage_summary.csv here (Evidence source folder)")
    a = ap.parse_args()
    cov = compute_coverage(json.loads(a.manifest.read_text()))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(cov, indent=2))
    if a.csv_dir:
        import csv

        a.csv_dir.mkdir(parents=True, exist_ok=True)
        with open(a.csv_dir / "ref_test_coverage.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(cov["by_model"][0]))
            w.writeheader()
            w.writerows(cov["by_model"])
        summ = {k: v for k, v in cov.items() if k not in ("by_model", "contracts_enforced")}
        summ["contracts_enforced"] = len(cov["contracts_enforced"])
        with open(a.csv_dir / "ref_test_coverage_summary.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(summ))
            w.writeheader()
            w.writerow(summ)
    print(f"{cov['models']} models, {cov['data_tests_total']} tests, column coverage {cov['column_test_coverage_pct']}%")


if __name__ == "__main__":
    main()
