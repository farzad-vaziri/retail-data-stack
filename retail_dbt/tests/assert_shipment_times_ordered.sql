-- delivered >= dispatched >= ordered
select * from {{ ref('fct_shipments') }}
where not (delivered_ts >= dispatched_ts and dispatched_ts >= ordered_ts)
