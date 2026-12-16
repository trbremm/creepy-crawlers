'use strict';
// Run from the repository root with node sphero/directional-taps.cjs
const assert = require('node:assert/strict');
const E = require('../docs/bolt/tapear.js');
const W = require('../docs/bolt/tapear-weights.js').mix;
const dirs = E.sphere(16, 716);
const compare = process.argv.includes('--peak');
const headings = Array.from({length:8}, (_,i)=>i);
const unit = v => { const n = Math.hypot(...v) || 1; return v.map(x=>x/n); };
const square = x => x*x;
function recording(kind, interval, seed, side) {
  const a = side*Math.PI/4, u = [Math.cos(a), Math.sin(a), 0];
  // Assumptions, not a contact solver. Same noise, strength, clock and
  // rock decay for all eight bearings. Hard twin except for cadence and pose.
  return E.record(['hum','quiet'].includes(kind) ? kind : 'single', 1, seed, {interval,
    motion(j,s,A,ring,rock) {
      if (kind === 'shell') return -u[j]*(A*Math.exp(-s/.018)+rock);
      if (j === 2) return ring;
      const gain = kind==='grain' && j===1 ? .2 : 1;
      return kind === 'vertical' ? 0 : -u[j]*rock*gain;
    }
  });
}
function features(kind, interval, seed, side, horizontal = kind==='horizontal') {
  const {rows} = recording(kind,interval,seed,side);
  const {x,dt,quietCount:q} = E.ownUnits(rows);
  // Offline alignment, no access to true onset. Include misses.
  let peak = q;
  const size = horizontal
    ? ([a,b])=>Math.hypot(a,b) : v=>Math.hypot(...v);
  for(let i=q+1;i<x.length;i++) if(size(x[i])>size(x[peak])) peak=i;
  let field;
  const p = E.hear(W,x.slice(0,peak+1),dt.slice(0,peak+1),dirs,(i,h)=>{
    if(i===peak) field = h.flatMap(v=>Array.from(v));
  });
  const raw = unit(x[peak]);
  return {raw,field:unit(field),pooled:[p[peak]],
    rawAxis:unit(raw.flatMap(v=>raw.map(w=>v*w))), fieldAxis:unit(field.map(square))};
}
function fit(train,key) {
  const n = key.endsWith('Axis') ? 4 : 8;
  const means = Array.from({length:n},(_,i)=>{
    const vs = train.filter(r=>r.side%n===i).map(r=>r[key]);
    const mean = vs[0].map((_,j)=>vs.reduce((s,v)=>s+v[j],0)/vs.length);
    return key==='pooled' ? mean : unit(mean);
  });
  return r=>{
    const d = means.map(m=>m.reduce((s,v,j)=>s+square(v-r[key][j]),0));
    return d.indexOf(Math.min(...d));
  };
}
function score(train,test,key) {
  const predict=fit(train,key), n=key.endsWith('Axis') ? 4 : 8;
  return test.filter(r=>predict(r)===r.side%n).length/test.length;
}
function run(interval,base) {
  const result = {};
  for(const kind of compare ? ['floor','horizontal'] : ['shell','floor','vertical']) {
    const worlds = Array.from({length:24},(_,i)=>{
      const seed = base+i;
      const rows = headings.map(side=>({side,...features(kind,interval,seed,side)}));
      if(kind==='vertical') for(const r of rows) assert.deepEqual(r.raw,rows[0].raw);
      return rows;
    });
    const train=worlds.slice(0,8).flat(), test=worlds.slice(8).flat();
    function exam(rows) {
      return Object.fromEntries(['raw','field','pooled','rawAxis','fieldAxis'].map(k=>[k,score(train,rows,k)]));
    }
    result[kind]=exam(test);
    if(kind==='floor' && !compare) {
      // Keep calibration fixed. Each observation is compatible with either
      // source if the floor can reverse the horizontal response.
      result.ambiguous=exam(test.flatMap(r=>[r,{...r,side:(r.side+4)%8}]));
      assert.equal(result.ambiguous.fieldAxis,result.floor.fieldAxis);
      assert(result.ambiguous.raw<=.5 && result.ambiguous.field<=.5);
    }
    if(kind==='vertical') for(const [k,v] of Object.entries(result[kind]))
      assert.equal(v,k.endsWith('Axis') ? .25 : .125);
  }
  return {interval,base,result};
}
module.exports={headings,recording,features,fit};
if(require.main===module){
const runs=[];
for(const interval of [.02,.1]) for(const base of compare ? [61000,71000,81000] : [31000,41000,51000]){
  runs.push(run(interval,base));
  console.error('finished',interval,base);
}
console.log(JSON.stringify(runs,null,2));
}

