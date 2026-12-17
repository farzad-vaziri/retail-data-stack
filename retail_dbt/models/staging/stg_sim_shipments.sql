select
    invoice_no,
    country,
    dc                                   as distribution_centre,
    cast(ordered_ts as timestamp)        as ordered_ts,
    cast(dispatched_ts as timestamp)     as dispatched_ts,
    cast(delivered_ts as timestamp)      as delivered_ts,
    is_peak_order
from {{ source('sim_ops', 'sim_shipments') }}
