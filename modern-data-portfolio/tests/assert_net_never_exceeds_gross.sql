select * from {{ ref('fct_sales') }} where net_amount > gross_amount or quantity <= 0
