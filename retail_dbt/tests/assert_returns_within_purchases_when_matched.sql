-- where a return is "matched", it cannot exceed the units bought earlier by that customer
select * from {{ ref('int_returns_matched') }}
where match_status = 'matched' and returned_units > available_before
