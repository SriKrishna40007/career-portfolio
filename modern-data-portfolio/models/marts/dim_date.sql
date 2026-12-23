{% set bounds %}(select cast(min(order_ts) as date) from {{ ref('stg_orders') }}){% endset %}
{% set upper %}(select cast(max(order_ts) as date) from {{ ref('stg_orders') }}){% endset %}
with days as (
    {{ date_spine(bounds, upper) }}
)
select
    {{ date_key('date_day') }}       as date_key,
    date_day,
    extract(year from date_day)    as year,
    extract(quarter from date_day) as quarter,
    extract(month from date_day)   as month,
    {{ month_name('date_day') }}    as month_name,
    extract(isodow from date_day) in (6, 7) as is_weekend
from days
