select * from {{ ref('fct_returns') }} where return_invoice_no not like 'C%' or returned_units <= 0
