select category from {{ ref('mart_inventory_category') }}
where potential_unsold_units > inventory_records_created_as_of_query
   or potential_unsold_units_180_days_or_older > potential_unsold_units
