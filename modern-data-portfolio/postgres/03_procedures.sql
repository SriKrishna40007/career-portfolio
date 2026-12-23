-- Idempotent upsert from staging with validation and an audit row.
create or replace procedure ops.sp_upsert_orders()
language plpgsql
as $$
declare
    v_in integer; v_bad integer; v_ok integer;
begin
    select count(*) into v_in from ops.orders_staging;

    -- reject rows that break business rules instead of failing the whole load
    select count(*) into v_bad from ops.orders_staging
    where quantity <= 0 or status not in ('completed','refunded','cancelled');

    insert into ops.orders as t (order_id, customer_id, product_id, order_ts, quantity, status, updated_at)
    select order_id, customer_id, product_id, order_ts, quantity, status, now()
    from ops.orders_staging
    where quantity > 0 and status in ('completed','refunded','cancelled')
    on conflict (order_id) do update
       set customer_id = excluded.customer_id,
           product_id  = excluded.product_id,
           order_ts    = excluded.order_ts,
           quantity    = excluded.quantity,
           status      = excluded.status,
           updated_at  = now()
     where (t.customer_id, t.product_id, t.order_ts, t.quantity, t.status)
           is distinct from (excluded.customer_id, excluded.product_id, excluded.order_ts, excluded.quantity, excluded.status);
    get diagnostics v_ok = row_count;

    insert into ops.order_load_audit (rows_in, rows_upserted, rows_rejected) values (v_in, v_ok, v_bad);
    truncate ops.orders_staging;
end;
$$;

-- Reconciliation: compare ops.orders with the dbt fact table and return mismatches.
create or replace function ops.fn_reconcile_with_fact()
returns table (check_name text, ops_value numeric, fact_value numeric, ok boolean)
language sql stable
as $$
    select 'completed_orders',
           (select count(*) from ops.orders where status = 'completed')::numeric,
           (select count(*) from marts.fct_sales where status = 'completed')::numeric,
           (select count(*) from ops.orders where status = 'completed') = (select count(*) from marts.fct_sales where status = 'completed')
$$;
