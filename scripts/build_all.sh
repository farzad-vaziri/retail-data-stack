#!/usr/bin/env bash
# Rebuild everything from the committed Parquet files: warehouse, tests, metrics, site data.
# Run from anywhere. Needs the Python packages in requirements.txt.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
export DBT_PROFILES_DIR="$ROOT/retail_dbt"
export DBT_DUCKDB_PATH="${DBT_DUCKDB_PATH:-$ROOT/retail.duckdb}"

echo "1/5 dbt build (models + tests + contracts)"
dbt build --project-dir retail_dbt

echo "2/5 MetricFlow config check"
dbt parse --project-dir retail_dbt >/dev/null
(cd retail_dbt && mf validate-configs)

echo "3/5 python tests"
python -m pytest -q

echo "4/5 export metrics to the site's data folder"
python scripts/export_metrics.py --warehouse "$DBT_DUCKDB_PATH"
python scripts/dbt_coverage.py --csv-dir evidence/sources/retail

echo "5/5 dbt docs (lineage graph)"
dbt docs generate --project-dir retail_dbt
echo "done. Site: cd evidence && npm install && npx evidence sources && npx evidence build"
