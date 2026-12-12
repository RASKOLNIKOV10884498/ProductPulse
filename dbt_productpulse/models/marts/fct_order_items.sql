select
  i.id as order_item_id,
  i.order_id,
  o.user_id as customer_id,
  i.product_id,
  i.inventory_item_id,
  p.category,
  p.brand,
  inv.product_distribution_center_id as distribution_center_id,
  o.created_at as order_created_at,
  i.created_at as order_item_created_at,
  i.clean_status as recorded_item_status,
  o.clean_status as recorded_order_status,
  i.sale_price,
  inv.cost as inventory_unit_cost,
  i.delivered_at,
  i.returned_at,
  i.flag_item_created_before_order,
  i.flag_future_delivery,
  i.flag_future_return,
  coalesce(i.is_completed_as_of_query and o.is_completed_as_of_query, false) as is_completed_as_of_query,
  coalesce(i.clean_status = 'returned' and i.returned_at <= current_timestamp(), false) as is_returned_as_of_query,
  coalesce(i.clean_status != o.clean_status, false) as flag_status_mismatch,
  coalesce(i.product_id != inv.product_id, false) as flag_inventory_product_mismatch
from {{ ref('stg_order_items') }} i
left join {{ ref('stg_orders') }} o on i.order_id = o.order_id
left join {{ ref('dim_products') }} p on i.product_id = p.product_id
left join {{ ref('stg_inventory_items') }} inv on i.inventory_item_id = inv.id
