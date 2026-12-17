---
title: Product and category
sidebar_position: 2
---

<PageHeader kicker="What sells, what earns, what comes back" tags={['real','mixed']} />

<script>
  const catOrder = ['Kitchen & dining','Home décor','Other','Bags & accessories','Candles & lighting','Storage & organising','Cards & stationery','Christmas & seasonal','Garden & outdoor','Toys & games','Jewellery & hair'];
  const catColors = ['#1f5f8b','#e08a2c','#9aa3ad','#3f9168','#d4b21f','#7a6bb5','#b5546b','#c0392b','#1f8a8a','#e06fa5','#6b4f2a'];
</script>

```sql cat
select * from retail.m_category order by revenue desc
```

## Revenue and margin by category

<BarChart data={cat} x=category y=revenue series=category type=stacked swapXY=true sort=false
  yFmt=gbp0k title="Revenue by category, Dec 2009 – Dec 2011" legend=false colorPalette={catColors} seriesOrder={catOrder} />

<BarChart data={cat} x=category y=gross_margin_pct series=category type=stacked swapXY=true sort=false
  yFmt=pct0 title="Gross margin % by category (simulated cost)" legend=false colorPalette={catColors} seriesOrder={catOrder} yMin=0 yMax=0.6 />

Categories come from a **keyword rule** on product descriptions (documented in the dbt project); "Other" holds what no keyword matched. Margin uses the **simulated** unit cost, which is set by price band, so differences between categories mostly reflect their price mix.

## How concentrated is revenue?

```sql pareto
select
  rank() over (order by revenue desc) as product_rank,
  sum(revenue) over (order by revenue desc rows unbounded preceding) / sum(revenue) over () as cum_share
from retail.m_product
where revenue > 0
```

```sql pareto_stat
select
  count(*) as products,
  min(product_rank) filter (where cum_share >= 0.8) as products_for_80pct
from (
  select rank() over (order by revenue desc) as product_rank,
    sum(revenue) over (order by revenue desc rows unbounded preceding) / sum(revenue) over () as cum_share
  from retail.m_product where revenue > 0
)
```

<LineChart data={pareto} x=product_rank y=cum_share yFmt=pct0 xFmt=num0 title="Cumulative share of revenue by product rank (Pareto)" yMin=0 yMax=1 markers=false>
  <ReferenceLine y=0.8 label="80% of revenue" />
</LineChart>

<b><Value data={pareto_stat} column=products_for_80pct fmt=num0 /></b> of <Value data={pareto_stat} column=products fmt=num0 /> products bring in 80% of revenue.

## Returns by category

<BarChart data={cat} x=category y=return_rate series=category type=stacked swapXY=true sort=false
  yFmt=pct1 title="Return rate by category (value of returns / revenue)" legend=false colorPalette={catColors} seriesOrder={catOrder} />

Returns are **real**: cancellation invoices in the file. They are matched to earlier purchases where possible, and some refer to sales made before Dec 2009, so rates can slightly overstate. One extreme case sits in the data: an 80,995-unit order on 9 Dec 2011 (invoice 581483) that was cancelled in full the same day, which on its own lifts the Cards & stationery rate.

## Bought together

```sql pairs
select description_a as "Product A", description_b as "Product B", pair_orders as "Orders with both", lift as "Lift"
from retail.ref_product_pairs
where lift >= 3
order by pair_orders desc
limit 15
```

<DataTable data={pairs} rows=15 rowShading=true>
  <Column id="Product A" />
  <Column id="Product B" />
  <Column id="Orders with both" fmt=num0 contentType=bar barColor="#b9d3e8" />
  <Column id="Lift" fmt=num1 />
</DataTable>

Lift above 1 means the pair appears together more often than chance would suggest. Pairs of near-identical items (colour variants) top the list, which says more about how people shop than about cross-selling.

<Details title="What this page can and cannot tell you">

- **Can:** which kinds of product carry the revenue, how concentrated it is, and which products travel together in baskets.
- **Cannot:** which category is most profitable; costs are simulated.
- **Cannot:** why returns happen; the file has no reason codes.
- **Source:** UCI Online Retail II (CC BY 4.0). Pair counts use A/B-class products in orders with at most 60 such products.

</Details>

<PageFooter />
