---
title: Retail data stack
---

<PageHeader kicker="A UK online retailer's sales, taken from raw files to tested models, one set of metric definitions and live dashboards" tags={['real','sim']} />

This is a worked analytics stack, documented the way a team would. Real sales from a UK online gift retailer (UCI Online Retail II, about 1.07 million invoice lines, Dec 2009 – Dec 2011) go through a tested **dbt** warehouse on **DuckDB**, a **MetricFlow** layer where every metric is defined once, and the dashboards here. Costs, shipments and stock do not exist in the source, so they are **simulated and labelled**.

<div class="flow">
  <div class="node"><b>Sources</b><span>UCI sales (real)<br/>Simulation (labelled)</span></div>
  <div class="arrow">→</div>
  <div class="node"><b>DuckDB</b><span>one local warehouse</span></div>
  <div class="arrow">→</div>
  <div class="node"><b>dbt</b><span>staging → intermediate → marts<br/>tests and contracts</span></div>
  <div class="arrow">→</div>
  <div class="node"><b>MetricFlow</b><span>15 metrics,<br/>defined once</span></div>
  <div class="arrow">→</div>
  <div class="node"><b>Evidence</b><span>five dashboards<br/>static site</span></div>
</div>

<style>
  .flow { display: flex; flex-wrap: wrap; align-items: stretch; gap: 0.5rem; margin: 1.5rem 0; }
  .node { flex: 1 1 0; min-width: 0; border: 1px solid #c9d6e2; background: #f4f8fb; border-radius: 10px; padding: 0.7rem 0.8rem; display: flex; flex-direction: column; gap: 0.25rem; }
  .node b { color: #1f5f8b; }
  .node span { font-size: 0.78rem; color: #57606a; line-height: 1.35; }
  .arrow { align-self: center; font-size: 1.1rem; color: #9aa3ad; }
  @media (max-width: 640px) { .arrow { display: none; } .node { flex: 1 1 130px; } }
</style>

## Explore

**Dashboards:** [Executive overview](/executive) · [Product and category](/products) · [Customer cohorts and retention](/customers) · [Inventory health](/inventory) (simulated) · [Fulfilment](/fulfilment) (simulated)

**Behind the numbers:** <a href="https://farzad-vaziri.github.io/retail-data-stack/docs/">dbt docs and lineage graph</a> · [Governance](/governance) · [BI tool choice](/bi-tool-choice) · [How the operations data was simulated](/simulation) · [Method log](/method-log)

**Code:** <a href="https://github.com/farzad-vaziri/retail-data-stack">GitHub repository</a> · <a href="https://github.com/farzad-vaziri/retail-data-stack/actions/workflows/ci.yml"><img alt="CI status" src="https://github.com/farzad-vaziri/retail-data-stack/actions/workflows/ci.yml/badge.svg" /></a>

```sql latest
select * from retail.m_monthly where is_partial_month = false order by month desc limit 1
```

<Alert status="info">
Latest full month, <b><Value data={latest} column=month fmt="mmmm yyyy" /></b>: revenue <b><Value data={latest} column=revenue fmt=gbp0 /></b> from <b><Value data={latest} column=orders fmt=num0 /></b> orders. Figures on the dashboards come from MetricFlow metrics; those marked <b>SIMULATED</b> do not describe a real company.
</Alert>

<PageFooter />
