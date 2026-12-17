---
title: Fulfilment
sidebar_position: 5
---

<PageHeader kicker="Dispatch speed and delivery time" tags={['sim']} />

<Alert status="warning">
<b>Everything on this page is simulated.</b> The file has no shipping data. Dispatch and delivery times were generated for each real order, with slower dispatch in the pre-Christmas peak (see <a href="/retail-data-stack/simulation">how the operations data was simulated</a>).
</Alert>

**On-time** means dispatched within **2 days** of the order (the service-level agreement, SLA, used here).

```sql trend
select month, on_time_dispatch_rate, dispatch_to_delivery_days from retail.m_monthly where is_partial_month = false order by month
```

## On-time dispatch rate

<LineChart data={trend} x=month y=on_time_dispatch_rate yFmt=pct0 xFmt="mmm yy" yMin=0.5 yMax=1
  title="Share of orders dispatched within 2 days (simulated)" colorPalette={['#e08a2c']}>
  <ReferenceArea xMin="2010-10-01" xMax="2010-12-01" label="Peak season" color="#e08a2c" />
  <ReferenceArea xMin="2011-10-01" xMax="2011-11-01" label="Peak season" color="#e08a2c" />
</LineChart>

```sql by_dc
select month, distribution_centre, on_time_dispatch_rate
from retail.m_fulfilment_dc
where month < date '2011-12-01'
order by month
```

<LineChart data={by_dc} x=month y=on_time_dispatch_rate series=distribution_centre yFmt=pct0 xFmt="mmm yy" yMin=0.4 yMax=1
  title="On-time dispatch by distribution centre (simulated; DC-UK ships UK and rest of world, DC-EU ships Europe)" />

## Dispatch-to-delivery time

```sql by_country
select country, dispatch_to_delivery_days, shipment_count, on_time_dispatch_rate
from retail.m_fulfilment_country
where shipment_count >= 40
order by dispatch_to_delivery_days desc
```

<BarChart data={by_country} x=country y=dispatch_to_delivery_days swapXY=true yFmt=num1 sort=false
  title="Average days from dispatch to delivery, destinations with 40+ shipments (simulated)" colorPalette={['#e08a2c']} />

## Shipments by destination

```sql geo
select country, dispatch_to_delivery_days, shipment_count
from retail.m_fulfilment_country
where country <> 'United Kingdom' and shipment_count >= 40
```

<ScatterPlot data={geo} x=shipment_count y=dispatch_to_delivery_days size=shipment_count series=country
  xAxisTitle="Shipments" yAxisTitle="Days dispatch to delivery" xFmt=num0 yFmt=num1 legend=false
  title="Non-UK destinations: volume against delivery time (simulated)" />

The United Kingdom (about nine in ten shipments) is left out so the other destinations stay readable. Delivery time follows the distance bands set in the simulation (near Europe, far Europe, rest of world).

<Details title="What this page can and cannot tell you">

- **Can:** show how the on-time and delivery-time metrics are built from shipment timestamps and sliced by month, centre and country.
- **Cannot:** say anything real about how fast this retailer shipped. The two distribution centres are fictional.
- **Source:** order dates and destinations are real (UCI Online Retail II, CC BY 4.0); dispatch and delivery times are simulated with a fixed seed (42).

</Details>

<PageFooter />
