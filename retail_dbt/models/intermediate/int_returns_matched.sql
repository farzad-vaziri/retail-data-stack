{# Match each return line to the customer's earlier purchases of the same product.
   matched  = net units bought before >= units returned
   partial  = some, but fewer units bought before
   unmatched= none bought inside the data window (e.g. bought before Dec 2009)
   no_customer = line has no customer id, cannot be matched #}
with events as (
    select line_id, customer_id, stock_code, invoice_ts, 0 as ev_order, quantity as signed_qty
    from {{ ref('int_order_lines') }} where customer_id is not null
    union all
    select line_id, customer_id, stock_code, invoice_ts, 1 as ev_order, quantity as signed_qty
    from {{ ref('stg_uci_lines') }} where is_return and customer_id is not null
),
windowed as (
    select line_id, ev_order,
        coalesce(sum(signed_qty) over (
            partition by customer_id, stock_code
            order by invoice_ts, ev_order, line_id
            rows between unbounded preceding and 1 preceding), 0) as available_before
    from events
),
returns as (
    select r.line_id, r.invoice_no, r.stock_code, r.invoice_ts, r.invoice_date, r.customer_id, r.country,
           -r.quantity as returned_units, -r.line_amount_gbp as refund_gbp,
           coalesce(w.available_before, 0) as available_before
    from {{ ref('stg_uci_lines') }} r
    left join windowed w on w.line_id = r.line_id and w.ev_order = 1
    where r.is_return
)
select
    r.line_id, r.invoice_no, r.stock_code, r.invoice_ts, r.invoice_date, r.customer_id, r.country,
    r.returned_units, r.refund_gbp, r.available_before,
    case
        when r.customer_id is null then 'no_customer'
        when r.available_before >= r.returned_units then 'matched'
        when r.available_before > 0 then 'partial'
        else 'unmatched'
    end as match_status,
    p.invoice_no as original_invoice_no
from returns r
asof left join (
    select customer_id, stock_code, invoice_ts, invoice_no from {{ ref('int_order_lines') }}
    where customer_id is not null
) p
  on r.customer_id = p.customer_id and r.stock_code = p.stock_code and r.invoice_ts >= p.invoice_ts
