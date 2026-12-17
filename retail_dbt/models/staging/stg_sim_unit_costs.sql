select
    upper(stock_code)                    as stock_code,
    cast(median_price_gbp as double)     as median_price_gbp,
    cast(anchor_price_gbp as double)     as anchor_price_gbp,
    cast(cost_ratio as double)           as cost_ratio,
    cast(unit_cost_gbp as double)        as unit_cost_gbp
from {{ source('sim_ops', 'sim_unit_costs') }}
