-- Run after 01-03: proves the upsert is idempotent and rejects bad rows.
insert into ops.orders_staging values (1, 1, 1, '2025-01-01 10:00', 2, 'completed', now()),
                                      (2, 1, 2, '2025-01-02 10:00', 0, 'completed', now());
call ops.sp_upsert_orders();
insert into ops.orders_staging values (1, 1, 1, '2025-01-01 10:00', 2, 'completed', now());
call ops.sp_upsert_orders();
select rows_in, rows_upserted, rows_rejected from ops.order_load_audit order by load_id;
-- expected: (2,1,1) then (1,0,0)
