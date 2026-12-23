select
    cast(customer_id as integer)            as customer_id,
    trim(full_name)                         as full_name,
    nullif(lower(trim(email)), '')          as email,
    upper(state)                            as state,
    cast(signup_date as date)               as signup_date
from {{ ref('raw_customers') }}
