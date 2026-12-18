// Hold all learned contacts and trials fixed. Change only the look decision.
import {readFileSync,writeFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {question,answer} from '../volumes/inquiry.mjs';
import assert from 'node:assert/strict';
const results=[];
for(const mode of ['fresh','wide','repeat','full']){
  const folder='kraken/results/inquiry-'+mode+'/';
  for(const s of JSON.parse(readFileSync(folder+'scores.json'))){
    const d=JSON.parse(gunzipSync(readFileSync(folder+'run'+s.seed+'.json.gz')));
    const o={...d.o,compact:true};
    let changes=0,agree=0,bought=0,correct=0;
    for(const r of d.rows){
      const q=question(o,r.x,d.price,false);
      assert.equal(q.first,r.first);
      changes+=Number(q.ask!==r.ask);
      bought+=Number(q.ask>=0);
      const report=answer(o,q,r.optional[q.ask]);
      agree+=Number(report===r.report);
      correct+=Number(report===r.label);
    }
    results.push({mode,seed:s.seed,changes,agree,bought,correct,full:s.net,compact:correct-d.price*bought});
  }
}
writeFileSync('kraken/results/inquiry-compact/frozen.json',JSON.stringify(results,null,2)+'\n');
