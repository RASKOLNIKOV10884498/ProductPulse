"""Jeans-return evidence for the dashboard; no customer identifiers are exported."""

BASE = '''
with cohort as (
 select i.*, extract(year from i.order_created_at) as order_year,
  i.is_returned_as_of_query as returned,
  i.is_completed_as_of_query as completed
 from `productpulse-model.productpulse_clean.fct_order_items` i
 where i.order_created_at >= timestamp('2024-01-01') and i.order_created_at <= @asof and i.category = 'Jeans'
)
'''

QUERIES = {
 'jeans_summary': BASE + '''
 select order_year, count(*) as all_items, countif(returned) as returned_items,
  countif(completed) as completed_items, count(distinct if(returned,order_id,null)) as returned_orders,
  round(sum(if(returned,sale_price,0)),2) as returned_value,
  countif(returned and sale_price is null) as returned_missing_price,
  countif(returned and returned_at >= delivered_at) as valid_intervals,
  countif(returned and returned_at >= delivered_at and returned_at < timestamp_add(delivered_at, interval 8 day)) as under_eight_days
 from cohort group by 1 order by 1
 ''',
 'jeans_brands': BASE + '''
 select order_year, coalesce(brand,'Unknown') as brand,
  countif(returned) as returned_items, countif(completed) as completed_items
 from cohort group by 1,2 having countif(returned or completed) >= 25
 qualify row_number() over(partition by order_year order by returned_items desc,brand) <= 8
 order by order_year,returned_items desc,brand
 ''',
 'jeans_order_examples': BASE + '''
 , one_per_order as (
  select order_year,order_id,order_created_at,order_item_id
  from cohort where returned
  qualify row_number() over(partition by order_year,order_id order by order_item_id)=1
 ), examples as (
  select order_year,order_id from one_per_order
  qualify row_number() over(partition by order_year order by order_created_at,order_item_id) <= 7
 )
 select e.order_year, i.order_id, i.order_item_id, p.product_name, i.category, i.brand,
  i.recorded_item_status, i.recorded_order_status, date(i.order_created_at) as order_date,
  date(s.shipped_at) as shipped_date, date(i.delivered_at) as delivered_date,
  date(i.returned_at) as returned_date, round(i.sale_price,2) as item_value,
  i.flag_item_created_before_order, i.flag_status_mismatch
 from examples e
 join `productpulse-model.productpulse_clean.fct_order_items` i on i.order_id=e.order_id
 left join `productpulse-model.productpulse_clean.dim_products` p using(product_id)
 left join `productpulse-model.productpulse_clean.stg_order_items` s on i.order_item_id=s.id
 order by e.order_year,i.order_created_at,i.order_id,i.order_item_id
 '''
}
