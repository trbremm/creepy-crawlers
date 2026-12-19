import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
globalThis.window=globalThis;
await import('../docs/style/effortcell_parts.js');
globalThis.EffortCell=(await import('../docs/style/effortcell.js')).default.EffortCell;
await import('../docs/critters/quill.js');
await import('../docs/style/inward-arbor.js');
await import('../docs/critters/inward.js');
globalThis.INWARD_GENOME=JSON.parse(readFileSync(0,'utf8').trim().slice('window.INWARD_GENOME = '.length,-1));
const skills=new Set(Object.keys(INWARD_GENOME.parent.ports));
function probe(q,t,swap=false) {
  const x=Array(22).fill(0);
  x[8]=(t%80<35)!==swap ? .78 : .33;
  x[5]=(t%80>53) ? .65 : 0;
  return q.step(x,{hunger:.5,cold:0},skills);
}
const edge=new Inward(), other=new Inward(), center=new Inward('center');
const cut=new Inward('edge',true), base=new Quill(INWARD_GENOME.parent);
let clone, differences=0;
for(let t=0;t<320;t++){
  if(t===73) clone=new Inward().restore(JSON.parse(JSON.stringify(edge.save())));
  const answer=probe(edge,t);
  probe(other,t,true);
  probe(center,t);
  const c=probe(cut,t);
  assert.equal(c,probe(base,t));
  differences+=answer!==c;
  if(clone){
    assert.equal(probe(clone,t),answer);
    assert.deepEqual(clone.save(),edge.save());
  }
}
const births=q=>q.extension.state.births;
assert.notDeepEqual(births(edge),births(other));
for(const [t,name,site] of births(edge)){
  const earlier=births(edge).filter(([u,n])=>n===name&&u<t).map(b=>b[2]);
  if(site>=7) assert.ok([1,2,4,5].every(j=>earlier.includes(j)));
}
assert.ok(differences>0);
assert.equal(births(edge).length, INWARD_GENOME.budget);
assert.equal(births(center).length, INWARD_GENOME.budget);
const regrow=new Inward();
for (let t=0;t<320;t++) probe(regrow,t);
assert.deepEqual(regrow.save(),edge.save());
// Disconnect just the inward layer after paired growth. No new cells.
const shallow=new Inward().restore(edge.save());
for(const l of Object.values(shallow.extension.state.lanes)){
  for(const i of [7,8]) {l.on[i]=0; l.v[i]=0;}
}
let altered=0, flips=0;
for(let t=320;t<560;t++){
  flips+=probe(edge,t)!==probe(shallow,t);
  altered+=edge.scores.some((r,i)=>r.score!==shallow.scores[i].score);
}
assert.ok(altered>0);
console.log(JSON.stringify({differences,restart:247,altered,flips,births:births(edge),central:births(center).length}));
