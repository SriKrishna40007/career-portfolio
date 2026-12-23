select d.year, d.month, p.category,
       count(*)               as orders,
       sum(f.net_amount)      as net_revenue,
       sum(f.gross_amount - f.net_amount) as lost_revenue
from {{ ref('fct_sales') }} f
join {{ ref('dim_date') }} d using (date_key)
join {{ ref('dim_product') }} p using (product_id)
group by 1, 2, 3
