/** Run memory-proof.cjs first. Uniform over recurring triples x nonzero erasures. */
const assert = require('node:assert/strict');
const {torus} = require('./memory.cjs');
const rows = [];
for (let a=0;a<16;a++) for (let b=0;b<16;b++) {
  const prior=[a,b,a^b];
  for (const [site,lost] of prior.entries()) {
    if (!lost) continue;
    const early=prior.slice();
    early[site]=0;
    let m=(early[0]<<8)|(early[1]<<4)|early[2];
    for (let t=0;t<96;t+=12) m ^= ((m<<1)&4095)|(m>>>11);
    // Eight half-steps move the origin by four stamps. MSB is stamp zero here.
    m=(m>>>4)|((m&15)<<8);
    const late=[m>>8,(m>>4)&15,m&15];
    assert.deepEqual([...late].sort(),[...prior].sort());
    const restored=late.slice(), j=(site+1)%3, k=(site+2)%3;
    [restored[j],restored[k]]=[late[k],late[j]];
    assert.deepEqual(restored,prior);
    rows.push({prior,site,lost,early,late});
  }
}
assert.equal(rows.length,720);
// A deterministic decoder can pick one target per observation.
// Score both majority decoding and identification without guessing.
function score(observe,target) {
  const groups=new Map();
  for (const row of rows) {
    const key=JSON.stringify(observe(row)), label=JSON.stringify(target(row));
    if (!groups.has(key)) groups.set(key,new Map());
    const counts=groups.get(key);
    counts.set(label,1+(counts.get(label)||0));
  }
  let best=0,certain=0;
  const alternatives={};
  for (const counts of groups.values()) {
    best+=Math.max(...counts.values());
    if (counts.size===1) certain+=[...counts.values()][0];
    alternatives[counts.size]=(alternatives[counts.size]||0)+1;
  }
  return {best,certain,alternatives};
}
for (const view of ['early','late']) {
  for (const tag of ['none','lost','site','isA']) {
    const read=r=>[r[view],tag==='isA'?r.site===0:r[tag]];
    console.log(view,tag,score(read,r=>r.prior));
  }
  console.log(view,'erased value alone',score(r=>r[view],r=>r.lost));
}
const ring=torus(3);
const board=words=>ring.stamps([...words.map(x=>x.toString(2).padStart(4,'0')).join('')]
  .flatMap((b,i)=>b==='1'?[4*i]:[]));
const witness=rows.filter(r=>r.late.join()==='1,2,3');
assert.equal(witness.length,3);
for (const {prior,early,late} of witness) {
  const after=ring.frame(ring.frame(board(early)));
  assert.deepEqual(after,board(late));
  console.log({prior,early,late});
}
