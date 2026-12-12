select
  *,
  nullif(lower(trim(status)), '') as clean_status,
  coalesce(created_at > current_timestamp(), false) as flag_future_order,
  coalesce(shipped_at > current_timestamp(), false) as flag_future_shipment,
  coalesce(delivered_at > current_timestamp(), false) as flag_future_delivery,
  coalesce(returned_at > current_timestamp(), false) as flag_future_return,
  coalesce(shipped_at < created_at, false) as flag_shipped_before_order,
  coalesce(delivered_at < shipped_at, false) as flag_delivered_before_shipment,
  coalesce(lower(trim(status)) = 'complete' and delivered_at <= current_timestamp(), false) as is_completed_as_of_query
from {{ source('thelook', 'orders') }}
