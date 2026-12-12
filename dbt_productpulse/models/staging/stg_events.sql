select
  *,
  nullif(lower(trim(event_type)), '') as clean_event_type,
  nullif(trim(traffic_source), '') as clean_traffic_source,
  user_id is null as flag_unidentified_user,
  coalesce(created_at > current_timestamp(), false) as flag_future_event
from {{ source('thelook', 'events') }}
