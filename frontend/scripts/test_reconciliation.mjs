import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import vm from 'node:vm';
import {fileURLToPath} from 'node:url';

const base=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const input=await fs.readFile(path.join(base,'data/dashboard-data.js'),'utf8');
const box={window:{}};
vm.runInNewContext(input,box,{timeout:1000});
assert.equal(box.window.PRODUCTPULSE_DATA.metadata.consistency,'bigquery_time_travel','Test requires a reconciled snapshot');
const dir=await fs.mkdtemp(path.join(os.tmpdir(),'productpulse-validation-'));
try {
  async function expectRejected(name,mutate,pattern){
    const copy=JSON.parse(JSON.stringify(box.window.PRODUCTPULSE_DATA));
    mutate(copy);
    const file=path.join(dir,`${name}.js`);
    await fs.writeFile(file,`window.PRODUCTPULSE_DATA = ${JSON.stringify(copy)};\n`);
    const result=spawnSync(process.execPath,[path.join(base,'scripts/verify_snapshot.mjs'),file],{encoding:'utf8'});
    assert.notEqual(result.status,0,`${name}: validation unexpectedly passed`);
    assert.match(result.stderr,pattern,`${name}: unexpected failure`);
  }
  await expectRejected('different-cutoff',x=>{x.metadata.operations_evidence_as_of='2020-01-01T00:00:00Z';},/Different cutoff/);
  await expectRejected('cross-section-mismatch',x=>{
    const month=x.data.operations_monthly[0];
    const year=Number(String(month.order_month).slice(0,4));
    month.orders_created++;
    x.data.operations_cohort.find(r=>r.order_year===year).orders_created++;
  },/Overview\/operations/);
  await expectRejected('sensitive-field',x=>{x.data.quality_event_examples[0].user_id='test-only';},/Sensitive field/);
  console.log('Validation correctly rejects mismatched cutoffs, cross-section totals and sensitive fields.');
} finally {
  await fs.rm(dir,{recursive:true,force:true});
}
