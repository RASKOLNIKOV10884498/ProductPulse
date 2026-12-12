select
  p.id as product_id,
  p.name as product_name,
  p.sku,
  p.clean_category as category,
  p.clean_brand as brand,
  p.department as product_department,
  p.cost as listed_product_cost,
  p.retail_price,
  p.distribution_center_id,
  d.clean_name as distribution_center_name
from {{ ref('stg_products') }} p
left join {{ ref('stg_distribution_centers') }} d on p.distribution_center_id = d.id
