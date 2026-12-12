select
  *,
  nullif(trim(category), '') as clean_category,
  nullif(trim(brand), '') as clean_brand,
  coalesce(cost < 0, false) as flag_negative_cost,
  coalesce(retail_price < 0, false) as flag_negative_retail_price
from {{ source('thelook', 'products') }}
