{# Every raw line with the FIRST cleaning rule it breaks (null = kept). #}
with raw as (
    select
        row_number() over (order by invoice_ts, invoice_no, stock_code, quantity) as raw_row_id,
        upper(trim(invoice_no))        as invoice_no,
        upper(trim(stock_code))        as stock_code,
        nullif(trim(description), '')  as description,
        quantity,
        invoice_ts,
        unit_price_gbp,
        customer_id,
        trim(country)                  as country
    from {{ source('uci_retail', 'online_retail_lines') }}
),
ranked as (
    select *,
        row_number() over (
            partition by invoice_no, stock_code, quantity, invoice_ts, unit_price_gbp, customer_id, country
            order by raw_row_id
        ) as dup_rank
    from raw
)
select
    *,
    case
        when dup_rank > 1                                              then 'duplicate_line'
        when not regexp_matches(stock_code, '{{ var("product_code_regex") }}', 'i') then 'non_product_code'
        when unit_price_gbp <= 0                                       then 'non_positive_price'
        when invoice_no like 'C%' and quantity >= 0                    then 'cancellation_with_positive_qty'
        when invoice_no not like 'C%' and quantity <= 0                then 'sale_with_non_positive_qty'
    end as drop_reason
from ranked
