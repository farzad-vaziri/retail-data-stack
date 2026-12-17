---
title: How the operations data was simulated
sidebar_position: 9
---

<PageHeader kicker="Costs, shipments and stock are invented, on purpose and in the open" tags={['sim']} />

The sales file has **no costs, no shipment times and no stock records**. To show margin, fulfilment and inventory metrics working end to end, a script (`scripts/simulate_operations.py`) generates them from the **real order lines** with a fixed random seed (**42**). All parameters sit in one file, `config/simulation.yml`, and the output is loaded into dbt as its own source with its own tests.

## What is simulated

| Layer | How it is generated | Where it appears |
|---|---|---|
| **Unit cost** | Each product's cost is a share of the low end (10th percentile) of the prices it actually sold at. The share depends on the product's price band (about 55% to 72%) with a little random variation. On any single sales line, cost is capped at 95% of the price charged, so no line is sold below a 5% margin. | Gross margin on Executive and Product pages |
| **Shipments** | Each real order gets a dispatch time (gamma-distributed, about 1 day on average) and a delivery time that depends on the destination country (UK about 2 days, nearer Europe about 4, farther Europe about 6, rest of world about 10). Between 20 Oct and 20 Dec, about a third of orders get an extra delay (average 2.5 days). Two fictional distribution centres: DC-UK and DC-EU. | Fulfilment page |
| **Inventory** | A daily stock level per product from a simple "(s, S)" policy: when stock plus orders on the way falls to s, order up to S. Lead time is 5 to 10 days per product; s and S come from the product's own demand. Demand is the real daily units sold, so stock-outs happen when real demand is lumpy. | Inventory page |

## What it can and cannot tell you

- **Can:** show how the metrics (margin %, on-time dispatch rate, stock cover, stock-out rate) are defined, computed and sliced.
- **Cannot:** say anything about this retailer's real costs, carriers or stock. Every level here is an assumption.
- Costs depend on price, so category margin differences mostly reflect price mix.
- Shipments are independent of one another: no capacity limits, no carrier failures.
- The stock policy uses each product's whole-period demand to set its parameters. A real planner would only know the past, so these stock-outs are rosier than reality.

## Safeguards

- Reproducible: same seed, same output (tested).
- Separate seeds per layer, so changing one never changes another.
- Timestamps always ordered; stock never negative (tested).
- Every simulated figure is marked **SIMULATED** on its page.

<PageFooter />
