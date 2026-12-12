select
  date_trunc(date(order_created_at), month) as order_month,
  category,
  countif(is_completed_as_of_query) as completed_item_count,
  count(distinct if(is_completed_as_of_query, order_id, null)) as completed_order_count,
  countif(is_completed_as_of_query and sale_price is null) as completed_items_missing_price,
  countif(is_completed_as_of_query and inventory_unit_cost is null) as completed_items_missing_cost,
  round(sum(if(is_completed_as_of_query, sale_price, 0)), 2) as completed_item_sales_value,
  round(sum(if(is_completed_as_of_query, sale_price - inventory_unit_cost, 0)), 2) as estimated_product_margin_before_other_costs,
  countif(is_returned_as_of_query) as returned_item_count,
  safe_divide(countif(is_returned_as_of_query), countif(is_returned_as_of_query or is_completed_as_of_query)) as returned_share_of_settled_items
from {{ ref('fct_order_items') }}
where order_created_at is not null and order_created_at <= current_timestamp()
group by 1, 2
