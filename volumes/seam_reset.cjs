/* node volumes/seam_reset.cjs */
const {threshold,oscillator,B,A,tips,translate,mean,trial}=require('./seam_listen.cjs');
const {mask,advance,N,size}=require('./seam_particle.cjs');
const {X,taps}=require('./seam_dialogue.cjs');
const {at}=require('../docs/volume/fringe-life.js');
const assert=require('node:assert/strict');
const outside=Array.from({length:size},(_,i)=>i).filter(i=>!A.includes(i)&&!B.includes(i));
const count=(c,region)=>region.reduce((n,i)=>n+c[i],0);
const shift=(a,b)=>a.findIndex((v,i)=>v!==b[i]);
function run(mode,kick='',when=480,limit=threshold,offset=0,mirror=false,end=1248){
  // The replay receiver has no A cells. Only the recorded phase enters.
  const live=mode==='live',v=translate(oscillator[0]),u=oscillator[offset];
  const cols=mirror?tips.map(i=>at(N-1-i%N,i/N|0)):tips;
  const src=i=>mirror?at(N-1-i%N,i/N|0):i;
  let s={cells:v.cells.map((_,i)=>v.cells[src(i)]|(live?u.cells[src(i)]:0)),
    phase:v.phase.map((_,i)=>v.phase[src(i)]+(live?u.phase[src(i)]:0))};
  const aa=A.map(src),bb=B.map(src),empty=outside.map(src);
  const a=[],b=[],h=[];
  let margin=Infinity;
  for(let t=0;t<end;t++){
    if(t===when && kick){
      for(const i of kick==='A'?taps(X).map(src):cols)s.cells[i]^=1;
    }
    const m=mask(s.phase);
    const phase=(offset+t+(t>=when && mode==='shift'?1:0))%3;
    const remote=live?null:t<when||['shift','replay'].includes(mode)?oscillator[phase].phase:mode==='mean'?mean:null;
    if(remote)for(const i of bb)m[i]=Math.cos(s.phase[i]+remote[src(i)])>=0;
    for(const i of cols){
      const value=s.phase[i]+(remote?remote[src(i)]:0);
      m[i]=value<=limit;
      margin=Math.min(margin,Math.abs(value-limit));
    }
    h.push(s.phase[cols[0]]+(remote?remote[src(cols[0])]:0));
    a.push(live?count(s.cells,aa):phase===0?6:8);
    b.push(count(s.cells,bb));
    assert(!empty.some(i=>s.cells[i]));
    s=advance(s,m);
  }
  return {a,b,h,margin};
}
function lastMismatch(r){
  return r.b.findLastIndex((x,i)=>x!==r.a[i]);
}
function summary(r){
  return [r.a.slice(-9).join(''),r.b.slice(-9).join(''),lastMismatch(r),r.margin.toExponential(3)].join(' ');
}
const base=run('live');
console.log('A tail / B tail / last mismatch / threshold margin');
console.log('baseline',summary(base));
for(const [k,t] of [['A',480],['A',481],['B',480],['B',481]]){
  const r=run('live',k,t);
  console.log(k,t,summary(r),'first field and B change',shift(base.h,r.h),shift(base.b,r.b));
  if(k==='A'&&t===481){
    const flipped=run('live',k,t,threshold,0,true);
    assert.deepEqual(flipped.b,r.b);
    assert.deepEqual(flipped.a,r.a);
    console.log('reflected match');
  }
}
for(const mode of ['mean','cut','replay','shift']){
  for(const k of ['', 'B']){
    const r=run(mode,k,481);
    console.log(mode,k||'none',summary(r));
  }
}
for(const delta of [-1e-6,-1e-8,0,1e-8,1e-6]){
  const tails=[];
  for(let off=0;off<3;off++){
    const r=run('live','',480,threshold+delta,off,false,480);
    tails.push([r.b.slice(-6).join(''),lastMismatch(r)]);
  }
  console.log('bias',delta,'three offsets',JSON.stringify(tails));
}
