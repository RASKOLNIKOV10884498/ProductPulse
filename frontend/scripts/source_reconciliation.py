"""Independent checks against raw BigQuery tables at the frozen source cutoff."""

QUERIES = {
 'orders_and_items': '''
 with orders as (
  select order_id as id,created_at,lower(trim(status)) as status,delivered_at
  from `bigquery-public-data.thelook_ecommerce.orders` for system_time as of @asof
  where created_at>=timestamp('2024-01-01') and created_at<=@asof
 ), order_totals as (
  select extract(year from created_at) as order_year,count(*) as orders_created,
   countif(status='complete' and delivered_at<=@asof) as completed_orders
  from orders group by 1
 ), item_totals as (
  select extract(year from o.created_at) as order_year,
   countif(lower(trim(i.status))='complete' and o.status='complete' and i.delivered_at<=@asof and o.delivered_at<=@asof) as completed_items,
   countif(lower(trim(i.status))='returned' and i.returned_at<=@asof) as returned_items,
   round(sum(if(lower(trim(i.status))='complete' and o.status='complete' and i.delivered_at<=@asof and o.delivered_at<=@asof,i.sale_price,0)),2) as completed_value
  from `bigquery-public-data.thelook_ecommerce.order_items` as i for system_time as of @asof
  join orders o on i.order_id=o.id group by 1
 )
 select o.order_year,o.orders_created,o.completed_orders,i.completed_items,i.returned_items,i.completed_value
 from order_totals o left join item_totals i using(order_year) order by order_year
 ''',
 'customers': '''
 with completed_users as (
  select distinct user_id from `bigquery-public-data.thelook_ecommerce.orders` for system_time as of @asof
  where lower(trim(status))='complete' and delivered_at<=@asof
 )
 select extract(year from u.created_at) as registration_year,count(*) as registered_customers,
  countif(c.user_id is not null) as customers_with_completed_order
 from `bigquery-public-data.thelook_ecommerce.users` as u for system_time as of @asof
 left join completed_users c on u.id=c.user_id
 where u.created_at>=timestamp('2024-01-01') and u.created_at<=@asof
 group by 1 order by 1
 ''',
 'inventory': '''
 select count(*) as inventory_records,countif(sold_at is null or sold_at>@asof) as potential_unsold_units,
  countif((sold_at is null or sold_at>@asof) and timestamp_diff(@asof,created_at,day)>=180) as aged_180_units
 from `bigquery-public-data.thelook_ecommerce.inventory_items` for system_time as of @asof
 where created_at is not null and created_at<=@asof
 ''',
 'events': '''
 select extract(year from created_at) as event_year,count(*) as event_count,countif(user_id is null) as unidentified_events
 from `bigquery-public-data.thelook_ecommerce.events` for system_time as of @asof
 where created_at>=timestamp('2024-01-01') and created_at<=@asof group by 1 order by 1
 ''',
 'source_totals': '''
 select
  (select count(*) from `bigquery-public-data.thelook_ecommerce.orders` for system_time as of @asof) as total_orders,
  (select count(*) from `bigquery-public-data.thelook_ecommerce.order_items` for system_time as of @asof) as total_items,
  (select count(*) from `bigquery-public-data.thelook_ecommerce.events` for system_time as of @asof) as total_events
 '''
}
