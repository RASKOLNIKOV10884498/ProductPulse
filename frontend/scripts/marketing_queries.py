"""Website-session aggregates and synthetic examples, without session identifiers."""

BASE = '''
with sessions as (
 select extract(year from created_at) as event_year,session_id,
  min(if(clean_event_type='product',created_at,null)) as product_at,
  min(if(clean_event_type='cart',created_at,null)) as cart_at,
  min(if(clean_event_type='purchase',created_at,null)) as purchase_at,
  count(*) as event_count,countif(flag_unidentified_user) as unidentified_events,
  array_agg(if(clean_event_type='product',struct(coalesce(clean_traffic_source,'Unknown') as source),null)
    ignore nulls order by created_at,id limit 1)[safe_offset(0)].source as product_source
 from `productpulse-model.productpulse_clean.stg_events`
 where created_at>=timestamp('2024-01-01') and created_at<=@asof
 group by 1,2
)
'''

QUERIES = {
 'marketing_events': '''
 select date_trunc(date(created_at),month) as event_month,clean_event_type as event_type,
  count(*) as event_count,countif(flag_unidentified_user) as unidentified_events
 from `productpulse-model.productpulse_clean.stg_events`
 where created_at>=timestamp('2024-01-01') and created_at<=@asof
 group by 1,2 order by 1,2
 ''',
 'marketing_session_summary': BASE + '''
 select event_year,countif(product_at is not null) as product_sessions,
  countif(product_at is not null and cart_at>=product_at) as product_cart_sessions,
  countif(product_at is not null and cart_at>=product_at and purchase_at>=cart_at) as product_cart_purchase_sessions,
  countif(session_id is null) as null_session_groups,
  sum(event_count) as event_count,sum(unidentified_events) as unidentified_events
 from sessions group by 1 order by 1
 ''',
 'marketing_product_sources': BASE + '''
 select event_year,coalesce(product_source,'Unknown') as product_source,
  count(*) as product_sessions,countif(cart_at>=product_at) as product_cart_sessions,
  countif(cart_at>=product_at and purchase_at>=cart_at) as product_cart_purchase_sessions
 from sessions where product_at is not null group by 1,2 order by event_year,product_sessions desc,product_source
 ''',
 'marketing_path_examples': BASE + '''
 , candidates as (
 select *, 'product_only' as example_type from sessions
 where session_id is not null and product_at is not null and cart_at is null and purchase_at is null
 union all
 select *, 'product_cart' as example_type from sessions
 where session_id is not null and product_at is not null and cart_at>=product_at and purchase_at is null
 union all
 select *, 'full_path' as example_type from sessions
 where session_id is not null and product_at is not null and cart_at>=product_at and purchase_at>=cart_at
 ), chosen as (
 select * from candidates
 qualify row_number() over(partition by event_year,example_type order by product_at,session_id)=1
 )
 select event_year,example_type,coalesce(product_source,'Unknown') as product_source,
  product_at,cart_at,purchase_at,event_count,unidentified_events
 from chosen order by event_year,example_type
 '''
}
