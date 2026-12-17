select
    cast(l.line_id as bigint)            as line_id,
    l.invoice_no,
    l.invoice_date                       as order_date,
    l.stock_code,
    cast(l.customer_id as bigint)        as customer_id,
    l.country,
    cast(l.quantity as bigint)           as quantity,
    cast(l.unit_price_gbp as double)     as unit_price_gbp,
    cast(l.revenue_gbp as double)        as revenue_gbp,
    cast(l.cost_gbp as double)           as cost_gbp,
    cast(l.gross_margin_gbp as double)   as gross_margin_gbp,
    o.customer_type
from {{ ref('int_order_lines') }} l
join {{ ref('fct_orders') }} o using (invoice_no)
