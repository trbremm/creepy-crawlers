// Post-hoc subset test on the first shared arrival, destination 0.
const assert=require('node:assert/strict');
const {ring,scalar,stamp,join,shelter}=require('./delivery.cjs');
const {difference}=require('./super.cjs');
function evolve(s,tick,n) {
  while(n--) s=tick(s);
  return s;
}
const sources=join(stamp(4,13),stamp(2,11));
const received=shelter(evolve(sources,scalar,97),0,2);
const clean=scalar(stamp(0,13));
const fringe=[...received].filter(p=>!clean.has(p)).sort((a,b)=>a-b);
assert.equal(fringe.length,5);
assert.deepEqual(join(clean,fringe),received);
function trial(mask,tick,flip=false) {
  const part=new Set(fringe.filter((_,i)=>mask>>i&1));
  let cells=join(clean,part), control=clean, isolated=part;
  let interaction=null;
  for(let t=98;t<=384;t++) {
    cells=tick(cells);
    if(flip && t===98) {
      const center=17*80+17;
      if(!cells.delete(center)) cells.add(center);
    }
    if(t<=192 && interaction===null) {
      control=tick(control);
      isolated=tick(isolated);
      if(difference(cells,join(control,isolated))) interaction=t;
    }
    if(t%96===0) cells=shelter(cells,(t/96-1)%2,0);
  }
  return {mask,pixels:part.size,interaction,alive:cells.size,exact:!difference(cells,stamp(1,13))};
}
const rows=Array.from({length:32},(_,m)=>trial(m,scalar));
const failed=rows.filter(r=>!r.exact);
const minimum=Math.min(...failed.map(r=>r.pixels));
const witness=failed.find(r=>r.pixels===minimum);
const totals=Array.from({length:6},(_,k)=>rows.filter(r=>r.pixels===k&&!r.exact).length);
assert.deepEqual(shelter(evolve(sources,ring.tick,97),0,2),received);
assert.deepEqual(trial(witness.mask,ring.tick),witness);
const contrasts=[];
for(const mask of [13,29]) {
  const part=fringe.filter((_,i)=>mask>>i&1);
  const input=join(clean,part);
  const center=17*80+17;
  const near=Array.from(input).filter(p=>Math.abs(p%80-17)<=1&&Math.abs(Math.floor(p/80)-17)<=1);
  const flipped=trial(mask,scalar,true);
  assert.deepEqual(trial(mask,ring.tick),rows[mask]);
  assert.deepEqual(trial(mask,ring.tick,true),flipped);
  contrasts.push({mask,near,centerAt98:scalar(input).has(center),flipped});
}
console.log(JSON.stringify({contrasts,fringe:fringe.map(p=>[p%80,Math.floor(p/80)]),
  failuresBySize:totals,liveWitness:witness,rows},null,2));
