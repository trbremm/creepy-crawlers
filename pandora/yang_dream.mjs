import {simulate} from './yang_lamp_worlds.mjs';
import {develop} from '../volumes/yang_dream.mjs';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';

const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const clone=x=>JSON.parse(JSON.stringify(x));
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
const error=rows=>mean(rows.map(r=>r.error).filter(Number.isFinite));
function protectedState(s){
  const x=clone(s);
  delete x.sleep;
  delete x.aster.even;
  delete x.aster.odd;
  return x;
}

export function trial(grow,q){
  const make=(b,s)=>develop(grow,b,s);
  const saved=simulate(make,q,({first,run,episode,offset})=>{
    const brain=make(q.board,structuredClone(first.state));
    const ids=brain.dream(q.mode), wake=brain.save();
    assert.equal(ids.length,q.mode==='none'?0:q.board.sleep.budget);
    assert.deepEqual(protectedState(wake),protectedState(first.state));
    if(ids.length){
      assert.notEqual(hash(wake.aster),hash(first.state.aster));
      assert.deepEqual(make(q.board,clone(wake)).dream(),[]);
    }else assert.deepEqual(wake,first.state,'no-rest branch changed waking state');
    const again=make(q.board,clone(first.state));
    assert.deepEqual(again.dream(q.mode),ids);
    assert.equal(hash(again.save()),hash(wake),'checkpoint changed replay');
    const report={ids,tests:{}};
    function test(name,s,k){
      const state=structuredClone(s);
      for(const kind of ['post','open']){
        const {rows}=run(state,k,kind);
        if(kind==='post')assert(rows[0].hit);
        report.tests[name+'_'+kind]={error:error(rows),cm:rows.at(-1).progress,
          hits:rows.filter(r=>r.hit).length,peak:Math.max(...rows.filter(r=>r.write).map(r=>r.blue)),
          trace:hash(rows)};
      }
    }
    test('now',wake,offset);
    test('restart',{...wake,time:null,light:null},offset%4);
    const packets=[];
    run(first.state,offset,'post',p=>packets.push(p));
    const held=make(q.board,clone(wake));
    report.fixed=mean(packets.map(p=>held.sense(p,{eye:true}).aster.error));
    if(q.mode==='none')assert.equal(report.fixed,report.tests.now_post.error);
    if(q.long){
      const later=episode(wake,first.body,offset,1200,'open');
      report.walk=hash(later.rows);
      test('minutes',{...later.state,time:null,light:null},offset%4);
    }
    return report;
  });
  if(q.mode==='none'){
    simulate(grow,q,({first,run,offset})=>{
      assert.equal(hash(run(first.state,offset,'post').rows),saved.tests.now_post.trace);
      assert.equal(hash(run(first.state,offset,'open').rows),saved.tests.now_open.trace);
    });
  }
  return saved;
}
