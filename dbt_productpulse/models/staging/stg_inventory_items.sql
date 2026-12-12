select
  *,
  nullif(trim(product_category), '') as clean_product_category,
  coalesce(created_at > current_timestamp(), false) as flag_future_inventory_creation,
  coalesce(sold_at > current_timestamp(), false) as flag_future_sale,
  coalesce(sold_at < created_at, false) as flag_sale_before_inventory_creation,
  coalesce(created_at <= current_timestamp() and (sold_at is null or sold_at > current_timestamp()), false) as appears_unsold_as_of_query
from {{ source('thelook', 'inventory_items') }}
