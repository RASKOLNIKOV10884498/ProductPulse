import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const base=path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const snapshotPath=process.argv[2]?path.resolve(process.argv[2]):path.join(base,'data/dashboard-data.js');
const source=await fs.readFile(snapshotPath,'utf8');
const sandbox={window:{}};
vm.runInNewContext(source,sandbox,{timeout:1000});
const snapshot=sandbox.window.PRODUCTPULSE_DATA;
assert(snapshot?.metadata?.completed_at,'Missing snapshot timestamp');
const d=snapshot.data;
for(const key of ['sales','fulfillment','customers','inventory','centers','events','funnel','products','returned_examples','open_examples','quality_orders','quality_items','quality_events','jeans_summary','jeans_brands','jeans_order_examples','sales_leaders','sales_leader_brands','sales_leader_products','customer_cohort_evidence','customer_journey_examples','customer_example_items','marketing_events','marketing_session_summary','marketing_product_sources','marketing_path_examples','operations_monthly','operations_cohort','operations_order_examples','operations_example_items','inventory_evidence_summary','inventory_evidence_categories','inventory_evidence_centers','inventory_evidence_pairs','inventory_item_examples','quality_evidence_orders','quality_evidence_items','quality_evidence_events','quality_item_examples','quality_order_examples','quality_event_examples']) assert(Array.isArray(d[key]),`Missing ${key}`);
assert(d.sales.length && d.fulfillment.length,'Missing modeled records');
for(const r of d.funnel) assert(r.product_sessions>=r.product_cart_sessions && r.product_cart_sessions>=r.product_cart_purchase_sessions,'Funnel steps are inconsistent');
for(const r of d.customers) assert(r.registered_customers>=r.customers_with_completed_order && r.customers_with_completed_order>=0,'Invalid customer cohort');
for(const r of d.inventory) assert(r.inventory_records>=r.potential_unsold_units && r.potential_unsold_units>=r.aged_180_units && r.aged_180_units>=0,'Invalid inventory totals');
for(const r of d.events) assert(r.event_count>=r.unidentified_events && r.unidentified_events>=0,'Invalid event totals');
for(const r of d.fulfillment) assert(r.orders_created>=r.completed_orders+r.returned_orders+r.cancelled_orders+r.recorded_open_status_orders,'Overlapping order outcomes');
assert(snapshot.metadata.returns_as_of,'Missing returns evidence time');
for(const r of d.jeans_summary) {
  assert(r.all_items>=r.returned_items+r.completed_items,'Invalid jeans outcomes');
  assert(r.returned_items>=r.valid_intervals && r.valid_intervals>=r.under_eight_days,'Invalid jeans return intervals');
  const matching=d.sales.filter(x=>String(x.order_month).startsWith(String(r.order_year))&&x.category==='Jeans');
  assert.equal(r.returned_items,matching.reduce((s,x)=>s+x.returned_item_count,0),'Jeans returns do not match dashboard');
  assert.equal(r.completed_items,matching.reduce((s,x)=>s+x.completed_item_count,0),'Jeans completions do not match dashboard');
}
const examplesByOrder=new Map();
for(const item of d.jeans_order_examples) {const k=`${item.order_year}:${item.order_id}`;examplesByOrder.set(k,[...(examplesByOrder.get(k)||[]),item]);}
for(const items of examplesByOrder.values()) assert(items.some(x=>x.category==='Jeans'&&x.recorded_item_status==='returned'&&x.returned_date),'Example order must contain returned jeans');
assert(snapshot.metadata.sales_evidence_as_of,'Missing sales evidence time');
for(const r of d.sales_leaders) {
 const rows=d.sales.filter(x=>String(x.order_month).startsWith(String(r.order_year))&&x.category===r.category);
 assert.equal(r.completed_items,rows.reduce((s,x)=>s+x.completed_item_count,0),'Sales leader completed count differs');
 assert.equal(r.returned_items,rows.reduce((s,x)=>s+x.returned_item_count,0),'Sales leader return count differs');
 assert(Math.abs(r.sales_value-rows.reduce((s,x)=>s+Number(x.completed_item_sales_value||0),0))<0.02,'Sales leader value differs');
}
for(const p of d.sales_leader_products) assert(p.completed_items>0&&p.order_id&&p.order_date&&p.delivered_date,'Invalid completed product example');
assert(snapshot.metadata.customer_evidence_as_of,'Missing customer evidence time');
for(const r of d.customer_cohort_evidence){
 const found=d.customers.find(x=>x.registration_year===r.registration_year&&(x.acquisition_source||'Unknown')===r.acquisition_source);
 assert(found&&found.registered_customers===r.registered_customers&&found.customers_with_completed_order===r.completed_anytime_customers,'Customer cohort differs');
 assert(r.registered_customers>=r.mature_customers&&r.mature_customers>=r.ordered_90_customers&&r.ordered_90_customers>=r.completed_90_customers,'Invalid 90-day cohort totals');
}
for(const r of d.customer_journey_examples){
 if(r.example_type==='completed_90') assert(r.order_id&&r.delivered_date&&r.recorded_order_status==='complete','Invalid completed example');
 if(r.example_type==='returned_no_completed') assert(r.order_id&&r.returned_date&&r.recorded_order_status==='returned'&&r.completed_anytime===0,'Invalid returned example');
 if(r.example_type==='no_recorded_order') assert(!r.order_id&&r.post_registration_orders===0,'Invalid no-order example');
}
for(const item of d.customer_example_items) assert(d.customer_journey_examples.some(e=>e.registration_year===item.registration_year&&e.example_type===item.example_type&&e.order_id===item.order_id),'Item does not belong to example order');
assert(snapshot.metadata.marketing_evidence_as_of,'Missing marketing evidence time');
for(const r of d.marketing_session_summary){
 assert(r.product_sessions>=r.product_cart_sessions&&r.product_cart_sessions>=r.product_cart_purchase_sessions,'Invalid marketing path');
 const sources=d.marketing_product_sources.filter(x=>x.event_year===r.event_year),events=d.marketing_events.filter(x=>String(x.event_month).startsWith(String(r.event_year)));
 for(const field of ['product_sessions','product_cart_sessions','product_cart_purchase_sessions']) assert.equal(r[field],sources.reduce((sum,x)=>sum+x[field],0),'Marketing source totals differ');
 for(const field of ['event_count','unidentified_events']) assert.equal(r[field],events.reduce((sum,x)=>sum+x[field],0),'Marketing event totals differ');
}
for(const r of d.marketing_path_examples){
 assert(r.product_at&&r.event_count>=r.unidentified_events,'Invalid marketing example');
 if(r.example_type==='product_only') assert(!r.cart_at&&!r.purchase_at,'Invalid product-only example');
 if(r.example_type==='product_cart') assert(r.cart_at&&!r.purchase_at&&Date.parse(r.cart_at)>=Date.parse(r.product_at),'Invalid cart example');
 if(r.example_type==='full_path') assert(r.cart_at&&r.purchase_at&&Date.parse(r.cart_at)>=Date.parse(r.product_at)&&Date.parse(r.purchase_at)>=Date.parse(r.cart_at),'Invalid full-path example');
}
assert(snapshot.metadata.operations_evidence_as_of,'Missing operations evidence time');
for(const r of d.operations_cohort){
 const rows=d.operations_monthly.filter(x=>String(x.order_month).startsWith(String(r.order_year))),total=field=>rows.reduce((s,x)=>s+Number(x[field]||0),0);
 assert.equal(r.orders_created,total('orders_created'),'Operations order totals differ');
 assert.equal(r.completed_orders,total('completed_orders'),'Operations completion totals differ');
 assert.equal(r.processing_orders+r.shipped_orders,total('recorded_open_status_orders'),'Operations open status totals differ');
 assert(r.open_90_days<=r.open_30_days&&r.open_30_days<=r.processing_orders+r.shipped_orders,'Invalid open-status age counts');
 assert(r.valid_delivery_orders<=r.completed_orders,'Invalid completed delivery count');
 if(r.valid_delivery_orders) assert(r.median_delivery_days>=0&&r.p90_delivery_days>=r.median_delivery_days,'Invalid completed delivery percentiles');
}
for(const r of d.operations_order_examples){
 assert(r.order_id&&r.order_date&&r.example_type===r.status,'Invalid operations order example');
 if(r.example_type==='complete') assert(r.shipped_date&&r.delivered_date,'Completed example missing timeline');
}
for(const item of d.operations_example_items) assert(d.operations_order_examples.some(e=>e.order_year===item.order_year&&e.example_type===item.example_type&&e.order_id===item.order_id),'Operations item does not match example');
assert(snapshot.metadata.inventory_evidence_as_of,'Missing inventory evidence time');
assert.equal(d.inventory_evidence_summary.length,1,'Missing inventory summary');
const inventorySummary=d.inventory_evidence_summary[0];
assert(inventorySummary.inventory_records>=inventorySummary.potential_unsold_units,'Invalid inventory count');
assert.equal(inventorySummary.potential_unsold_units,inventorySummary.unsold_under_90+inventorySummary.unsold_90_to_179+inventorySummary.aged_180_units,'Inventory age buckets do not sum');
assert(inventorySummary.unsold_with_future_sale<=inventorySummary.potential_unsold_units,'Invalid future-sale count');
for(const group of [d.inventory_evidence_categories,d.inventory_evidence_centers]) for(const field of ['inventory_records','potential_unsold_units','aged_180_units']) assert.equal(inventorySummary[field],group.reduce((s,r)=>s+r[field],0),'Inventory group totals differ');
for(const pair of d.inventory_evidence_pairs){
 assert(pair.potential_unsold_units>=pair.aged_180_units,'Invalid category-center counts');
 const category=d.inventory_evidence_categories.find(r=>r.category===pair.category),center=d.inventory_evidence_centers.find(r=>r.distribution_center_id===pair.distribution_center_id);
 assert(category&&center&&pair.aged_180_units<=category.aged_180_units&&pair.aged_180_units<=center.aged_180_units,'Category-center count exceeds its group');
}
for(const item of d.inventory_item_examples){
 assert(item.inventory_item_id&&item.created_date&&item.age_days>=0,'Invalid inventory example');
 if(item.example_type==='old_unsold') assert(item.potential_unsold&&item.age_days>=180,'Invalid old inventory example');
 if(item.example_type==='recent_unsold') assert(item.potential_unsold&&item.age_days<90,'Invalid recent inventory example');
 if(item.example_type==='recorded_sale') assert(!item.potential_unsold&&item.recorded_sale_date,'Invalid sold inventory example');
 if(item.future_sale_date) assert(item.potential_unsold&&item.recorded_sale_date,'Invalid future-sale example');
}
assert(snapshot.metadata.quality_evidence_as_of,'Missing data quality cutoff');
const cutoff=Date.parse(snapshot.metadata.quality_evidence_as_of);
assert(Number.isFinite(cutoff),'Invalid data quality cutoff');
for(const [name,total,fields] of [
 ['quality_evidence_orders','total_orders',['future_order','future_shipment','future_delivery','future_return','shipment_before_order','delivery_before_shipment']],
 ['quality_evidence_items','total_items',['item_before_order','negative_prices','missing_order_id','missing_order_record']],
 ['quality_evidence_events','total_events',['unidentified_events','future_events','missing_event_time']]
]){
 assert.equal(d[name].length,1,`Missing ${name} summary`);
 for(const field of fields) assert(d[name][0][field]>=0&&d[name][0][field]<=d[name][0][total],`Invalid ${field} count`);
}
for(const r of d.quality_item_examples) assert(Date.parse(r.item_created_at)<Date.parse(r.order_created_at),'Item example does not match timestamp flag');
for(const r of d.quality_order_examples) assert(Date.parse(r.delivered_at)>cutoff,'Order example does not match future delivery flag');
for(const r of d.quality_event_examples){
 if(r.example_type==='anonymous') assert(r.unidentified===true&&Date.parse(r.created_at)<=cutoff,'Invalid anonymous event example');
 if(r.example_type==='future') assert(Date.parse(r.created_at)>cutoff,'Invalid future event example');
}
if(snapshot.metadata.consistency==='bigquery_time_travel'){
 const asof=snapshot.metadata.source_as_of;
 assert(asof&&Number.isFinite(Date.parse(asof)),'Missing frozen source cutoff');
 if(snapshot.metadata.dbt_model_sha256!==undefined) assert.match(snapshot.metadata.dbt_model_sha256,/^[a-f0-9]{64}$/,'Invalid dbt model fingerprint');
 for(const key of ['returns_as_of','sales_evidence_as_of','customer_evidence_as_of','marketing_evidence_as_of','operations_evidence_as_of','inventory_evidence_as_of','quality_evidence_as_of']) assert.equal(snapshot.metadata[key],asof,`Different cutoff: ${key}`);
 assert(snapshot.metadata.source_validation?.status==='passed'&&snapshot.metadata.source_validation.as_of===asof,'Independent source checks did not pass');
 for(const name of ['orders_and_items','customers','inventory','events','source_totals']) assert(snapshot.metadata.source_validation.checks.includes(name),`Missing source check ${name}`);
 function sameRows(left,right,keys,fields,label){
  const key=r=>JSON.stringify(keys.map(k=>r[k]??null));
  const map=new Map(right.map(r=>[key(r),r]));
  assert.equal(map.size,right.length,`${label}: duplicate comparison key`);
  assert.equal(left.length,right.length,`${label}: different row counts`);
  for(const row of left){const other=map.get(key(row));assert(other,`${label}: missing comparison row`);for(const field of fields){
    if(typeof row[field]==='number'&&typeof other[field]==='number') assert(Math.abs(row[field]-other[field])<0.011,`${label}: ${field} differs`);
    else assert.equal(row[field]??null,other[field]??null,`${label}: ${field} differs`);
  }}
 }
 sameRows(d.fulfillment,d.operations_monthly,['order_month'],['orders_created','completed_orders','returned_orders','cancelled_orders','recorded_open_status_orders','orders_with_valid_delivery_interval','mean_order_to_delivery_days'],'Overview/operations');
 sameRows(d.inventory,d.inventory_evidence_categories,['category'],['inventory_records','potential_unsold_units','aged_180_units'],'Inventory categories');
 sameRows(d.centers,d.inventory_evidence_centers,['distribution_center_id'],['potential_unsold_units','aged_180_units'],'Inventory centers');
 sameRows(d.events,d.marketing_events,['event_month','event_type'],['event_count','unidentified_events'],'Website events');
 sameRows(d.funnel,d.marketing_session_summary,['event_year'],['product_sessions','product_cart_sessions','product_cart_purchase_sessions'],'Website path');
 for(const [oldName,newName,fields] of [
  ['quality_orders','quality_evidence_orders',['total_orders','future_order','future_shipment','future_delivery','future_return','shipment_before_order','delivery_before_shipment']],
  ['quality_items','quality_evidence_items',['total_items','item_before_order','negative_prices']],
  ['quality_events','quality_evidence_events',['total_events','unidentified_events','future_events']]
 ]) for(const field of fields) assert.equal(d[oldName][0][field],d[newName][0][field],`Quality ${field} differs`);
}
const forbidden=new Set(['first_name','last_name','email','street_address','ip_address','user_id','customer_id','session_id','access_token','refresh_token','private_key']);
function check(value){if(!value || typeof value!=='object')return;for(const [key,child] of Object.entries(value)){assert(!forbidden.has(key.toLowerCase()),`Sensitive field in snapshot: ${key}`);check(child);}}
check(snapshot);
await fs.access(path.join(base,'node_modules/echarts/dist/echarts.min.js'));
console.log('Snapshot structure, cohort/funnel totals, inventory bounds and sensitive-field checks passed.');
