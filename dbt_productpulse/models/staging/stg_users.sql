select
  *,
  nullif(trim(traffic_source), '') as clean_traffic_source,
  coalesce(created_at > current_timestamp(), false) as flag_future_registration
from {{ source('thelook', 'users') }}
