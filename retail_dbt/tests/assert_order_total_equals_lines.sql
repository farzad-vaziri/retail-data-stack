-- order revenue equals the sum of its lines (to the penny)
select o.invoice_no
from {{ ref('fct_orders') }} o
join (select invoice_no, sum(revenue_gbp) as r from {{ ref('fct_order_items') }} group by 1) i using (invoice_no)
where abs(o.revenue_gbp - i.r) > 0.01
