select
    upper(stock_code)                    as stock_code,
    cast(stock_date as date)             as stock_date,
    demand_units, unmet_units, on_hand_units, on_order_units, reorder_point, order_up_to
from {{ source('sim_ops', 'sim_inventory_daily') }}
