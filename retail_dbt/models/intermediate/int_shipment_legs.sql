{# SIMULATED shipment legs: order -> dispatch -> delivery. #}
select
    invoice_no, country, distribution_centre, is_peak_order,
    ordered_ts, dispatched_ts, delivered_ts,
    date_diff('second', ordered_ts, dispatched_ts) / 3600.0      as dispatch_hours,
    date_diff('second', dispatched_ts, delivered_ts) / 86400.0   as delivery_days,
    dispatched_ts <= ordered_ts + interval ({{ var('dispatch_sla_days') }}) day as dispatched_on_time
from {{ ref('stg_sim_shipments') }}
