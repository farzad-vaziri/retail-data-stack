---
title: BI tool choice
sidebar_position: 7
---

<PageHeader kicker="Five tools, one question: which fits a dbt-based stack?" tags={['real']} />

This site uses **Evidence** because it is code-first, version-controlled and free to host as a static site. That suits a portfolio piece. A company would weigh other things. Prices below were checked on the vendors' own sites on **17 December 2026**; they change, so confirm before deciding. The feature summary is a short, general view and should also be checked against current vendor documentation.

| | Power BI | Looker | Metabase | Lightdash | Sigma |
|---|---|---|---|---|---|
| **Semantic layer** | Semantic models (DAX), strong inside Microsoft | LookML: a code-first, central model | Light layer: models and metrics defined in the app | Built on dbt: metrics and dimensions live in dbt YAML | Workbook-level modelling on the warehouse; a newer semantic layer |
| **Governance and row-level access** | Row-level security in models; Entra ID sign-in | Mature: access filters, user attributes, roles | Group permissions; row and column security on Pro and Enterprise | Roles and spaces; user-attribute row filters on paid plans | Warehouse-aware permissions and user attributes |
| **Self-serve exploration** | Excellent for Microsoft users | Good once models are built | Excellent for non-technical users (query builder) | Good for dbt teams; SQL-first | Spreadsheet-style, familiar to Excel users |
| **Version control** | Project files with Git integration (via Fabric) | Native Git workflow for LookML | Export to files on Pro and Enterprise | Native: dbt project in Git | Limited; check current docs |
| **Cost (list, checked 17 Dec 2026)** | Pro $14, Premium Per User $24 per user per month (paid yearly); Desktop free | Annual contract, "call sales"; user licences by role | Open source free; Cloud Starter $100/month incl. 5 users (+$6/user); Pro $575/month incl. 10 users (+$12/user); Enterprise custom | Open source free; Cloud Pro from $3,000/month, no per-seat charge; Enterprise custom | Quote only; licences by role (View, Act, Analyze, Build) |
| **Hosting** | SaaS (plus on-premise report server) | Google Cloud or customer-hosted | SaaS or self-hosted | SaaS or self-hosted | SaaS only |

## When to switch, and how to migrate

- **Switch away from Evidence** when many non-technical people need to explore data themselves, when you need row-level access per user, or when scheduled email and alerts matter more than version control.
- **Move to Metabase or Power BI** for broad self-serve. Keep the dbt marts and the MetricFlow definitions as the single source; the tool reads the marts, so the dashboards are the only thing to rebuild.
- **Move to Lightdash or Looker** when the metric layer should live next to the dbt project (Lightdash) or in a dedicated, governed model (Looker). Port metric definitions first (MetricFlow YAML to the tool's own syntax), then dashboards.
- **Migration order that works anywhere:** freeze metric definitions, rebuild the five or six most-used dashboards, run both tools side by side for a cycle and compare numbers, then retire the old one. The cross-check test in this repo (metrics recomputed in plain SQL) is the model for that comparison.
- A note on the semantic layer: dbt's hosted Semantic Layer API is a paid dbt Cloud feature. This project runs MetricFlow locally with dbt-core, so BI tools do not query it directly here; the metrics are exported to files the site reads.

**Pricing sources (viewed 17 Dec 2026):** Microsoft Power BI pricing page; Metabase pricing reference (metabase.com/pricing); Lightdash pricing (lightdash.com/pricing); Google Cloud Looker pricing page; Sigma lists no public price (quote only).

<PageFooter />
