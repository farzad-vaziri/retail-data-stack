with agg as (
    select customer_id,
        count(*) as orders, sum(revenue_gbp) as lifetime_revenue_gbp,
        sum(gross_margin_gbp) as lifetime_margin_gbp, sum(units) as units,
        max(order_date) as last_order_date
    from {{ ref('int_orders') }} where customer_id is not null group by 1
),
second as (
    select customer_id, min(order_ts) as second_order_ts
    from (select customer_id, order_ts,
                 row_number() over (partition by customer_id order by order_ts, invoice_no) rn
          from {{ ref('int_orders') }} where customer_id is not null) where rn = 2
    group by 1
)
select
    cast(f.customer_id as bigint)                       as customer_id,
    f.first_order_date,
    cast(date_trunc('month', f.first_order_date) as date) as first_order_month,
    f.first_country,
    a.last_order_date,
    cast(a.orders as bigint)                            as orders,
    cast(a.lifetime_revenue_gbp as double)              as lifetime_revenue_gbp,
    cast(a.lifetime_margin_gbp as double)               as lifetime_margin_gbp,
    cast(a.units as bigint)                             as units,
    cast(a.orders >= 2 as integer)                      as is_repeat_customer,
    cast(f.first_order_date <= date '{{ var("data_as_of") }}' - {{ var("retention_window_days") }} as integer)
                                                        as eligible_90d,
    cast(f.first_order_date <= date '{{ var("data_as_of") }}' - {{ var("retention_window_days") }}
         and s.second_order_ts is not null
         and s.second_order_ts <= f.first_order_ts + interval ({{ var("retention_window_days") }}) day as integer)
                                                        as retained_90d
from {{ ref('int_customer_first_order') }} f
join agg a using (customer_id)
left join second s using (customer_id)
