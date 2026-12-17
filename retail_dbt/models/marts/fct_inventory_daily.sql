{# SIMULATED stock by product and day, within each product's active window. #}
select
    stock_code,
    stock_date,
    cast(on_hand_units as bigint)            as on_hand_units,
    cast(demand_units as bigint)             as demand_units,
    cast(unmet_units as bigint)              as unmet_units,
    cast(unmet_units > 0 as integer)         as is_stockout,
    cast(avg(demand_units) over (
        partition by stock_code order by stock_date rows between 27 preceding and current row
    ) as double)                             as avg_daily_demand_28d
from {{ ref('stg_sim_inventory_daily') }}
