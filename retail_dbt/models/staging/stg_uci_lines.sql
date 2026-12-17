{# Cleaned invoice lines. Returns (invoice prefix C) are kept as real returns. #}
select
    row_number() over (order by invoice_ts, invoice_no, stock_code, raw_row_id) as line_id,
    invoice_no,
    stock_code,
    description,
    quantity,
    invoice_ts,
    cast(invoice_ts as date)               as invoice_date,
    unit_price_gbp,
    round(quantity * unit_price_gbp, 4)    as line_amount_gbp,
    customer_id,
    country,
    invoice_no like 'C%'                   as is_return
from {{ ref('stg_uci_lines_classified') }}
where drop_reason is null
