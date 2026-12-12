select
  id as customer_id,
  created_at as registered_at,
  nullif(trim(country), '') as country,
  clean_traffic_source as acquisition_source,
  flag_future_registration
from {{ ref('stg_users') }}
