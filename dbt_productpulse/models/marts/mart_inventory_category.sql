select
  coalesce(nullif(trim(i.product_category), ''), 'Unknown') as category,
  i.product_distribution_center_id as distribution_center_id,
  d.clean_name as distribution_center_name,
  count(*) as inventory_records_created_as_of_query,
  countif(i.appears_unsold_as_of_query) as potential_unsold_units,
  countif(i.appears_unsold_as_of_query and timestamp_diff(current_timestamp(), i.created_at, day) >= 180) as potential_unsold_units_180_days_or_older,
  countif(i.flag_future_sale) as records_with_future_sale_date
from {{ ref('stg_inventory_items') }} i
left join {{ ref('stg_distribution_centers') }} d on i.product_distribution_center_id = d.id
where i.created_at is not null and i.created_at <= current_timestamp()
group by 1, 2, 3
