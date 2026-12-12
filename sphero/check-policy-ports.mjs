import {apartment} from '../docs/bolt/light-loop.js';
import {policies} from '../docs/bolt/mood-policy-weights.js';
import {logits,makePolicy} from '../docs/bolt/mood-policy.js';
import {scratch} from '../docs/bolt/mood-memory.js';
import {search} from '../docs/bolt/light-mood.js';
import {starts} from '../docs/bolt/mood-weights.js';
import assert from 'node:assert/strict';

function forced(action,admit){
  const p=structuredClone(policies[0]);
  for(const [net,idx] of [[p.route,action],[p.admit,admit]]){
    net.params=net.params.map((x,i)=>i%2?x.map(()=>0):x.map(row=>row.map(()=>0)));
    net.params.at(-1)[idx]=1;
  }
  return makePolicy(0,'pascal',p);
}
const obs=apartment({scene:'dark'}).path.map(t=>t.reading);
const map=obs.slice(0,101),walk=obs.slice(101,113);
let calls=0;
const probe=()=>{calls++;return 12;};
assert.equal(forced(2,1)(map,walk,probe).calls,0);
assert.equal(calls,0);
assert.equal(forced(0,0)(map,walk,probe).index,-1);
assert.equal(forced(0,1)(map,walk,probe).index,12);
assert.equal(calls,2); // No floor or hand veto even on a dark trace.
console.log('Forced route and admission outputs reached the port');

const pick=(x,model)=>{const a=logits(x,model);return a.indexOf(Math.max(...a));};
const stats=policies.map(()=>({route:0,admit:0,windows:0,candidates:0}));
for(let seed=1280001;seed<1280009;seed++){
  const obs=apartment({seed,scene:'day'}).path.map(f=>f.reading);
  const map=obs.slice(0,101);
  const memory=scratch(map),sparse=scratch(map);
  for(let i=112;i<=200;i++){
    const full=obs.slice(i-11,i+1),half=full.filter((_,k)=>k%2);
    // One fixed history per trace. The other reader integrates the same
    // endpoint step and gets the same probes, with half the query samples.

    const a=memory.sense(full),b=sparse.sense(half);
    const {index,confidence}=search(map,full,starts[0].params);
    const c=index>=0?memory.inspect(full,index,false,confidence):null;
    const survey=map.slice(index-11,index+1).filter((_,k)=>k%2);
    const d=index>=0?sparse.inspect(half,index,false,confidence,survey):null;
    policies.forEach((policy,k)=>{
      const s=stats[k];
      s.windows++;
      s.route+=pick(a,policy.route)===pick(b,policy.route);
      if(c){
        s.candidates++;
        s.admit+=pick(c.x,policy.admit)===pick(d.x,policy.admit);
      }
    });
    memory.remember(c,false,confidence);
    sparse.remember(d,false,confidence);
  }
}
console.log('Half/full query agreement',JSON.stringify(stats));
