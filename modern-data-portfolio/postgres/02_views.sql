-- Views consumed by Power BI (DirectQuery) and by support analysts.
create or replace view ops.v_daily_sales as
select cast(o.order_ts as date) as sales_date,
       count(*) filter (where o.status = 'completed') as completed_orders,
       count(*) filter (where o.status <> 'completed') as non_completed_orders
from ops.orders o
group by 1;

create or replace view ops.v_customer_last_order as
select distinct on (customer_id) customer_id, order_id, order_ts, status
from ops.orders
order by customer_id, order_ts desc;
