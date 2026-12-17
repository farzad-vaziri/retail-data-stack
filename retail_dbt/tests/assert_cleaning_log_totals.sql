-- every raw line is accounted for exactly once in the cleaning log
select 1 where (select sum(lines) from {{ ref('stg_uci_cleaning_log') }})
             <> (select count(*) from {{ source('uci_retail', 'online_retail_lines') }})
