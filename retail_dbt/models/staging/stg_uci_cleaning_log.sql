{# How many lines each cleaning rule removed (published in the Governance / Method pages). #}
select
    coalesce(drop_reason, 'kept') as outcome,
    count(*)                      as lines,
    round(100.0 * count(*) / sum(count(*)) over (), 3) as pct_of_raw_lines
from {{ ref('stg_uci_lines_classified') }}
group by 1
