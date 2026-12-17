{# Sales lines (no returns) with SIMULATED unit cost and margin. Revenue is REAL; cost and margin are SIMULATED. #}
select
    l.line_id, l.invoice_no, l.stock_code, l.quantity, l.invoice_ts, l.invoice_date,
    l.unit_price_gbp, l.line_amount_gbp as revenue_gbp,
    l.customer_id, l.country,
    e.unit_cost_gbp,
    round(l.quantity * e.unit_cost_gbp, 4)                         as cost_gbp,
    round(l.line_amount_gbp - l.quantity * e.unit_cost_gbp, 4)     as gross_margin_gbp
from {{ ref('stg_uci_lines') }} l
left join {{ ref('stg_sim_unit_costs') }} c using (stock_code)
-- effective SIMULATED unit cost: the simulated product cost, but never more than
-- {{ var('max_cost_share_of_price') }} of the price actually charged on the line (the real file has
-- bulk and odd-priced lines sold far below normal price; the simulation assumes none was sold at a loss)
cross join lateral (select least(c.unit_cost_gbp, {{ var('max_cost_share_of_price') }} * l.unit_price_gbp) as unit_cost_gbp) e
where not l.is_return
