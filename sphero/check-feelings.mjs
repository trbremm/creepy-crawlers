import {trial,ring} from './axis-fixtures.mjs';
import {makeAxis} from '../docs/bolt/recall/axis.js';
import records from '../docs/bolt/recall/axis-weights.js';
import {Feelings} from '../docs/bolt/recall/feelings.js';
import assert from 'node:assert/strict';
const axis=makeAxis(records);
function trip(f,body,memory,learning=false){
  let pilot;
  const r=trial({...f,body,observe(p,t){
    if(!t){pilot=p;p.feelings=memory;p.learning=learning;}
  }},axis);
  if(learning)assert(!pilot.lesson);
  return {cost:r.seconds+.4*r.drive+4*r.hits+12*(1-r.targets),arrived:r.targets,reverse:pilot.reverse};
}
const median=xs=>{xs.sort((a,b)=>a-b);return (xs[17]+xs[18])/2;};
for(const body of [[1,1],[.65,1],[1,.65]]){
  const trained=new Feelings();
  for(const seed of [11,23])for(const f of ring(.23,seed)){
    const r=trip(f,body,trained,true);
    assert(Math.abs(trained.last.cost-r.cost)<1e-6);
  }
  assert.equal(trained.count,24);
  const inverted=new Feelings();
  for(const [k,pair] of trained.cells){
    assert(pair.every(x=>x?.n===1));
    inverted.cells.set(k,pair.slice().reverse());
  }
  for(const offset of [0,1,-4]){
    const results=[[],[],[]];
    for(const seed of [151,173,197])for(const f of ring(.23,seed,offset)){
      [null,trained,inverted].forEach((m,i)=>results[i].push(trip(f,body,m)));
    }
    console.log(body,offset,results.map(rows=>({
      median:+median(rows.map(r=>r.cost)).toFixed(3),
      sum:+rows.reduce((s,r)=>s+r.cost,0).toFixed(2),
      arrived:rows.filter(r=>r.arrived).length,
      changed:rows.filter((r,i)=>r.reverse!==results[0][i].reverse).length,
    })));
    assert.equal(trained.count,24);
    if(offset===-4)assert.deepEqual(results[0],results[1]);
  }
}

// Same first choice and sensory history. Interruption pays once and never
// explores a different end during withdrawal or the subsequent flank.
function disturbed(memory, budget=12){
  const frames=[];
  const r=trial({course:[[.5,.52]],stones:[[.5,.85]],seed:47,observe(p,t){
    if(!t){p.feelings=memory;p.learning=true;p.driveBudget=budget;}
    if(t===35)p.disturb('brush');
    frames.push([p.applied.slice(),p.midroll.count,p.retreat,p.detour,p.reverse]);
  }},axis);
  return {r,frames};
}
const m=new Feelings();
const reference=disturbed(null);
assert.deepEqual(disturbed(m),reference);
assert(reference.r.retries>0&&reference.frames.some(f=>f[1]>0));
assert.equal(m.count,1);
assert(!m.last.arrived&&m.last.hits>0);
const depleted=new Feelings();
assert(disturbed(depleted,.1).r.exhausted);
assert.equal(depleted.count,1);
assert(!depleted.last.arrived);
console.log('Matched recovery frames',reference.frames.length,'retries',reference.r.retries);
