select
    cast(d as date)                                      as date_day,
    cast(year(d) as integer)                             as year_num,
    cast(quarter(d) as integer)                          as quarter_num,
    cast(date_trunc('month', d) as date)                 as month_start,
    cast(month(d) as integer)                            as month_num,
    cast(date_trunc('week', d) as date)                  as week_start,
    dayname(d)                                           as day_name,
    isodow(d) in (6, 7)                                  as is_weekend,
    (month(d) * 100 + day(d)) between 1020 and 1220      as is_peak_season
from generate_series(date '2009-12-01', date '2011-12-31', interval 1 day) t(d)
