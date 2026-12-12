select
  date_trunc(date(created_at), month) as order_month,
  count(*) as orders_created,
  countif(is_completed_as_of_query) as completed_orders,
  countif(clean_status = 'returned' and returned_at <= current_timestamp()) as returned_orders,
  countif(clean_status = 'cancelled') as cancelled_orders,
  countif(clean_status in ('shipped', 'processing')) as recorded_open_status_orders,
  countif(flag_future_shipment or flag_future_delivery or flag_future_return) as orders_with_future_lifecycle_dates,
  countif(is_completed_as_of_query and shipped_at is not null and shipped_at >= created_at and delivered_at >= shipped_at) as orders_with_valid_delivery_interval,
  round(avg(if(is_completed_as_of_query and shipped_at is not null and shipped_at >= created_at and delivered_at >= shipped_at,
    timestamp_diff(delivered_at, created_at, minute) / 1440.0, null)), 2) as mean_order_to_delivery_days
from {{ ref('stg_orders') }}
where created_at is not null and created_at <= current_timestamp()
group by 1
