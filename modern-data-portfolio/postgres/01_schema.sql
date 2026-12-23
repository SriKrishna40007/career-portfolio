-- PostgreSQL operational layer: reporting views + stored procedures used alongside the dbt marts.
create schema if not exists ops;

create table if not exists ops.order_load_audit (
    load_id      bigserial primary key,
    loaded_at    timestamptz not null default now(),
    rows_in      integer not null,
    rows_upserted integer not null,
    rows_rejected integer not null
);

create table if not exists ops.orders (
    order_id    integer primary key,
    customer_id integer not null,
    product_id  integer not null,
    order_ts    timestamp not null,
    quantity    integer not null check (quantity > 0),
    status      text not null check (status in ('completed','refunded','cancelled')),
    updated_at  timestamptz not null default now()
);

create table if not exists ops.orders_staging (like ops.orders including defaults);
