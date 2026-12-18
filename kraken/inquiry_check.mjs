// Restore frozen contacts in a separate process. Replay without teaching.
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {question,answer} from '../volumes/inquiry.mjs';

export const load=(mode,seed)=>JSON.parse(gunzipSync(readFileSync(
  'kraken/results/inquiry-'+mode+'/run'+seed+'.json.gz')));
const hash=o=>createHash('sha256').update(JSON.stringify(o)).digest('hex');
for(const [mode,control,seeds] of [['fresh','raw',[307,419,523]],['repeat','remove',[631,733,839]],
    ['compact','full',[1259,1361,1471]]]){
  for(const seed of seeds){
    const d=load(mode,seed),cut=load(control,seed);
    assert.equal(d.body,cut.body);
    const swapped=structuredClone(d.o);
    for(const c of swapped.cells)c.fields=[c.fields[0],c.fields[2],c.fields[1]];
    let count=0;
    for(const [i,r] of d.rows.entries()){
      const other=cut.rows[i];
      for(const key of ['label','x','first','overlap'])assert.deepEqual(r[key],other[key]);
      const q=question(d.o,r.x,d.price,false);
      assert.deepEqual(q.values,r.values);
      assert.equal(q.ask,r.ask);
      assert.equal(answer(d.o,q,q.ask<0?null:r.optional[q.ask]),r.report);
      const s=question(swapped,r.x,d.price,false);
      assert.equal(s.ask,q.ask<0?-1:1-q.ask);
      assert.equal(answer(swapped,s,s.ask<0?null:r.optional[1-s.ask]),r.report);
      if(q.ask>=0)count++;
      assert.equal(question(d.o,r.x,1,false).ask,-1);
    }
    assert.equal(hash(d.o),d.fixed);
    console.log(mode,seed,count,'addresses reversed and restored, bodies matched');
  }
}
