with o as (
    select *,
        case when customer_id is null then null
             else row_number() over (partition by customer_id order by order_ts, invoice_no) end as order_seq,
        lag(order_ts) over (partition by customer_id order by order_ts, invoice_no) as prev_order_ts,
        min(order_date) over (partition by customer_id) as first_order_date_seen
    from {{ ref('int_orders') }}
)
select
    invoice_no,
    order_ts,
    order_date,
    cast(customer_id as bigint)                          as customer_id,
    country,
    cast(line_count as bigint)                           as line_count,
    cast(units as bigint)                                as units,
    cast(revenue_gbp as double)                          as revenue_gbp,
    cast(cost_gbp as double)                             as cost_gbp,
    cast(gross_margin_gbp as double)                     as gross_margin_gbp,
    cast(order_seq as bigint)                            as order_seq,
    case when customer_id is null then 'unknown'
         when order_seq = 1 then 'new' else 'returning' end as customer_type,
    cast(date_diff('day', prev_order_ts, order_ts) as bigint) as days_since_prev_order,
    cast(date_diff('month', date_trunc('month', first_order_date_seen), date_trunc('month', order_date)) as bigint)
                                                         as months_since_first_order
from o
