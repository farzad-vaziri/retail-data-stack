select
    invoice_no,
    cast(ordered_ts as date)                 as order_date,
    country,
    distribution_centre,
    cast(ordered_ts as timestamp)            as ordered_ts,
    cast(dispatched_ts as timestamp)         as dispatched_ts,
    cast(delivered_ts as timestamp)          as delivered_ts,
    cast(dispatch_hours as double)           as dispatch_hours,
    cast(delivery_days as double)            as delivery_days,
    cast(dispatched_on_time as integer)      as dispatched_on_time,
    is_peak_order
from {{ ref('int_shipment_legs') }}
