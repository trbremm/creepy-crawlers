const assert=require('node:assert/strict');
const Winding=require('../docs/bolt/winding.js');
const {wave,hunt}=require('../docs/bolt/thumper.js');
const tau=2*Math.PI;
const bins=[8,9,10,11,12];
const strength=({i,q})=>Math.hypot(i,q);
function check(samples,hz) {
  const forward=new Winding(hz), reverse=new Winding(-hz);
  let worst=0;
  samples.forEach((v,t)=>{
    forward.tick(v); reverse.tick(v);
    const {i,q}=forward.read(), mirror=reverse.read();
    assert.equal(i,mirror.i);
    assert.equal(q+mirror.q,0);
    let a=0,b=0;
    for(let n=Math.max(0,t-49);n<=t;n++) {
      const angle=tau*hz*(t-n)/50;
      a+=samples[n]*Math.cos(angle)/25;
      b+=samples[n]*Math.sin(angle)/25;
    }
    worst=Math.max(worst,Math.hypot(i-a,q-b));
  });
  assert(worst<1e-11);
  const result=forward.read();
  for(let n=0;n<50;n++) forward.tick(0);
  assert.equal(strength(forward.read()),0);
  return result;
}
const pair=Array.from({length:100},(_,t)=>Math.cos(tau*8*t/50)+.6*Math.cos(tau*12*t/50+.3));
const out=bins.map(k=>strength(check(pair,k)));
out.forEach((v,i)=>assert(Math.abs(v-[1,0,0,0,.6][i])<1e-10));
assert(strength(check(pair,0))<1e-10);
// Two reflections restore the winding. A swap of equal real inputs
// between opposite windings must swap the readouts.
for (const sign of [1,-1]) {
  const normal=check(pair,8*sign);
  const once=check(pair,-8*sign);
  const twice=check(pair,-(-8*sign));
  assert.deepEqual(twice,normal);
  assert.equal(once.q,-normal.q);
  assert.equal(strength(once),strength(normal));
}
console.log('8 + 12 Hz',out);
for(const offset of [-.05,0,.05]) {
  const source=wave([.6,.75],'flat',{offset});
  const x=Array.from({length:100},(_,n)=>source([1,.75],n/50));
  const gains=bins.map(k=>strength(check(x,k)));
  console.log(10+offset,'Hz',gains.map(v=>v.toFixed(3)));
  assert.equal(bins[gains.indexOf(Math.max(...gains))],10);
}
const live=wave([.51,.44],'flat',{offset:-.05,changeAt:17});
const short=hunt(live,'phase','adaptive',13);
const full=hunt(live,'phase','adaptive',13,true);
assert.deepEqual(short.stops,full.stops);
assert.equal(full.frames.at(-1).bands.length,5);
