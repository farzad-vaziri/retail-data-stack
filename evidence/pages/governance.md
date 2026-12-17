---
title: Governance
sidebar_position: 8
---

<PageHeader kicker="Who sees what, what is protected, how quality is checked" tags={['real']} />

```sql cov
select * from retail.ref_test_coverage_summary
```

```sql cov_models
select layer as "Layer", model as "Model", columns_documented as "Columns", columns_tested as "Columns tested", tests as "Tests", contract_enforced as "Contract enforced"
from retail.ref_test_coverage
order by case layer when 'staging' then 1 when 'intermediate' then 2 when 'marts' then 3 else 4 end, model
```

## Quality at a glance

<Grid cols=4>
  <BigValue data={cov} value=models fmt=num0 title="Models" />
  <BigValue data={cov} value=data_tests_total fmt=num0 title="Data tests on models" />
  <BigValue data={cov} value=column_test_coverage_pct fmt='0.0"%"' title="Columns with a test" />
  <BigValue data={cov} value=contracts_enforced fmt=num0 title="Models with enforced contracts" />
</Grid>

Coverage is the share of documented columns that have at least one test, counted from the dbt manifest by `scripts/dbt_coverage.py`. It is deliberately honest: keys, relationships and accepted values are tested everywhere they matter, and most free-text or measure columns are not.

<DataTable data={cov_models} rows=30 rowShading=true />

## Roles (illustrative)

This is a public demo with no login, so roles are a design, not an enforced setup.

| Role | Sees | Cannot see |
|---|---|---|
| Analytics engineer | All layers, source files, simulation parameters | n/a |
| Analyst | Marts, metrics, dashboards | Raw source files |
| Business viewer | Published dashboards (aggregates) | Customer-level rows, raw tables |
| Finance reviewer | Dashboards plus margin definitions | Edit access to metric definitions |

## PII policy

- The source has **no names, emails or addresses**, only a numeric customer ID.
- Staging keeps only the columns needed (no free-text fields about people).
- **Customer-level rows are never published**: the site shows aggregates only, and small groups are left out (for example, countries under 15 customers in lifetime value).
- A secrets and PII scan runs before every push.

## Naming conventions

`stg_` staging, `int_` intermediate, `fct_` facts, `dim_` dimensions, `agg_` descriptive aggregates, `m_` / `ref_` tables exported to this site. Money columns end in `_gbp`, timestamps in `_ts`, dates in `_date`.

## Data contracts and freshness

- All eight mart models (`dim_date`, `dim_products`, `dim_customers`, `fct_orders`, `fct_order_items`, `fct_returns`, `fct_shipments`, `fct_inventory_daily`) have **enforced contracts**: column names and types are checked at build time, so a silent change fails the build.
- **Freshness policy:** the sales data is a historical archive ending 9 Dec 2011, so freshness is evaluated against that fixed "as of" date, not today. Thresholds are deliberately generous so the check documents the policy without failing on archive data.
- Every metric has a name, a label, a description and one definition in the MetricFlow YAML; the site reads only from those.

<PageFooter />
