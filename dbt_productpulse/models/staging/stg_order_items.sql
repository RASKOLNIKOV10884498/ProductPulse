select
  i.*,
  nullif(lower(trim(i.status)), '') as clean_status,
  coalesce(i.created_at < o.created_at, false) as flag_item_created_before_order,
  coalesce(i.shipped_at > current_timestamp(), false) as flag_future_shipment,
  coalesce(i.delivered_at > current_timestamp(), false) as flag_future_delivery,
  coalesce(i.returned_at > current_timestamp(), false) as flag_future_return,
  coalesce(i.sale_price < 0, false) as flag_negative_sale_price,
  coalesce(lower(trim(i.status)) = 'complete' and i.delivered_at <= current_timestamp(), false) as is_completed_as_of_query
from {{ source('thelook', 'order_items') }} i
left join {{ ref('stg_orders') }} o on i.order_id = o.order_id
