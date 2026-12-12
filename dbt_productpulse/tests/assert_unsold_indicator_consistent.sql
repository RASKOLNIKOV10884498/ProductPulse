select id
from {{ ref('stg_inventory_items') }}
where appears_unsold_as_of_query
  and (created_at is null or created_at > current_timestamp() or (sold_at is not null and sold_at <= current_timestamp()))
