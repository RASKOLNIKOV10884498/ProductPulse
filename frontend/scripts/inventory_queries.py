"""Synthetic inventory evidence and item examples; no customer identifiers."""

BASE = '''
with records as (
 select i.id as inventory_item_id,i.product_id,i.product_name,i.product_brand,
  coalesce(nullif(trim(i.product_category),''),'Unknown') as category,
  i.product_distribution_center_id as distribution_center_id,d.clean_name as distribution_center_name,
  i.created_at,i.sold_at,i.cost,
  (i.sold_at is null or i.sold_at>@asof) as potential_unsold,
  timestamp_diff(@asof,i.created_at,day) as age_days
 from `productpulse-model.productpulse_clean.stg_inventory_items` i
 left join `productpulse-model.productpulse_clean.stg_distribution_centers` d on i.product_distribution_center_id=d.id
 where i.created_at is not null and i.created_at<=@asof
)
'''

QUERIES = {
 'inventory_evidence_summary': BASE + '''
 select count(*) as inventory_records,countif(potential_unsold) as potential_unsold_units,
  countif(potential_unsold and age_days<90) as unsold_under_90,
  countif(potential_unsold and age_days>=90 and age_days<180) as unsold_90_to_179,
  countif(potential_unsold and age_days>=180) as aged_180_units,
  countif(potential_unsold and sold_at>@asof) as unsold_with_future_sale,
  countif(potential_unsold and cost is null) as unsold_missing_cost,
  countif(potential_unsold and cost<0) as unsold_negative_cost,
  round(sum(if(potential_unsold,cost,0)),2) as unsold_recorded_cost
 from records
 ''',
 'inventory_evidence_categories': BASE + '''
 select category,count(*) as inventory_records,countif(potential_unsold) as potential_unsold_units,
  countif(potential_unsold and age_days>=180) as aged_180_units
 from records group by 1 order by potential_unsold_units desc,category
 ''',
 'inventory_evidence_centers': BASE + '''
 select distribution_center_id,distribution_center_name,count(*) as inventory_records,
  countif(potential_unsold) as potential_unsold_units,countif(potential_unsold and age_days>=180) as aged_180_units
 from records group by 1,2 order by aged_180_units desc,distribution_center_id
 ''',
 'inventory_evidence_pairs': BASE + '''
 select category,distribution_center_id,distribution_center_name,countif(potential_unsold) as potential_unsold_units,
  countif(potential_unsold and age_days>=180) as aged_180_units
 from records group by 1,2,3 having potential_unsold_units>0
 order by aged_180_units desc,category,distribution_center_id limit 10
 ''',
 'inventory_item_examples': BASE + '''
 , candidates as (
 select *, 'old_unsold' as example_type from records where potential_unsold and age_days>=180
 union all
 select *, 'recent_unsold' as example_type from records where potential_unsold and age_days<90
 union all
 select *, 'recorded_sale' as example_type from records where sold_at is not null and sold_at<=@asof and sold_at>=created_at
 ), chosen as (
 select * from candidates
 qualify row_number() over(partition by example_type order by
  if(example_type='old_unsold',created_at,null) asc,
  if(example_type!='old_unsold',created_at,null) desc,inventory_item_id)=1
 )
 select example_type,inventory_item_id,product_id,product_name,product_brand,category,
  distribution_center_id,distribution_center_name,date(created_at) as created_date,
  date(sold_at) as recorded_sale_date,age_days,cost,
  potential_unsold,(sold_at>@asof) as future_sale_date
 from chosen order by example_type
 '''
}
