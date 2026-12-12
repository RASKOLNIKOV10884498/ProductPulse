"""Synthetic data-quality counts and examples; no customer or session identifiers."""

QUERIES = {
 'quality_evidence_orders': '''
 select count(*) as total_orders,countif(created_at>@asof) as future_order,
  countif(shipped_at>@asof) as future_shipment,countif(delivered_at>@asof) as future_delivery,
  countif(returned_at>@asof) as future_return,countif(shipped_at<created_at) as shipment_before_order,
  countif(delivered_at<shipped_at) as delivery_before_shipment
 from `productpulse-model.productpulse_clean.stg_orders`
 ''',
 'quality_evidence_items': '''
 select count(*) as total_items,countif(i.created_at<o.created_at) as item_before_order,
  countif(i.sale_price<0) as negative_prices,countif(i.order_id is null) as missing_order_id,
  countif(i.order_id is not null and o.order_id is null) as missing_order_record
 from `productpulse-model.productpulse_clean.stg_order_items` i
 left join `productpulse-model.productpulse_clean.stg_orders` o on i.order_id=o.order_id
 ''',
 'quality_evidence_events': '''
 select count(*) as total_events,countif(user_id is null) as unidentified_events,
  countif(created_at>@asof) as future_events,countif(created_at is null) as missing_event_time
 from `productpulse-model.productpulse_clean.stg_events`
 ''',
 'quality_item_examples': '''
 select i.id as order_item_id,i.order_id,i.product_id,p.product_name,i.clean_status as item_status,
  i.created_at as item_created_at,o.created_at as order_created_at,o.clean_status as order_status
 from `productpulse-model.productpulse_clean.stg_order_items` i
 join `productpulse-model.productpulse_clean.stg_orders` o on i.order_id=o.order_id
 left join `productpulse-model.productpulse_clean.dim_products` p on i.product_id=p.product_id
 where i.created_at<o.created_at and o.created_at>=timestamp('2025-01-01') and o.created_at<timestamp('2026-01-01')
 order by o.created_at,i.id limit 3
 ''',
 'quality_order_examples': '''
 select order_id,clean_status as order_status,created_at as order_created_at,
  shipped_at,delivered_at
 from `productpulse-model.productpulse_clean.stg_orders`
 where created_at<=@asof and delivered_at>@asof
 order by delivered_at,order_id limit 2
 ''',
 'quality_event_examples': '''
 with candidates as (
  select id as event_id,created_at,clean_event_type,user_id is null as unidentified,'anonymous' as example_type
  from `productpulse-model.productpulse_clean.stg_events`
  where created_at>=timestamp('2025-01-01') and created_at<timestamp('2026-01-01') and created_at<=@asof and user_id is null
  union all
  select id as event_id,created_at,clean_event_type,user_id is null as unidentified,'future' as example_type
  from `productpulse-model.productpulse_clean.stg_events` where created_at>@asof
 )
 select event_id,created_at,clean_event_type,unidentified,example_type from candidates
 qualify row_number() over(partition by example_type order by created_at,event_id)=1
 order by example_type
 '''
}
