"""Order-level fulfillment metrics and synthetic examples, without customer data."""

BASE = '''
with orders as (
 select order_id,created_at,shipped_at,delivered_at,returned_at,clean_status,
  extract(year from created_at) as order_year,
  (clean_status='complete' and delivered_at<=@asof) as completed,
  (clean_status='returned' and returned_at<=@asof) as returned,
  (clean_status in ('processing','shipped')) as open_status,
  (clean_status='complete' and delivered_at<=@asof and shipped_at is not null and shipped_at>=created_at and delivered_at>=shipped_at) as valid_delivery
 from `productpulse-model.productpulse_clean.stg_orders`
 where created_at>=timestamp('2024-01-01') and created_at<=@asof
)
'''

EXAMPLES = BASE + '''
, candidates as (
 select *, clean_status as example_type from orders where clean_status in ('processing','shipped')
 union all
 select *, 'complete' as example_type from orders where valid_delivery
), chosen as (
 select * from candidates
 qualify row_number() over(partition by order_year,example_type
  order by if(example_type='shipped' and delivered_at<=@asof,0,1),created_at,order_id)=1
)
select order_year,example_type,order_id,clean_status as status,date(created_at) as order_date,
 date(shipped_at) as shipped_date,date(delivered_at) as delivered_date,date(returned_at) as returned_date,
 timestamp_diff(@asof,created_at,day) as age_days,
 (delivered_at<=@asof) as delivery_timestamp_by_snapshot,
 (shipped_at<=@asof) as shipment_timestamp_by_snapshot
from chosen
'''

QUERIES = {
 'operations_monthly': BASE + '''
 select date_trunc(date(created_at),month) as order_month,count(*) as orders_created,
  countif(completed) as completed_orders,countif(returned) as returned_orders,
  countif(clean_status='cancelled') as cancelled_orders,countif(open_status) as recorded_open_status_orders,
  countif(valid_delivery) as orders_with_valid_delivery_interval,
  round(avg(if(valid_delivery,timestamp_diff(delivered_at,created_at,minute)/1440.0,null)),2) as mean_order_to_delivery_days
 from orders group by 1 order by 1
 ''',
 'operations_cohort': BASE + '''
 select order_year,count(*) as orders_created,countif(completed) as completed_orders,
  countif(clean_status='processing') as processing_orders,countif(clean_status='shipped') as shipped_orders,
  countif(open_status and created_at<=timestamp_sub(@asof,interval 30 day)) as open_30_days,
  countif(open_status and created_at<=timestamp_sub(@asof,interval 90 day)) as open_90_days,
  countif(open_status and delivered_at<=@asof) as open_with_delivery_date,
  countif(clean_status='shipped' and shipped_at is null) as shipped_missing_timestamp,
  countif(valid_delivery) as valid_delivery_orders,
  approx_quantiles(if(valid_delivery,timestamp_diff(delivered_at,created_at,minute)/1440.0,null),100)[offset(50)] as median_delivery_days,
  approx_quantiles(if(valid_delivery,timestamp_diff(delivered_at,created_at,minute)/1440.0,null),100)[offset(90)] as p90_delivery_days
 from orders group by 1 order by 1
 ''',
 'operations_order_examples': EXAMPLES + ' order by order_year,example_type',
 'operations_example_items': '''
with examples as (
''' + EXAMPLES + '''
)
select e.order_year,e.example_type,i.order_id,i.order_item_id,p.product_name,i.category,i.recorded_item_status
from examples e join `productpulse-model.productpulse_clean.fct_order_items` i on e.order_id=i.order_id
left join `productpulse-model.productpulse_clean.dim_products` p using(product_id)
qualify row_number() over(partition by e.order_year,e.example_type order by i.order_item_id)<=8
order by e.order_year,e.example_type,i.order_item_id
 '''
}
