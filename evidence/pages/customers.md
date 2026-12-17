---
title: Customer cohorts and retention
sidebar_position: 3
---

<PageHeader kicker="Who comes back, and how fast" tags={['real']} />

<Alert status="info">
Only aggregates are shown; no customer-level rows are published. A cohort is every customer whose first order <b>seen in the data</b> fell in a given month.
</Alert>

## Monthly cohort heatmap

```sql cohort
select strftime(m.cohort_month, '%Y-%m') as cohort, m.months_since_first as months_after_first_order,
  m.customers / c.new_customers as active_share
from retail.m_cohort_matrix m
join retail.m_cohort_month c using (cohort_month)
where m.months_since_first between 0 and 12 and c.new_customers >= 50
order by m.months_since_first, m.cohort_month
```

<Heatmap data={cohort} x=months_after_first_order y=cohort value=active_share valueFmt=pct0
  title="Share of each cohort that ordered again, by months since first order" colorScale={['#f2f6fa','#1f5f8b']} min=0 max=0.6
  xLabelRotation=0 />

Month 0 is the first order and always shows the cohort's own activity. Pale cells mean few customers were active; seasonal peaks stand out as darker columns on the diagonal.

## 90-day retention and repeat purchase

```sql retention
select cohort_month, retention_90d, repeat_purchase_rate
from retail.m_cohort_month
where retention_90d is not null and new_customers >= 50
order by cohort_month
```

<LineChart data={retention} x=cohort_month y={['retention_90d','repeat_purchase_rate']} yFmt=pct0 xFmt="mmm yy"
  title="90-day retention and repeat-purchase rate, by first-order month" yMin=0 yMax=1 />

*90-day retention*: share of a cohort that ordered again within 90 days of the first order (cohorts at least 90 days old). *Repeat-purchase rate*: share that ordered at least twice by the end of the data, so older cohorts have had longer to qualify.

```sql curve
with s as (select order_seq, customers from retail.m_order_seq where order_seq <= 12)
select a.order_seq as order_number, b.customers / a.customers as share_who_order_again
from s a join s b on b.order_seq = a.order_seq + 1
order by 1
```

<BarChart data={curve} x=order_number y=share_who_order_again yFmt=pct0 title="Repeat-purchase curve: share who place another order after order n"
  xAxisTitle="After order number" yMin=0 yMax=1 colorPalette={['#1f5f8b']} />

## Simple lifetime value by first-purchase country

```sql clv
select first_country as country, new_customers as customers, simple_clv
from retail.m_cohort_country
where new_customers >= 15
order by simple_clv desc
limit 12
```

<BarChart data={clv} x=country y=simple_clv swapXY=true yFmt=gbp0 title="Average revenue per customer over the period seen (countries with at least 15 customers)"
  colorPalette={['#1f5f8b']} />

"Simple" CLV is historical revenue per customer, not a forecast. It favours customers who arrived early in the data and had more time to order.

<Details title="What this page can and cannot tell you">

- **Can:** how quickly and how often customers return, and how that varies by cohort and country.
- **Cannot:** the true age of a customer. The file starts in Dec 2009, so December 2009's "new" customers include many existing ones.
- **Cannot:** anything about orders with no customer ID (about a fifth of lines).
- **Source:** UCI Online Retail II (CC BY 4.0); all figures are real; no simulation is used on this page.

</Details>

<PageFooter />
