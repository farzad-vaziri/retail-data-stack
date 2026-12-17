# Retail data stack

[![ci](https://github.com/farzad-vaziri/retail-data-stack/actions/workflows/ci.yml/badge.svg)](https://github.com/farzad-vaziri/retail-data-stack/actions/workflows/ci.yml)

A UK online retailer's sales, taken from raw files to tested models, one set of metric definitions and live dashboards: the full analytics stack, documented like a team project.

**Live site:** https://farzad-vaziri.github.io/retail-data-stack/ · **dbt docs and lineage:** https://farzad-vaziri.github.io/retail-data-stack/docs/

![Lineage](previews/retail-data-stack-card.jpg)

## What is real and what is simulated
- **Real:** sales lines from UCI *Online Retail II* (CC BY 4.0), Dec 2009 to Dec 2011.
- **Simulated (seed 42):** unit costs, shipments and daily stock, because the source has none. Every simulated figure is labelled on the site. See `DATACARD.md` and the site's "How the operations data was simulated" page.

## Stack
UCI files + simulation → **DuckDB** → **dbt** (staging → intermediate → marts, 72 data tests, contracts on all 8 marts) → **MetricFlow** (15 headline metrics defined once) → **Evidence** static site (5 dashboards, plus BI-tool choice, governance, simulation and method-log pages). No cloud account, key or paid service is needed.

## Run it locally
Needs Python 3.12+ and Node 20+.
```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
bash scripts/build_all.sh        # dbt build, MetricFlow check, pytest, metric export, dbt docs
cd evidence && npm install && npx evidence sources && npx evidence dev   # live preview
```
`npx evidence build` writes the static site to `evidence/build/`; `dbt docs serve --project-dir retail_dbt` serves the lineage graph.

## Refit from scratch
```bash
python scripts/get_data.py                 # download the UCI file, convert to data/uci_online_retail_ii.parquet
python scripts/simulate_operations.py      # regenerate data/sim/ (seed and parameters in config/simulation.yml)
bash scripts/build_all.sh
```
Parquet files are committed, so the first two steps are optional.

## How every site number is produced
`scripts/export_metrics.py` runs `mf query` for each metric and grain listed in `config/metric_export.yml` and writes CSVs into `evidence/sources/retail/`. The dashboards read only those, so a number on the site always traces to a metric definition in `retail_dbt/models/metrics/`. A test recomputes three metrics in plain SQL and compares.

## CI and deployment
`.github/workflows/ci.yml` runs on every push: `dbt build`, `mf validate-configs`, pytest, metric export, Evidence build, dbt docs, then deploys to GitHub Pages (main only).

## Moving to a cloud warehouse
Swap the dbt-duckdb adapter for dbt-bigquery or dbt-snowflake in `profiles.yml`, load the Parquet files as the two sources, and keep the models and metrics unchanged. One thing to check first: `int_returns_matched.sql` uses DuckDB's `ASOF JOIN`, which would need rewriting as a window join.

## Layout
`retail_dbt/` models, tests, metrics · `evidence/` site · `scripts/` pipeline · `config/` parameters · `data/` Parquet · `tests/` pytest · `SPEC.md` original brief · `DATACARD.md` data licences and limits.

## Credits
Sales data: Chen, D. *Online Retail II*, UCI Machine Learning Repository, CC BY 4.0. Portfolio demo; not a real company's analytics.
