select id
from {{ ref('stg_order_items') }}
where is_completed_as_of_query
  and (clean_status != 'complete' or delivered_at is null or delivered_at > current_timestamp())
