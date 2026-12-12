"""Compile project dbt SQL against one BigQuery historical source timestamp.

All staging and mart definitions come from the project's dbt files. The only
rewrites are ref/source resolution and the time-dependent cutoff; no tables are
created and no raw customer or event records are exported by this module.
"""
import re
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODEL_ROOT = ROOT / 'dbt_productpulse' / 'models'
MODEL_REF = re.compile(r"\{\{\s*ref\(\s*['\"](\w+)['\"]\s*\)\s*\}\}", re.I)
SOURCE_REF = re.compile(r"\{\{\s*source\(\s*['\"]thelook['\"]\s*,\s*['\"](\w+)['\"]\s*\)\s*\}\}", re.I)
EXTERNAL_MODEL = re.compile(r'`productpulse-model\.productpulse_clean\.(\w+)`', re.I)
CURRENT_TIMESTAMP = re.compile(r'current_timestamp\s*\(\s*\)', re.I)
CURRENT_DATE = re.compile(r"current_date\s*\(\s*['\"]UTC['\"]\s*\)", re.I)
SOURCES = {'orders','order_items','users','products','inventory_items','distribution_centers','events'}

def load_models():
    models={}
    for path in sorted(MODEL_ROOT.rglob('*.sql')):
        if path.stem in models:
            raise ValueError(f'Duplicate dbt model name: {path.stem}')
        models[path.stem]=path.read_text(encoding='utf-8')
    return models

# Capture definitions once per refresh, so an edit during execution cannot mix
# different versions of the dbt logic within one dashboard snapshot.
MODELS=load_models()
MODEL_FINGERPRINT=hashlib.sha256(''.join(f'{name}\0{MODELS[name]}\0' for name in sorted(MODELS)).encode('utf-8')).hexdigest()

def freeze_sql(sql):
    ordered=[]
    visited=set()
    active=set()
    source_names=set()

    def visit(name):
        if name in visited:
            return
        if name in active:
            raise ValueError(f'Circular dbt model dependency: {name}')
        if name not in MODELS:
            raise ValueError(f'Unknown dbt model reference: {name}')
        active.add(name)
        body=MODELS[name]
        for dep in MODEL_REF.findall(body):
            visit(dep)
        for source in SOURCE_REF.findall(body):
            if source not in SOURCES:
                raise ValueError(f'Unexpected dbt source: {source}')
            source_names.add(source)
        body=MODEL_REF.sub(lambda m:f'pp_model_{m.group(1)}',body)
        body=SOURCE_REF.sub(lambda m:f'pp_source_{m.group(1)}',body)
        if '{{' in body or '{%' in body:
            raise ValueError(f'Unsupported dbt template in {name}')
        body=CURRENT_TIMESTAMP.sub('@asof',body)
        body=CURRENT_DATE.sub("date(@asof,'UTC')",body)
        ordered.append((name,body))
        active.remove(name)
        visited.add(name)

    for model in EXTERNAL_MODEL.findall(sql):
        visit(model)
    sql=EXTERNAL_MODEL.sub(lambda m:f'pp_model_{m.group(1)}',sql)
    sql=CURRENT_TIMESTAMP.sub('@asof',sql)
    sql=CURRENT_DATE.sub("date(@asof,'UTC')",sql)
    if re.search(r'`[^`]+`',sql):
        raise ValueError('Unexpected direct table reference in dashboard query')
    if re.search(r'\b(?:current_timestamp|current_date|current_datetime|current_time)\s*\(',sql,re.I):
        raise ValueError('Unsupported live clock function in dashboard query')
    for name,body in ordered:
        if re.search(r'`[^`]+`',body) or re.search(r'\b(?:current_timestamp|current_date|current_datetime|current_time)\s*\(',body,re.I):
            raise ValueError(f'Unexpected live source or clock function in {name}')
    if not ordered:
        raise ValueError('Query has no recognized dbt model reference')
    definitions=[f'pp_source_{name} as (select * from `bigquery-public-data.thelook_ecommerce.{name}` for system_time as of @asof)' for name in sorted(source_names)]
    definitions.extend(f'pp_model_{name} as ({body})' for name,body in ordered)
    prefix=',\n'.join(definitions)
    if re.match(r'^\s*with\b',sql,re.I):
        return re.sub(r'^\s*with\b',lambda _:f'with {prefix},',sql,count=1,flags=re.I)
    return f'with {prefix}\n{sql}'
