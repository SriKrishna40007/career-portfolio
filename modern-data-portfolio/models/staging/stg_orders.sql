-- Late-arriving duplicates: keep the most recently loaded version of each order.
with ranked as (
    select *,
        row_number() over (partition by order_id order by cast(loaded_at as timestamp) desc) as rn
    from {{ ref('raw_orders') }}
)
select
    cast(order_id as integer)       as order_id,
    cast(customer_id as integer)    as customer_id,
    cast(product_id as integer)     as product_id,
    cast(order_ts as timestamp)     as order_ts,
    cast(quantity as integer)       as quantity,
    lower(status)                   as status
from ranked
where rn = 1
