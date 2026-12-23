select customer_id, full_name, email, state, signup_date,
       email is not null as has_email
from {{ ref('stg_customers') }}
