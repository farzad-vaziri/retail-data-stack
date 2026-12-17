---
title: Method log
sidebar_position: 10
---

<PageHeader kicker="Decisions, cleaning rules and what changed" tags={['real']} />

## Cleaning rules (applied in dbt staging)

```sql rules
select outcome as "Outcome", lines as "Lines", pct_of_raw_lines as "% of raw lines" from retail.ref_cleaning_log order by lines desc
```

<DataTable data={rules} rows=10>
  <Column id="Outcome" />
  <Column id="Lines" fmt=num0 />
  <Column id="% of raw lines" fmt='0.00"%"' />
</DataTable>

1. **Duplicate lines:** exact repeats (same invoice, product, quantity, time, price, customer, country) are dropped. The two Excel sheets overlap in December 2010, which creates duplicates.
2. **Non-product codes:** postage, manual entries, bank charges, samples, vouchers, adjustments, test and web-shop codes are dropped; a product code is five digits plus optional letters.
3. **Non-positive prices** are dropped.
4. **Cancellations** (invoice number starting with C) are kept as real returns. Lines whose sign disagrees with the invoice type are dropped.
5. **No customer ID** (about a fifth of lines): kept for revenue, left out of customer metrics.

## Decisions

- **Open-source Evidence, not Evidence Studio.** Evidence's newest template is a hosted product with a login. This site uses the open-source packages (v40), which build a static site.
- **No cloud warehouse.** DuckDB only, so anyone can rebuild everything locally with no account or key. Moving to BigQuery or Snowflake is described in the README, not built.
- **MetricFlow locally.** The 15 headline metrics (and supporting ones) are defined once in YAML; a script queries each and writes the tables this site reads.
- **Simulation for the missing operations data,** labelled everywhere. See the simulation page.
- **Cost never above 95% of price per line.** The real file has bulk lines sold far below normal price; a first version produced impossible margins below minus 100%, which the margin test caught.

## Traps met

- **Stock codes differ only in case** (for example 85123A and 85123a). A uniqueness test caught it; codes are upper-cased everywhere.
- **One order of 80,995 units was cancelled in full the same day** (invoice 581483, 9 Dec 2011). It distorts December 2011 and the Cards and stationery return rate. It is left in and flagged.
- **First-seen customers:** the data starts in Dec 2009, so "new customer" means first seen in the data.
- **Partial month:** December 2011 stops on the 9th and is left out of trends.

## Changelog

| Date | Change |
|---|---|
| 17 Dec 2026 | First version: dbt project, 15 metrics, five dashboards, governance and BI-choice pages. |

<PageFooter />
