---
title: Inventory health
sidebar_position: 4
---

<PageHeader kicker="Stock cover and stock-outs by product class" tags={['sim']} />

<Alert status="warning">
<b>Everything on this page is simulated.</b> The file has no stock records. Daily stock was generated from <i>real demand</i> with a simple reorder policy (see <a href="/retail-data-stack/simulation">how the operations data was simulated</a>), so the patterns show the metrics working, not how the real retailer ran its stock.
</Alert>

```sql grid
select abc_class as "ABC class (revenue)", xyz_class as "XYZ class (demand variability)", stock_out_rate
from retail.m_inventory_abcxyz
order by abc_class, xyz_class
```

## ABC-XYZ grid: stock-out rate (simulated)

<Heatmap data={grid} x="XYZ class (demand variability)" y="ABC class (revenue)" value=stock_out_rate valueFmt=pct1
  title="Share of product-days with unmet demand (simulated)" colorScale={['#fff6ea','#e08a2c']} />

**A** = products making up the first 80% of revenue, **B** the next 15%, **C** the rest. **X** = steady monthly demand, **Y** = variable, **Z** = erratic or with under six months of history.

```sql counts
select abc_class as "ABC class", xyz_class as "XYZ class", product_count as products
from retail.m_product_counts order by 1, 2
```

<DataTable data={counts} rows=9>
  <Column id="ABC class" />
  <Column id="XYZ class" />
  <Column id="products" title="Products" fmt=num0 contentType=bar barColor="#b9d3e8" />
</DataTable>

## Stock cover by class

```sql last_full
select max(month) as month from retail.m_monthly where is_partial_month = false
```

```sql cover
select g.abc_class as "ABC class", g.xyz_class as "XYZ class", g.stock_cover_days
from retail.m_inventory_grid g join ${last_full} l on g.month = l.month
order by 1, 2
```

<Heatmap data={cover} x="XYZ class" y="ABC class" value=stock_cover_days valueFmt=num0
  title="Stock cover in days at the end of the last full month (simulated)" colorScale={['#fff6ea','#e08a2c']} />

*Stock cover* = units on hand at month end divided by average daily demand over the previous 28 days.

## By category and over time

```sql cat
select * from retail.m_category order by stock_out_rate desc
```

<script>
  const catOrder = ['Kitchen & dining','Home décor','Other','Bags & accessories','Candles & lighting','Storage & organising','Cards & stationery','Christmas & seasonal','Garden & outdoor','Toys & games','Jewellery & hair'];
  const catColors = ['#1f5f8b','#e08a2c','#9aa3ad','#3f9168','#d4b21f','#7a6bb5','#b5546b','#c0392b','#1f8a8a','#e06fa5','#6b4f2a'];
</script>

<BarChart data={cat} x=category y=stock_out_rate series=category type=stacked swapXY=true sort=false yFmt=pct1
  title="Stock-out rate by category (simulated)" legend=false colorPalette={catColors} seriesOrder={catOrder} />

```sql trend
select month, stock_out_rate, stock_cover_days from retail.m_monthly where is_partial_month = false order by month
```

<LineChart data={trend} x=month y=stock_out_rate yFmt=pct1 xFmt="mmm yy" title="Stock-out rate by month (simulated)" colorPalette={['#e08a2c']} />
<LineChart data={trend} x=month y=stock_cover_days yFmt=num0 xFmt="mmm yy" title="Stock cover in days, month end (simulated)" colorPalette={['#e08a2c']} />

<Details title="What this page can and cannot tell you">

- **Can:** show how stock cover and stock-out rate are defined and how they would behave under a simple reorder policy.
- **Cannot:** tell you anything real about this retailer's stock. Lead times, reorder points and starting stock are assumptions.
- **Why include it:** to show an inventory data model, ABC-XYZ classification and metrics built end to end, with the simulation clearly labelled.

</Details>

<PageFooter />
