select order_month from {{ ref('mart_fulfillment_monthly') }}
where completed_orders > orders_created or orders_with_valid_delivery_interval > completed_orders
   or mean_order_to_delivery_days < 0
