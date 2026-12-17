---
title: Executive overview
sidebar_position: 1
---

<PageHeader kicker="Sales, margin, customers and returns at a glance" tags={['real','mixed']} />

```sql last_month
with cur as (
  select * from retail.m_monthly where is_partial_month = false order by month desc limit 1
)
select
  cur.month,
  cur.revenue,                cur.revenue / py.revenue - 1                       as revenue_yoy,
  cur.gross_margin_pct,       (cur.gross_margin_pct - py.gross_margin_pct) * 100 as margin_pts,
  cur.orders,                 cur.orders / py.orders - 1                         as orders_yoy,
  cur.average_order_value,    cur.average_order_value / py.average_order_value - 1 as aov_yoy,
  cur.customers,              cur.customers / py.customers - 1                   as customers_yoy,
  cur.return_rate,            (cur.return_rate - py.return_rate) * 100           as return_pts
from cur
join retail.m_monthly py on py.month = cur.month - interval 1 year
```

<Alert status="info">
Latest full month: <b><Value data={last_month} column=month fmt="mmmm yyyy" /></b> — every change below is against the <b>same month a year earlier</b>, because the business is strongly seasonal. The data ends on 9 Dec 2011, so December 2011 is left out of trends.
</Alert>

<Grid cols=3>
  <BigValue data={last_month} value=revenue fmt=gbp0 title="Revenue" comparison=revenue_yoy comparisonFmt=pct1 comparisonTitle="vs last year" />
  <BigValue data={last_month} value=gross_margin_pct fmt=pct1 title="Gross margin % (simulated cost)" comparison=margin_pts comparisonDelta=false comparisonFmt='+0.0" pts";-0.0" pts"' comparisonTitle="vs last year" />
  <BigValue data={last_month} value=orders fmt=num0 title="Orders" comparison=orders_yoy comparisonFmt=pct1 comparisonTitle="vs last year" />
  <BigValue data={last_month} value=average_order_value fmt=gbp0 title="Average order value" comparison=aov_yoy comparisonFmt=pct1 comparisonTitle="vs last year" />
  <BigValue data={last_month} value=customers fmt=num0 title="Active customers" comparison=customers_yoy comparisonFmt=pct1 comparisonTitle="vs last year" />
  <BigValue data={last_month} value=return_rate fmt=pct1 title="Return rate (value)" comparison=return_pts comparisonDelta=false comparisonFmt='+0.0" pts";-0.0" pts"' downIsGood=true comparisonTitle="vs last year" />
</Grid>

## Revenue and gross margin

```sql trend
select month, revenue, gross_margin_pct
from retail.m_monthly
where is_partial_month = false
order by month
```

<LineChart
  data={trend}
  x=month
  y=revenue
  y2=gross_margin_pct
  y2SeriesType=line
  yFmt=gbp0k
  y2Fmt=pct0
  xFmt="mmm yy"
  title="Monthly revenue (left) and gross margin % (right, simulated cost)"
  y2Min=0
  y2Max=0.6
/>

Revenue is **real** sales in GBP before returns. Gross margin uses a **simulated** unit cost, so read its level as illustrative and its movements as driven by price and mix.

## New versus returning customers

```sql segments
select month, 'New customers' as segment, new_customer_revenue as revenue
from retail.m_monthly where is_partial_month = false
union all
select month, 'Returning customers', returning_customer_revenue
from retail.m_monthly where is_partial_month = false
union all
select month, 'No customer ID', revenue - new_customer_revenue - returning_customer_revenue
from retail.m_monthly where is_partial_month = false
order by month
```

<BarChart
  data={segments}
  x=month
  y=revenue
  series=segment
  type=stacked
  yFmt=gbp0k
  xFmt="mmm yy"
  title="Revenue by customer type"
  colorPalette={['#e08a2c','#1f5f8b','#9aa3ad']}
  seriesOrder={['Returning customers','New customers','No customer ID']}
/>

"New" means the customer's first order **seen in the data**. The file starts in Dec 2009, so everyone looks new in the first months; the new-customer share is only meaningful from mid-2010 on. About a fifth of order lines have no customer ID and are shown separately.

## Where the revenue comes from

```sql countries
select
  country,
  sum(case when year = 2010 then revenue end) as revenue_2010,
  sum(case when year = 2011 then revenue end) as revenue_2011_to_9_dec
from retail.m_country
group by 1
order by coalesce(revenue_2010, 0) + coalesce(revenue_2011_to_9_dec, 0) desc
limit 12
```

<DataTable data={countries} rows=12 rowShading=true>
  <Column id=country title="Country" />
  <Column id=revenue_2010 title="2010 (full year)" fmt=gbp0 contentType=bar barColor="#b9d3e8" />
  <Column id=revenue_2011_to_9_dec title="2011 (to 9 Dec)" fmt=gbp0 contentType=bar barColor="#f5d3a8" />
</DataTable>

<Details title="What this page can and cannot tell you">

- **Can:** the shape of demand over two years, how seasonal it is, and how much of it comes from repeat customers.
- **Cannot:** profit. Costs are simulated, so margin is a worked example of the metric, not a finding about this retailer.
- **Cannot:** anything after 9 Dec 2011, or anything about customers who bought before Dec 2009.
- **Source:** UCI Online Retail II (CC BY 4.0), 1 Dec 2009 – 9 Dec 2011; figures come from MetricFlow metrics defined in the dbt project.

</Details>

<PageFooter />
