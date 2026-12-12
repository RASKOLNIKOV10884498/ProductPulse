select registration_month from {{ ref('mart_customer_cohorts') }}
where customers_with_completed_order_as_of_query > registered_customers
   or share_with_completed_order_as_of_query < 0 or share_with_completed_order_as_of_query > 1
