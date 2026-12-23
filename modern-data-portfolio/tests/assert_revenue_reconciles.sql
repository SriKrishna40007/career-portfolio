-- Reconciliation: mart total must equal fact total (to the cent).
with a as (select round(sum(net_revenue), 2) as v from {{ ref('mart_monthly_category_sales') }}),
     b as (select round(sum(net_amount), 2) as v from {{ ref('fct_sales') }})
select * from a, b where a.v <> b.v
