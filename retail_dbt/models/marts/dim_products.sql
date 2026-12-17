with sales as (
    select stock_code, sum(quantity) as units_sold, sum(revenue_gbp) as revenue_gbp,
           min(invoice_date) as first_sold_date, max(invoice_date) as last_sold_date,
           median(unit_price_gbp) as median_price_gbp
    from {{ ref('int_order_lines') }} group by 1
),
descr as (
    select stock_code, mode(description) as description
    from {{ ref('stg_uci_lines') }} where description is not null group by 1
),
cat_rule as (
    select d.stock_code,
        arg_min(k.category, k.priority) as category
    from descr d
    join {{ ref('product_category_keywords') }} k on position(k.keyword in upper(d.description)) > 0
    group by 1
),
abc as (
    select stock_code,
        sum(revenue_gbp) over (order by revenue_gbp desc, stock_code) / sum(revenue_gbp) over () as cum_share
    from sales
),
monthly as (
    select stock_code, date_trunc('month', invoice_date) as m, sum(quantity) as units
    from {{ ref('int_order_lines') }} group by 1, 2
),
span as (
    select s.stock_code, unnest(generate_series(date_trunc('month', s.first_sold_date),
                                                date_trunc('month', s.last_sold_date), interval 1 month)) as m
    from sales s
),
cv as (
    select sp.stock_code, count(*) as months_active,
           stddev_pop(coalesce(mo.units, 0)) / nullif(avg(coalesce(mo.units, 0)), 0) as cv
    from span sp left join monthly mo on mo.stock_code = sp.stock_code and mo.m = cast(sp.m as date)
    group by 1
)
select
    s.stock_code,
    coalesce(d.description, 'unknown')                       as description,
    coalesce(c.category, 'Other')                            as category,
    cast(s.median_price_gbp as double)                       as median_price_gbp,
    cast(u.unit_cost_gbp as double)                          as unit_cost_gbp,
    s.first_sold_date,
    s.last_sold_date,
    cast(s.units_sold as bigint)                             as units_sold,
    cast(s.revenue_gbp as double)                            as revenue_gbp,
    case when a.cum_share <= 0.80 then 'A' when a.cum_share <= 0.95 then 'B' else 'C' end as abc_class,
    case when cv.months_active < 6 then 'Z' when cv.cv < 0.5 then 'X' when cv.cv < 1.0 then 'Y' else 'Z' end as xyz_class
from sales s
left join descr d using (stock_code)
left join cat_rule c using (stock_code)
left join {{ ref('stg_sim_unit_costs') }} u using (stock_code)
left join abc a using (stock_code)
left join cv using (stock_code)
