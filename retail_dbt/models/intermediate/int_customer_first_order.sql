{# First order seen in the data for each customer (note: left-censored at Dec 2009). #}
with ranked as (
    select customer_id, invoice_no, order_ts, order_date, country,
           row_number() over (partition by customer_id order by order_ts, invoice_no) as rn
    from {{ ref('int_orders') }}
    where customer_id is not null
)
select customer_id, invoice_no as first_invoice_no, order_ts as first_order_ts,
       order_date as first_order_date, country as first_country
from ranked where rn = 1
