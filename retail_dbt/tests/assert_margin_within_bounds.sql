-- order-level gross margin % between -100% and +100%
select * from {{ ref('fct_orders') }}
where revenue_gbp > 0 and (gross_margin_gbp / revenue_gbp < -1 or gross_margin_gbp / revenue_gbp > 1)
