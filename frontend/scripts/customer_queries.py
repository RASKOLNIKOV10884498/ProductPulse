"""Anonymous cohort evidence and illustrative synthetic customer journeys."""

BASE = '''
with customer_orders as (
 select c.customer_id, c.registered_at, extract(year from c.registered_at) as registration_year,
  coalesce(c.acquisition_source,'Unknown') as acquisition_source,
  c.registered_at <= timestamp_sub(@asof, interval 90 day) as mature_90,
  countif(o.clean_status='complete' and o.delivered_at<=@asof) as completed_anytime,
  countif(o.created_at < c.registered_at and o.created_at<=@asof) as pre_registration_orders,
  countif(o.created_at >= c.registered_at and o.created_at<=@asof) as post_registration_orders,
  countif(o.created_at >= c.registered_at and o.created_at < timestamp_add(c.registered_at,interval 90 day) and o.created_at<=@asof) as orders_within_90,
  countif(o.created_at >= c.registered_at and o.clean_status='complete' and o.delivered_at>=o.created_at and o.delivered_at < timestamp_add(c.registered_at,interval 90 day) and o.delivered_at<=@asof) as completed_within_90,
  countif(o.created_at >= c.registered_at and o.created_at<=@asof and o.clean_status='returned' and o.returned_at<=@asof) as returned_orders,
  array_agg(if(o.created_at>=c.registered_at and o.clean_status='complete' and o.delivered_at>=o.created_at and o.delivered_at<timestamp_add(c.registered_at,interval 90 day) and o.delivered_at<=@asof,
    struct(o.order_id as order_id,o.created_at as order_at,o.delivered_at as delivered_at,o.returned_at as returned_at,o.clean_status as status),null) ignore nulls order by o.created_at,o.order_id limit 1)[safe_offset(0)] as completed_example,
  array_agg(if(o.created_at>=c.registered_at and o.created_at<=@asof and o.clean_status='returned' and o.returned_at<=@asof,
    struct(o.order_id as order_id,o.created_at as order_at,o.delivered_at as delivered_at,o.returned_at as returned_at,o.clean_status as status),null) ignore nulls order by o.created_at,o.order_id limit 1)[safe_offset(0)] as returned_example
 from `productpulse-model.productpulse_clean.dim_customers` c
 left join `productpulse-model.productpulse_clean.stg_orders` o on c.customer_id=o.user_id
 where c.registered_at>=timestamp('2024-01-01') and c.registered_at<=@asof
 group by c.customer_id,c.registered_at,registration_year,acquisition_source
)
'''

QUERIES = {
 'customer_cohort_evidence': BASE + '''
 select registration_year,acquisition_source,count(*) as registered_customers,
  countif(completed_anytime>0) as completed_anytime_customers,
  countif(mature_90) as mature_customers,
  countif(mature_90 and orders_within_90>0) as ordered_90_customers,
  countif(mature_90 and completed_within_90>0) as completed_90_customers,
  countif(pre_registration_orders>0) as customers_with_pre_registration_orders
 from customer_orders group by 1,2 order by 1,registered_customers desc,acquisition_source
 ''',
 'customer_journey_examples': BASE + '''
 , candidates as (
 select *, 'completed_90' as example_type, completed_example as example_order from customer_orders
 where mature_90 and completed_within_90>0 and pre_registration_orders=0
 union all
 select *, 'returned_no_completed' as example_type, returned_example as example_order from customer_orders
 where mature_90 and returned_orders>0 and completed_anytime=0 and pre_registration_orders=0
 union all
 select *, 'no_recorded_order' as example_type, completed_example as example_order from customer_orders
 where mature_90 and post_registration_orders=0 and pre_registration_orders=0
 ), chosen as (
 select * from candidates
 qualify row_number() over(partition by registration_year,example_type order by registered_at,customer_id)=1
 )
 select registration_year,example_type,date(registered_at) as registration_date,acquisition_source,
  post_registration_orders,completed_anytime,returned_orders,
  example_order.order_id as order_id,date(example_order.order_at) as order_date,
  date(example_order.delivered_at) as delivered_date,date(example_order.returned_at) as returned_date,
  example_order.status as recorded_order_status
 from chosen order by registration_year,example_type
 '''
}

QUERIES['customer_example_items'] = '''
with chosen_examples as (
''' + QUERIES['customer_journey_examples'] + '''
)
select e.registration_year,e.example_type,i.order_id,i.order_item_id,p.product_name,i.category,
 i.recorded_item_status,round(i.sale_price,2) as item_value
from chosen_examples e
join `productpulse-model.productpulse_clean.fct_order_items` i on e.order_id=i.order_id
left join `productpulse-model.productpulse_clean.dim_products` p using(product_id)
qualify row_number() over(partition by e.registration_year,e.example_type order by i.order_item_id)<=10
order by e.registration_year,e.example_type,i.order_item_id
'''
