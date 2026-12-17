// Verify one effective ninth-update disruption in the live frozen reader.
const {torus}=require('./memory.cjs');
const {encode,step,size,neighbours}=require('./memory-proof.cjs');
const {difference}=require('./super.cjs');
const assert=require('node:assert/strict');
const ring=torus(3);
const active=a=>new Set([...a.keys()].filter(i=>a[i]));
function deprived(cells,born) {
  const out=new Set(born);
  for(const p of born) if(!cells.has(p) && neighbours[p].filter(q=>cells.has(q)).length===6)
    out.delete(p);
  return out;
}
function find() {
  for(let a=0;a<16;a++) for(let b=0;b<16;b++) {
    const mask=a|(b<<4)|((a^b)<<8);
    let s=encode(mask,0), t=new Uint8Array(size);
    for(let n=0;n<8;n++) {
      step(s,t);
      [s,t]=[t,s];
    }
    step(s,t);
    if(deprived(active(s),active(t)).size<active(t).size) return mask;
  }
  throw Error('No effective lesion');
}
const mask=find();
const initial=active(encode(mask,0));
let base=initial, late=initial, early=initial;
const rows=[], matched=[];
for(let t=1;t<=96;t++) {
  const next=ring.tick(base);
  if(t===4) {
    early=deprived(base,next);
    const sites=[...next].filter(q=>!early.has(q));
    for(let i=0;i<sites.length;i++) for(let j=0;j<i;j++) {
      const pair=[sites[j],sites[i]];
      let state=new Set([...next].filter(p=>!pair.includes(p)));
      for(let k=4;k<96;k++) state=ring.tick(state);
      matched.push({pair,living:state.size,delta:difference(initial,state)});
    }
  }
  else early=t<4?next:ring.tick(early);
  if(t===9) late=deprived(base,next);
  else late=t<9?next:ring.tick(late);
  base=next;
  if(t<=16||t%12===0) rows.push([t,base.size,early.size,late.size,difference(base,late)]);
}
assert.deepEqual(base,initial);
assert.deepEqual(late,base);
assert.equal(early.size,0);
console.log(JSON.stringify({mask,matched,columns:['tick','baseline','deny4','deny9','delta9'],rows}));
