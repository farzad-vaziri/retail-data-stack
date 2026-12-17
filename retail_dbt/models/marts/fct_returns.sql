select
    cast(line_id as bigint)              as line_id,
    invoice_no                           as return_invoice_no,
    invoice_date                         as return_date,
    stock_code,
    cast(customer_id as bigint)          as customer_id,
    country,
    cast(returned_units as bigint)       as returned_units,
    cast(refund_gbp as double)           as refund_gbp,
    match_status,
    original_invoice_no
from {{ ref('int_returns_matched') }}
