# retail-data-stack – Build brief

Written by the ideas chat, 17 Dec 2026 (revised 10:15: no Google/BigQuery; real UCI sales plus a simulated operations layer). Follow the project instructions' build command. This file is your spec.

**This chat will be deleted once the project is live.** Everything anyone needs later must end up in the repo or in `handover/retail-data-stack-live.md`, never only in conversation.

## 0. First message (do this before anything else)
Your first reply to Farzad must say plainly what you need or that you need nothing. **Expected: nothing needed** (UCI data is a free download with no login; everything runs on DuckDB). Say "Nothing needed, starting now" and start. Only if Docker isn't available for the optional Lightdash screenshots, say so and skip that step.

## 1. Purpose
- **Story:** a UK online retailer's real sales, taken from raw files to a tested warehouse, one set of metric definitions and published dashboards — built and documented the way a real analytics team would.
- **Audience:** recruiters and interviewers for data analyst, analytics engineer, BI and data scientist roles. Skills: SQL, dbt (staging → intermediate → marts), data tests and model contracts, a metrics (semantic) layer, CI, documentation and lineage, BI dashboards, governance, and honest synthetic-data design.
- **Not covered here:** delivery-time prediction (`delivery-promise-tracker`, Olist data, its own small dbt project); pricing (`price-promotion-lab`). Live apps basket-cross-sell, customer-value-cohorts and inventory-policy-simulator showed these ideas as one-off Streamlit apps; this project rebuilds the ideas (baskets, cohorts and retention, ABC-XYZ stock health) properly on a stack. Don't copy code from those repos.
- **Approved exceptions (Farzad, 17 Dec 2026):** **not a Streamlit app** — an Evidence.dev static BI site plus a dbt docs site, both on GitHub Pages. **Public repo** (code is the evidence), after a secrets check before every push. **No Google account, no BigQuery, no cloud warehouse.**
- **Visual standard:** polished, consistent, like a company's internal BI portal; not a default template.

## 2. Data
- **Real sales — UCI "Online Retail II"** (https://archive.ics.uci.edu/dataset/502/online+retail+ii; **CC BY 4.0**; a UK online gift retailer, 1 Dec 2009 – 9 Dec 2011, ~1.07 million invoice lines, two Excel sheets). Fields: Invoice (prefix "C" = cancellation/return), StockCode, Description, Quantity, InvoiceDate, Price (GBP), Customer ID, Country. Download once with `scripts/get_data.py` (no login), convert to Parquet, and commit the Parquet (well under the size budget; CC BY 4.0 allows redistribution with attribution).
  - Cleaning rules (in staging, each one tested and documented): drop non-product stock codes (postage, manual, bank charges, samples — list them), zero/negative prices, test lines; keep cancellations as **real returns**; lines without Customer ID count for revenue but not customer metrics (state the share).
  - Customer ID is a number, not personal data; there are no names or addresses. Never publish customer-level rows on the site; only aggregates.
- **Simulated operations layer (seed 42, labelled "simulated" on every page and in table descriptions):** `scripts/simulate_operations.py` generates, from the real order lines:
  - **unit cost** per product (cost ratio drawn per product category/price band, documented; needed for margin);
  - **shipments:** two fictional distribution centres (UK and EU), dispatch and delivery timestamps by destination country with realistic distributions, late-dispatch spikes in the Nov–Dec peaks;
  - **inventory:** daily stock on hand per product from a simple (s, S) replenishment policy driven by real demand, so stock-outs and stock cover are meaningful.
  - The simulation is itself a dbt **source** with its own tests and a "how this was simulated" doc page. Keep its parameters in one YAML file.
- **Warehouse:** **DuckDB only** (`dbt-duckdb`). The README has a short "moving to a cloud warehouse" section (what would change for BigQuery/Snowflake), not a working target.

## 3. Build (dbt-core project `retail_dbt/`)
1. **Sources** (`uci_retail`, `sim_ops`) with descriptions; source freshness configured against a fixed "as of" date (document that the data is historical).
2. **Staging** `stg_*`: rename, cast, deduplicate, apply cleaning rules.
3. **Intermediate** `int_*`: order lines with simulated cost and margin; customer first order; returns matched to original invoices where possible; shipment legs.
4. **Marts:** `fct_orders`, `fct_order_items`, `fct_returns`, `fct_shipments`, `fct_inventory_daily`, `dim_customers`, `dim_products` (with a simple keyword-based category, documented), `dim_date`.
5. **Tests:** unique and not_null on keys; relationships; accepted_values; source freshness; custom tests: delivered ≥ dispatched ≥ ordered; margin between −100% and +100%; no negative stock; order total = sum of lines; returns never exceed the original quantity where matched. **Model contracts enforced** on all marts. Test coverage % from a small script.
6. **Metrics layer (MetricFlow YAML, dbt-core):** semantic models on the marts and these 15 metrics: revenue, gross margin % (simulated cost), average order value, orders, customers, repeat-purchase rate, 90-day retention, return rate (real), stock cover in days (simulated), stock-out rate (simulated), on-time dispatch rate (simulated; SLA stated, e.g. within 2 days), dispatch-to-delivery days (simulated), simple customer lifetime value, new vs returning revenue, units per order. Validate with `mf validate-configs`; show sample `mf query` output in the docs. Note honestly that dbt's hosted Semantic Layer API is a paid dbt Cloud feature; this uses MetricFlow locally with dbt-core.
7. **Metrics to the BI site:** a script runs `mf query` per metric × the grains/dimensions the dashboards need and writes tidy tables to the DuckDB file Evidence reads, so **every number on the site comes from the one metric definition**. A test recomputes 3 metrics directly in SQL and checks they match.
8. **BI site (Evidence.dev, static, GitHub Pages):** five dashboards — Executive overview (KPI tiles with period-on-period change, revenue and margin trend, new vs returning); Product and category (revenue/margin by category, Pareto, return rate, top product pairs bought together); Customer cohorts and retention (monthly cohort heatmap, 90-day retention, repeat-purchase curve, CLV by first-purchase country); Inventory health (ABC-XYZ grid, stock cover distribution, stock-out rate — simulated); Fulfilment (on-time dispatch trend, delivery days by country, map of destination countries — simulated). Every page shows source, licence, date range, which figures are real vs simulated, and "what this can and cannot tell you".
9. **Lightdash (optional, screenshots only):** run open-source Lightdash locally in Docker against the DuckDB project to show it reads dbt and MetricFlow; 3 clean screenshots in the docs. Not hosted (Lightdash Cloud is paid). Skip if Docker isn't available.
10. **CI (GitHub Actions):** on every push, `dbt build` (models + tests), `mf validate-configs`, pytest, then build the Evidence site and dbt docs and deploy both to GitHub Pages. Status badge in the README.
11. **Docs:** `dbt docs generate` published at `/docs/` (lineage graph public). Written pages in the site:
    - **"BI tool choice"**: Power BI vs Looker vs Metabase vs Lightdash vs Sigma on semantic layer, governance and row-level access, cost, self-serve, version control; when to switch and how to migrate. Check current vendor pricing/features at build time and date the table.
    - **"Governance"**: illustrative roles and who sees what, PII policy (none held; customer-level rows never published), naming conventions, test coverage %, contracts list, freshness policy.
    - **"How the operations data was simulated"**: assumptions, parameters, and what it can't tell you.
- **Unit tests** (pytest): data download/convert, simulation (seeded reproducibility, no negative stock, timestamps ordered), metric export, coverage script.

## 4. Site layout
- Home: one-paragraph story, a stack diagram (UCI files + simulation → DuckDB → dbt layers → MetricFlow → Evidence), links to the five dashboards, dbt docs, the three written pages, the GitHub repo and the CI badge.
- "Method log" page: decisions, cleaning rules, simulation design, dated changelog.
- Footer on every page: "Sales: UCI Online Retail II (CC BY 4.0), Dec 2009 – Dec 2011. Costs, shipments and stock: simulated (seed 42). Portfolio demo."

## 5. Look and feel
- One Evidence theme with fixed category colours across all dashboards; a consistent visual marker (badge or hatch) on simulated figures; generous spacing; readable in light and dark; works at phone width.

## 6. Performance
- CI build under ~10 minutes; repo under ~50 MB; static pages load fast.

## 7. Checks before stopping
- `dbt build` passes from a clean clone; `mf validate-configs` passes; metric cross-check passes; pytest passes; CI green.
- Every dashboard checked on desktop and phone width; every simulated figure marked; no customer-level rows published; no secrets in the repo.

## 8. Files
- `retail_dbt/`, `evidence/`, `scripts/` (get data, simulate, metric export, coverage), `data/` (Parquet), `tests/`, `.github/workflows/`, `requirements.txt` (pinned, Python 3.12+), `README.md`, `SPEC.md`, `DATACARD.md`, `.gitignore`.
- README: live site URL, what it is, stack diagram, data source and licence, real vs simulated parts, how to rebuild from scratch, how CI works. Assume no other context.
- **Preview images (also used on Farzad's CV; clean, self-contained, ~1000–1400 px wide):** `previews/retail-data-stack-card.jpg` = the lineage graph cropped so every node is readable and nothing is cut off; `previews/retail-data-stack-fig.jpg` = the executive KPI dashboard with title, axis labels and legend inside. Plus `preview.png` and `screenshots/`. All committed.

## 9. Launch details (used only after Farzad says go)
- Repo: `farzad-vaziri/retail-data-stack` (**public**, approved 17 Dec), branch `main`. Secrets scan before the first push.
- Site: GitHub Pages (`https://farzad-vaziri.github.io/retail-data-stack/`), dbt docs at `/docs/`. No Streamlit app.
- Suggested card text (put it in the live note): "A UK online retailer's sales taken from raw files to tested models, one set of metric definitions and live dashboards — the full analytics stack, documented like a team project. Explore the dashboards, the lineage graph and every test."
- Placement for the strategy chat and Farzad (proposed new collection "Data engineering and BI").

## Choices made by the ideas chat (defaults, approved by Farzad 17 Dec)
- No Google sign-in: UCI Online Retail II (real sales and returns) plus a seeded, labelled simulated operations layer (cost, shipments, stock).
- DuckDB only; cloud warehouses described, not built.
- Evidence.dev + dbt docs on GitHub Pages; Lightdash optional, screenshots only.
- Public repo. Independent of delivery-promise-tracker.
