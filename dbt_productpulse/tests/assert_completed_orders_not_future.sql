select order_id
from {{ ref('stg_orders') }}
where is_completed_as_of_query
  and (clean_status != 'complete' or delivered_at is null or delivered_at > current_timestamp())
