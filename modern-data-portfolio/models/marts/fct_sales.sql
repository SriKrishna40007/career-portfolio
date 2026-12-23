select
    o.order_id,
    {{ date_key('o.order_ts') }} as date_key,
    o.customer_id,
    o.product_id,
    o.quantity,
    p.unit_price,
    o.quantity * p.unit_price                         as gross_amount,
    case when o.status = 'completed' then o.quantity * p.unit_price else 0 end as net_amount,
    o.status
from {{ ref('stg_orders') }} o
join {{ ref('stg_products') }} p using (product_id)
