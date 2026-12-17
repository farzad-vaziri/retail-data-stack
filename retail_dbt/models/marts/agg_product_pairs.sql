{{ config(materialized='table') }}
{# Products bought together (market-basket pairs). Descriptive analysis, not a metric.
   Only A/B-class products, invoices with at most 60 distinct such products, pairs seen in >= 30 orders. #}
with items as (
    select distinct i.invoice_no, i.stock_code
    from {{ ref('fct_order_items') }} i
    join {{ ref('dim_products') }} p using (stock_code)
    where p.abc_class in ('A', 'B')
),
sized as (
    select invoice_no from items group by 1 having count(*) <= 60
),
base as (
    select i.* from items i join sized using (invoice_no)
),
n as (select count(distinct invoice_no) as n_orders from base),
single as (select stock_code, count(*) as orders_with from base group by 1),
pairs as (
    select a.stock_code as product_a, b.stock_code as product_b, count(*) as pair_orders
    from base a join base b on a.invoice_no = b.invoice_no and a.stock_code < b.stock_code
    group by 1, 2
    having count(*) >= 30
)
select
    p.product_a, pa.description as description_a,
    p.product_b, pb.description as description_b,
    cast(p.pair_orders as bigint) as pair_orders,
    cast(p.pair_orders * 1.0 * n.n_orders / (sa.orders_with * sb.orders_with) as double) as lift
from pairs p
cross join n
join single sa on sa.stock_code = p.product_a
join single sb on sb.stock_code = p.product_b
join {{ ref('dim_products') }} pa on pa.stock_code = p.product_a
join {{ ref('dim_products') }} pb on pb.stock_code = p.product_b
