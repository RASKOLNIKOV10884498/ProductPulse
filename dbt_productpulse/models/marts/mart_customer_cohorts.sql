with order_counts as (
  select user_id, countif(is_completed_as_of_query) as completed_orders
  from {{ ref('stg_orders') }}
  group by 1
)
select
  date_trunc(date(c.registered_at), month) as registration_month,
  c.acquisition_source,
  count(*) as registered_customers,
  countif(coalesce(o.completed_orders, 0) > 0) as customers_with_completed_order_as_of_query,
  safe_divide(countif(coalesce(o.completed_orders, 0) > 0), count(*)) as share_with_completed_order_as_of_query
from {{ ref('dim_customers') }} c
left join order_counts o on c.customer_id = o.user_id
where c.registered_at is not null and c.registered_at <= current_timestamp()
group by 1, 2
