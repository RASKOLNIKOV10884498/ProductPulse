"""Export aggregate, non-sensitive TheLook metrics for the local dashboard.

Run from the ProductPulse root after authenticating with BigQuery. Every query
is dry-run and capped. The output is a snapshot, not a live connection.
"""
import json
import os
import sys
import subprocess
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path

from google.cloud import bigquery
from returns_queries import QUERIES as RETURN_QUERIES
from sales_queries import QUERIES as SALES_QUERIES
from customer_queries import QUERIES as CUSTOMER_QUERIES
from marketing_queries import QUERIES as MARKETING_QUERIES
from operations_queries import QUERIES as OPERATIONS_QUERIES
from inventory_queries import QUERIES as INVENTORY_QUERIES
from quality_queries import QUERIES as QUALITY_QUERIES
from frozen_models import freeze_sql, MODEL_FINGERPRINT
from source_reconciliation import QUERIES as SOURCE_CHECKS

PROJECT = os.environ.get('GOOGLE_CLOUD_PROJECT')
if not PROJECT:
    raise SystemExit('Set GOOGLE_CLOUD_PROJECT to your own Google Cloud project ID before refreshing.')
CAP_BYTES = 250_000_000
ROOT = Path(__file__).resolve().parents[2]
client = bigquery.Client(project=PROJECT, location='US')
ACTIVE_ASOF = None

queries = {
 'sales': '''
  select order_month, category, completed_item_count, completed_order_count,
    completed_item_sales_value, estimated_product_margin_before_other_costs,
    returned_item_count, completed_items_missing_price, completed_items_missing_cost
  from `productpulse-model.productpulse_clean.mart_sales_monthly`
  where order_month >= date('2024-01-01') and order_month <= current_date('UTC')
  order by order_month, category
 ''',
 'fulfillment': '''
  select * from `productpulse-model.productpulse_clean.mart_fulfillment_monthly`
  where order_month >= date('2024-01-01') and order_month <= current_date('UTC') order by order_month
 ''',
 'customers': '''
  select extract(year from registration_month) as registration_year, acquisition_source,
    sum(registered_customers) as registered_customers,
    sum(customers_with_completed_order_as_of_query) as customers_with_completed_order
  from `productpulse-model.productpulse_clean.mart_customer_cohorts`
  where registration_month >= date('2024-01-01') and registration_month <= current_date('UTC')
  group by 1,2 order by 1, registered_customers desc
 ''',
 'inventory': '''
  select category, sum(inventory_records_created_as_of_query) as inventory_records,
    sum(potential_unsold_units) as potential_unsold_units,
    sum(potential_unsold_units_180_days_or_older) as aged_180_units
  from `productpulse-model.productpulse_clean.mart_inventory_category`
  group by 1 order by potential_unsold_units desc
 ''',
 'centers': '''
  select distribution_center_id, distribution_center_name,
    sum(potential_unsold_units) as potential_unsold_units,
    sum(potential_unsold_units_180_days_or_older) as aged_180_units
  from `productpulse-model.productpulse_clean.mart_inventory_category`
  group by 1,2 order by aged_180_units desc
 ''',
 'events': '''
  select date_trunc(event_date, month) as event_month, event_type,
    sum(event_count) as event_count, sum(events_without_user_id) as unidentified_events
  from `productpulse-model.productpulse_clean.mart_events_daily`
  where event_date >= date('2024-01-01') and event_date <= current_date('UTC')
  group by 1,2 order by 1,2
 ''',
 'funnel': '''
  with sessions as (
    select extract(year from created_at) as event_year, session_id,
      min(if(clean_event_type='product',created_at,null)) as product_at,
      min(if(clean_event_type='cart',created_at,null)) as cart_at,
      min(if(clean_event_type='purchase',created_at,null)) as purchase_at
    from `productpulse-model.productpulse_clean.stg_events`
    where created_at >= timestamp('2024-01-01') and created_at <= current_timestamp()
    group by 1,2
  )
  select event_year, countif(product_at is not null) as product_sessions,
    countif(product_at is not null and cart_at >= product_at) as product_cart_sessions,
    countif(product_at is not null and cart_at >= product_at and purchase_at >= cart_at) as product_cart_purchase_sessions
  from sessions group by 1 order by 1
 ''',
 'products': '''
  select extract(year from i.order_created_at) as order_year, i.product_id, p.product_name,
    i.category, i.brand, countif(i.is_completed_as_of_query) as completed_items,
    countif(i.is_returned_as_of_query) as returned_items,
    round(sum(if(i.is_completed_as_of_query,i.sale_price,0)),2) as sales_value
  from `productpulse-model.productpulse_clean.fct_order_items` i
  left join `productpulse-model.productpulse_clean.dim_products` p using(product_id)
  where i.order_created_at >= timestamp('2024-01-01') and i.order_created_at <= current_timestamp()
  group by 1,2,3,4,5
  qualify row_number() over(partition by order_year order by sales_value desc,product_id) <= 12
  order by order_year, sales_value desc
 ''',
 'returned_examples': '''
  select extract(year from i.order_created_at) as order_year, i.order_id, i.product_id,
    p.product_name, i.category, date(i.order_created_at) as order_date,
    date(i.returned_at) as return_date, round(i.sale_price,2) as item_value
  from `productpulse-model.productpulse_clean.fct_order_items` i
  left join `productpulse-model.productpulse_clean.dim_products` p using(product_id)
  where i.is_returned_as_of_query and i.order_created_at >= timestamp('2024-01-01')
    and i.order_created_at <= current_timestamp()
  qualify row_number() over(partition by order_year order by i.order_created_at,i.order_item_id) <= 5
  order by order_year,order_date
 ''',
 'open_examples': '''
  select extract(year from created_at) as order_year, order_id, clean_status as status,
    date(created_at) as order_date, date(shipped_at) as shipped_date
  from `productpulse-model.productpulse_clean.stg_orders`
  where clean_status in ('processing','shipped') and created_at >= timestamp('2024-01-01')
    and created_at <= current_timestamp()
  qualify row_number() over(partition by order_year order by created_at,order_id) <= 5
  order by order_year,order_date
 ''',
 'quality_orders': '''
  select count(*) as total_orders, countif(flag_future_order) as future_order,
    countif(flag_future_shipment) as future_shipment, countif(flag_future_delivery) as future_delivery,
    countif(flag_future_return) as future_return, countif(flag_shipped_before_order) as shipment_before_order,
    countif(flag_delivered_before_shipment) as delivery_before_shipment
  from `productpulse-model.productpulse_clean.stg_orders`
 ''',
 'quality_items': '''
  select count(*) as total_items, countif(flag_item_created_before_order) as item_before_order,
    countif(flag_negative_sale_price) as negative_prices
  from `productpulse-model.productpulse_clean.stg_order_items`
 ''',
 'quality_events': '''
  select count(*) as total_events, countif(flag_unidentified_user) as unidentified_events,
    countif(flag_future_event) as future_events
  from `productpulse-model.productpulse_clean.stg_events`
 ''',
}

def convert(value):
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    raise TypeError(f'Unsupported value {type(value)}')

def run_query(name, sql, parameters=None):
    if not ACTIVE_ASOF:
        raise RuntimeError('A single historical source cutoff is required.')
    sql = freeze_sql(sql)
    params = [bigquery.ScalarQueryParameter('asof', 'TIMESTAMP', ACTIVE_ASOF)]
    dry = client.query(sql, job_config=bigquery.QueryJobConfig(dry_run=True, use_query_cache=False, query_parameters=params))
    if dry.total_bytes_processed > CAP_BYTES:
        raise RuntimeError(f'{name}: estimated {dry.total_bytes_processed} bytes exceeds cap')
    job = client.query(sql, job_config=bigquery.QueryJobConfig(maximum_bytes_billed=CAP_BYTES, use_query_cache=False, query_parameters=params))
    rows = [dict(row.items()) for row in job.result()]
    print(f'{name}: {len(rows)} rows; {job.total_bytes_processed} bytes processed', flush=True)
    return rows

def run_source_check(name, sql):
    if not ACTIVE_ASOF or 'for system_time as of @asof' not in sql.lower():
        raise RuntimeError('Raw-source validation requires the frozen cutoff.')
    param=[bigquery.ScalarQueryParameter('asof','TIMESTAMP',ACTIVE_ASOF)]
    dry=client.query(sql,job_config=bigquery.QueryJobConfig(dry_run=True,use_query_cache=False,query_parameters=param))
    if dry.total_bytes_processed>CAP_BYTES:
        raise RuntimeError(f'Source check {name} exceeds the query cap')
    job=client.query(sql,job_config=bigquery.QueryJobConfig(maximum_bytes_billed=CAP_BYTES,use_query_cache=False,query_parameters=param))
    rows=[dict(row.items()) for row in job.result()]
    print(f'Source check {name}: {len(rows)} rows; {job.total_bytes_processed} bytes processed',flush=True)
    return rows

def validate_source(output):
    checks={name:run_source_check(name,sql) for name,sql in SOURCE_CHECKS.items()}
    data=output['data']
    for r in checks['orders_and_items']:
        year=str(r['order_year'])
        orders=[x for x in data['fulfillment'] if str(x['order_month'])[:4]==year]
        items=[x for x in data['sales'] if str(x['order_month'])[:4]==year]
        expected={'orders_created':sum(x['orders_created'] for x in orders),
            'completed_orders':sum(x['completed_orders'] for x in orders),
            'completed_items':sum(x['completed_item_count'] for x in items),
            'returned_items':sum(x['returned_item_count'] for x in items)}
        if any(r[k] != v for k,v in expected.items()):
            raise RuntimeError(f'Raw-source order or item totals differ for {year}; snapshot not saved.')
        if abs(float(r['completed_value'] or 0)-sum(float(x['completed_item_sales_value'] or 0) for x in items))>0.12:
            raise RuntimeError(f'Raw-source sales value differs for {year}; snapshot not saved.')
    for r in checks['customers']:
        rows=[x for x in data['customers'] if x['registration_year']==r['registration_year']]
        for key in ['registered_customers','customers_with_completed_order']:
            if r[key] != sum(x[key] for x in rows):
                raise RuntimeError(f'Raw-source customer totals differ for {r["registration_year"]}; snapshot not saved.')
    inv=data['inventory_evidence_summary'][0]
    for key in ['inventory_records','potential_unsold_units','aged_180_units']:
        if checks['inventory'][0][key] != inv[key]:
            raise RuntimeError(f'Raw-source inventory {key} differs; snapshot not saved.')
    for r in checks['events']:
        rows=[x for x in data['marketing_session_summary'] if x['event_year']==r['event_year']]
        if len(rows)!=1 or any(r[k]!=rows[0][k] for k in ['event_count','unidentified_events']):
            raise RuntimeError(f'Raw-source event totals differ for {r["event_year"]}; snapshot not saved.')
    for raw,source in [('total_orders','quality_evidence_orders'),('total_items','quality_evidence_items'),('total_events','quality_evidence_events')]:
        if checks['source_totals'][0][raw] != data[source][0][raw]:
            raise RuntimeError(f'Raw-source {raw} differs; snapshot not saved.')
    output['metadata']['source_validation']={'status':'passed','as_of':ACTIVE_ASOF,'checks':list(checks)}

def add_returns(output, asof):
    param = [bigquery.ScalarQueryParameter('asof', 'TIMESTAMP', asof)]
    results = {name: run_query(name, sql, param) for name, sql in RETURN_QUERIES.items()}
    # Refuse to attach evidence to an incompatible sales snapshot.
    for row in results['jeans_summary']:
        year = str(row['order_year'])
        sales = [r for r in output['data']['sales'] if str(r['order_month'])[:4] == year and r['category'] == 'Jeans']
        for field, source in [('returned_items','returned_item_count'),('completed_items','completed_item_count')]:
            if row[field] != sum(r[source] or 0 for r in sales):
                raise RuntimeError(f'Jeans {field} mismatch for {year}; refresh the whole snapshot instead.')
    output['data'].update(results)
    output['metadata']['returns_as_of'] = asof

def add_sales_evidence(output, asof):
    param = [bigquery.ScalarQueryParameter('asof', 'TIMESTAMP', asof)]
    results = {name: run_query(name, sql, param) for name, sql in SALES_QUERIES.items()}
    for row in results['sales_leaders']:
        year = str(row['order_year'])
        rows = [r for r in output['data']['sales'] if str(r['order_month'])[:4] == year and r['category'] == row['category']]
        if row['completed_items'] != sum(r['completed_item_count'] or 0 for r in rows) or row['returned_items'] != sum(r['returned_item_count'] or 0 for r in rows):
            raise RuntimeError(f"Sales outcomes differ for {year}; refresh the whole snapshot instead.")
        if abs(float(row['sales_value']) - sum(float(r['completed_item_sales_value'] or 0) for r in rows)) > 0.02:
            raise RuntimeError(f"Sales values differ for {year}; refresh the whole snapshot instead.")
    output['data'].update(results)
    output['metadata']['sales_evidence_as_of'] = asof

def add_customer_evidence(output, asof):
    param = [bigquery.ScalarQueryParameter('asof', 'TIMESTAMP', asof)]
    results = {name: run_query(name, sql, param) for name, sql in CUSTOMER_QUERIES.items()}
    for row in results['customer_cohort_evidence']:
        matching = [r for r in output['data']['customers'] if str(r['registration_year']) == str(row['registration_year']) and (r['acquisition_source'] or 'Unknown') == row['acquisition_source']]
        if len(matching) != 1 or row['registered_customers'] != matching[0]['registered_customers'] or row['completed_anytime_customers'] != matching[0]['customers_with_completed_order']:
            raise RuntimeError(f"Customer cohort mismatch for {row['registration_year']} {row['acquisition_source']}; refresh the whole snapshot instead.")
    output['data'].update(results)
    output['metadata']['customer_evidence_as_of'] = asof

def add_marketing_evidence(output, asof):
    param = [bigquery.ScalarQueryParameter('asof', 'TIMESTAMP', asof)]
    results = {name: run_query(name, sql, param) for name, sql in MARKETING_QUERIES.items()}
    for row in results['marketing_session_summary']:
        fields = ['product_sessions','product_cart_sessions','product_cart_purchase_sessions']
        sources = [r for r in results['marketing_product_sources'] if str(r['event_year']) == str(row['event_year'])]
        if any(row[k] != sum(r[k] or 0 for r in sources) for k in fields):
            raise RuntimeError(f"Marketing source totals differ for {row['event_year']}; no snapshot was saved.")
        events = [r for r in results['marketing_events'] if str(r['event_month'])[:4] == str(row['event_year'])]
        if row['event_count'] != sum(r['event_count'] or 0 for r in events) or row['unidentified_events'] != sum(r['unidentified_events'] or 0 for r in events):
            raise RuntimeError(f"Marketing event totals differ for {row['event_year']}; no snapshot was saved.")
    output['data'].update(results)
    output['metadata']['marketing_evidence_as_of'] = asof

def add_operations_evidence(output, asof):
    param = [bigquery.ScalarQueryParameter('asof', 'TIMESTAMP', asof)]
    results = {name: run_query(name, sql, param) for name, sql in OPERATIONS_QUERIES.items()}
    for row in results['operations_cohort']:
        monthly = [r for r in results['operations_monthly'] if str(r['order_month'])[:4] == str(row['order_year'])]
        if row['orders_created'] != sum(r['orders_created'] for r in monthly) or row['completed_orders'] != sum(r['completed_orders'] for r in monthly) or row['processing_orders'] + row['shipped_orders'] != sum(r['recorded_open_status_orders'] for r in monthly):
            raise RuntimeError(f"Operations totals differ for {row['order_year']}; no snapshot was saved.")
    output['data'].update(results)
    output['metadata']['operations_evidence_as_of'] = asof

def add_inventory_evidence(output, asof):
    param = [bigquery.ScalarQueryParameter('asof', 'TIMESTAMP', asof)]
    results = {name: run_query(name, sql, param) for name, sql in INVENTORY_QUERIES.items()}
    if len(results['inventory_evidence_summary']) != 1:
        raise RuntimeError('Missing inventory totals; no snapshot was saved.')
    summary = results['inventory_evidence_summary'][0]
    for group in ['inventory_evidence_categories','inventory_evidence_centers']:
        for field in ['inventory_records','potential_unsold_units','aged_180_units']:
            if summary[field] != sum(r[field] for r in results[group]):
                raise RuntimeError(f"Inventory {field} totals differ for {group}; no snapshot was saved.")
    output['data'].update(results)
    output['metadata']['inventory_evidence_as_of'] = asof

def add_quality_evidence(output, asof):
    param = [bigquery.ScalarQueryParameter('asof', 'TIMESTAMP', asof)]
    results = {name: run_query(name, sql, param if '@asof' in sql else None) for name, sql in QUALITY_QUERIES.items()}
    for name in ['quality_evidence_orders','quality_evidence_items','quality_evidence_events']:
        if len(results[name]) != 1:
            raise RuntimeError(f'Missing {name} counts; no snapshot was saved.')
    if len(results['quality_item_examples']) > results['quality_evidence_items'][0]['item_before_order'] or len(results['quality_order_examples']) > results['quality_evidence_orders'][0]['future_delivery']:
        raise RuntimeError('Quality example counts do not match quality totals; no snapshot was saved.')
    output['data'].update(results)
    output['metadata']['quality_evidence_as_of'] = asof

def main():
    global ACTIVE_ASOF
    destination = ROOT / 'frontend' / 'data' / 'dashboard-data.js'
    if sys.argv[1:]:
        raise SystemExit('Usage: export_dashboard_data.py (all sections refresh together to preserve consistency)')
    # Use BigQuery's clock and a short buffer so the historical timestamp is
    # available when the first query starts, even if local clock time drifts.
    clock_job=client.query('select timestamp_sub(current_timestamp(), interval 2 minute) as source_as_of',
        job_config=bigquery.QueryJobConfig(maximum_bytes_billed=CAP_BYTES, use_query_cache=False))
    ACTIVE_ASOF=next(iter(clock_job.result())).source_as_of.isoformat()
    print(f'Frozen source cutoff: {ACTIVE_ASOF}',flush=True)
    output = {'metadata': {'generated_at': datetime.now(timezone.utc).isoformat(),
        'source': 'TheLook eCommerce (synthetic)',
        'source_as_of': ACTIVE_ASOF, 'consistency': 'bigquery_time_travel', 'dbt_model_sha256': MODEL_FINGERPRINT,
        'max_bytes_per_query': CAP_BYTES, 'currency': 'Unverified'}, 'data': {}}
    for name, sql in queries.items():
        output['data'][name] = run_query(name, sql)
    add_returns(output, ACTIVE_ASOF)
    add_sales_evidence(output, ACTIVE_ASOF)
    add_customer_evidence(output, ACTIVE_ASOF)
    add_marketing_evidence(output, ACTIVE_ASOF)
    add_operations_evidence(output, ACTIVE_ASOF)
    add_inventory_evidence(output, ACTIVE_ASOF)
    add_quality_evidence(output, ACTIVE_ASOF)
    validate_source(output)
    output['metadata']['completed_at'] = datetime.now(timezone.utc).isoformat()
    save(output, destination)

def save(output, destination):
    temporary=None
    try:
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=destination.parent,prefix='.dashboard-candidate-',suffix='.js',delete=False) as candidate:
            temporary=Path(candidate.name)
            candidate.write('window.PRODUCTPULSE_DATA = ' + json.dumps(output, default=convert, ensure_ascii=True, separators=(',', ':')) + ';\n')
        subprocess.run(['node',str(ROOT/'frontend/scripts/verify_snapshot.mjs'),str(temporary)],check=True)
        temporary.replace(destination)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()
    print(f'Exported dashboard snapshot to {destination}', flush=True)

if __name__ == '__main__':
    main()
