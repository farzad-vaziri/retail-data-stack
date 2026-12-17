"""Run every MetricFlow query in config/metric_export.yml and write tidy tables to the DuckDB file
(and CSV files for Evidence) that the Evidence site reads, so every number on the site comes from the one metric definition.

Usage (from the repo root, after `dbt build` and `dbt parse` inside retail_dbt/):
    python scripts/export_metrics.py [--warehouse retail.duckdb] [--out evidence/sources/retail/retail_metrics.duckdb]
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import duckdb
import pandas as pd
import yaml


def run_mf(metrics: list[str], group_by: list[str], dbt_dir: Path, env: dict) -> pd.DataFrame:
    with tempfile.TemporaryDirectory() as tmp:
        csv = Path(tmp) / "out.csv"
        cmd = [sys.executable, "-m", "dbt_metricflow.cli.main", "query",
               "--metrics", ",".join(metrics), "--group-by", ",".join(group_by), "--csv", str(csv)]
        res = subprocess.run(cmd, cwd=dbt_dir, env=env, capture_output=True, text=True)
        if res.returncode != 0 or not csv.exists():
            raise RuntimeError(f"mf query failed for {metrics} by {group_by}:\n{res.stdout}\n{res.stderr}")
        return pd.read_csv(csv)


def tidy(df: pd.DataFrame, rename: dict, key_cols: list[str]) -> pd.DataFrame:
    df = df.rename(columns=rename)
    for c in df.columns:
        if c in ("month", "cohort_month"):
            df[c] = pd.to_datetime(df[c]).dt.date
        elif c == "year":
            df[c] = pd.to_datetime(df[c]).dt.year
    # drop the group with no value for the key (e.g. orders without a customer id)
    df = df.dropna(subset=key_cols)
    return df.reset_index(drop=True)


def write_evidence_source(db_path: Path, src_dir: Path) -> list[str]:
    """Write one CSV per table into the Evidence source folder (Evidence's `csv` source).
    Parquet and DuckDB files are not used here: Evidence bundles an older DuckDB than Python's and
    DuckDB's storage format is not portable across versions."""
    src_dir.mkdir(parents=True, exist_ok=True)
    for f in list(src_dir.glob("*.csv")) + list(src_dir.glob("*.sql")):
        f.unlink()
    import shutil
    shutil.rmtree(src_dir / "data", ignore_errors=True)
    con = duckdb.connect(str(db_path), read_only=True)
    names = [r[0] for r in con.execute("select table_name from information_schema.tables order by 1").fetchall()]
    for t in names:
        df = con.execute(f"select * from {t}").fetchdf()
        df.to_csv(src_dir / f"{t}.csv", index=False)
    con.close()
    return names


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--warehouse", type=Path, default=Path("retail.duckdb"))
    ap.add_argument("--out", type=Path, default=Path("evidence/sources/retail/retail_metrics.duckdb"))
    ap.add_argument("--config", type=Path, default=Path("config/metric_export.yml"))
    ap.add_argument("--dbt-dir", type=Path, default=Path("retail_dbt"))
    ap.add_argument("--as-of", default="2011-12-09")
    ap.add_argument("--from-db", action="store_true", help="only (re)write the CSV files from an existing --out database")
    a = ap.parse_args()
    if a.from_db:
        print("wrote", len(write_evidence_source(a.out, a.out.parent)), "tables")
        return
    cfg = yaml.safe_load(a.config.read_text())
    env = {**os.environ, "DBT_DUCKDB_PATH": str(a.warehouse.resolve()),
           "DBT_PROFILES_DIR": str(a.dbt_dir.resolve())}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    if a.out.exists():
        a.out.unlink()
    out = duckdb.connect(str(a.out))
    for e in cfg["exports"]:
        df = run_mf(e["metrics"], e["group_by"], a.dbt_dir, env)
        keys = [e["rename"].get(g, g) for g in e["group_by"]]
        df = tidy(df, e["rename"], keys)
        if "month" in df.columns:
            as_of = dt.date.fromisoformat(a.as_of)
            df["is_partial_month"] = df["month"].map(
                lambda m: (m.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1) > as_of
            )
        out.register("df_tmp", df)
        out.execute(f"create table {e['table']} as select * from df_tmp")
        out.unregister("df_tmp")
        print(f"{e['table']}: {len(df):,} rows")
    wh = duckdb.connect(str(a.warehouse), read_only=True)
    for t in cfg["warehouse_tables"]:
        df = wh.execute(t["sql"]).fetchdf()
        out.register("df_tmp", df)
        out.execute(f"create table {t['table']} as select * from df_tmp")
        out.unregister("df_tmp")
        print(f"{t['table']}: {len(df):,} rows")
    out.close()
    print("evidence source files:", len(write_evidence_source(a.out, a.out.parent)), "tables")


if __name__ == "__main__":
    main()
