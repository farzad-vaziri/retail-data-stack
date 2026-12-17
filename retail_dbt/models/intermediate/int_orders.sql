{# One row per sales invoice. #}
select
    invoice_no,
    min(invoice_ts)                         as order_ts,
    cast(min(invoice_ts) as date)           as order_date,
    max(customer_id)                        as customer_id,
    max(country)                            as country,
    count(*)                                as line_count,
    sum(quantity)                           as units,
    round(sum(revenue_gbp), 4)              as revenue_gbp,
    round(sum(cost_gbp), 4)                 as cost_gbp,
    round(sum(gross_margin_gbp), 4)         as gross_margin_gbp
from {{ ref('int_order_lines') }}
group by invoice_no
