// Isolate only messages sent by lobe 5. Never edit the original swimmer.
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {Cortex} from '../docs/kraken/free.js';
import {nodes,N,donors} from './touch-donors.mjs';
const {lobes,a}=await donors();
const source=readFileSync('docs/kraken/free.js','utf8');
const read='this.lobes[(i+j+8)%8].history[0]';
assert.equal(source.split(read).length,2);
const probe=source.replace(read,'this.message(i,(i+j+8)%8,'+read+')');
const {Cortex:Probe}=await import('data:text/javascript;base64,'+Buffer.from(probe).toString('base64'));
const touch=structuredClone(a);
assert.equal(touch[60].touch[5][3],0);
touch[60].touch[5][3]=1;
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const amp=x=>2*Math.hypot(...[Math.sin,Math.cos].map(f=>
  mean(x.map((v,t)=>v*f(2*Math.PI*15*t/N)))));
const brain=Type=>Object.assign(new Type(nodes),{lobes:structuredClone(lobes)});
const old=JSON.parse(readFileSync('kraken/results/touch-switch.json')).traces;
function donor(inputs,trace){
  const c=brain(Cortex),messages=[];
  for(const [t,s] of inputs.entries()){
    messages.push(c.lobes.map(l=>l.history[0]));
    const cmd=c.step(s);
    assert(Math.abs(cmd.jet-trace.jet[t])<1e-7);
    c.lobes.forEach((l,i)=>assert(Math.abs(l.history[0][25]-trace.cells[t][i])<1e-7));
  }
  return messages;
}
const base=donor(a,old.null),changed=donor(touch,old[60]);
function run(inputs,route,check=null){
  const c=brain(Probe),jet=[],cells=[];
  let t=0;
  c.message=(to,from,v)=>route(t,to,from,v);
  for(;t<N;t++){
    if(check)for(let i=0;i<8;i++)assert.deepEqual(c.lobes[i].history[0],check[t][i]);
    jet.push(c.step(inputs[t]).jet);
    cells.push(c.lobes.map(l=>l.history[0][25]));
  }
  const amps=lobes.map((_,i)=>amp(cells.map(x=>x[i])));
  return {jet:amp(jet),sender:amps[5],others:mean(amps.filter((_,i)=>i!==5)),amps,
    late:amp(jet.map((v,k)=>k>=200?v:0))*2};
}
const pass=(t,i,j,v)=>v;
const out={base:run(a,pass,base),touch:run(touch,pass,changed)};
const relay=(when,side=null)=>run(a,(t,i,j,v)=>j!==5?v:
  (when(t)&&(side===null||side===i)?changed:base)[t][j]);
out.block=run(touch,(t,i,j,v)=>j===5?base[t][5]:v);
out.blockReturn=run(touch,(t,i,j,v)=>i===5?base[t][j]:v);
out.all=relay(()=>true);
out.left=relay(()=>true,4);
out.right=relay(()=>true,6);
assert.deepEqual(out.block.others,out.base.others);
assert.deepEqual(out.all.others,out.touch.others);
for(const [k,r] of Object.entries(out))console.log(k,r.jet,r.sender,r.others);
out.prefix=[];
for(let n=0;n<=100;n++){
  const r=relay(t=>t<61+n);
  out.prefix.push([n,r.jet,r.others,r.sender]);
}
out.single=[];
for(let k=61;k<161;k++){
  const r=relay(t=>t===k);
  out.single.push([k,r.jet,r.others,r.sender]);
}
// Unlike prefix, relinquish the wire instead of imposing baseline later.
out.release=[];
for(let n=0;n<=100;n++){
  const r=run(a,(t,i,j,v)=>j===5 && t<61+n?changed[t][5]:v);
  out.release.push([n,r.jet,r.others,r.sender]);
}
out.interrupt=[];
for(let k=61;k<161;k++){
  const r=run(touch,(t,i,j,v)=>i===5 && t===k?base[t][j]:v);
  out.interrupt.push([k,r.jet,r.others,r.sender]);
}
out.cutAt=[];
for(let k=61;k<N;k+=10){
  const r=run(touch,(t,i,j,v)=>i===5 && t>=k?base[t][j]:v);
  out.cutAt.push([k,r.jet,r.others,r.sender]);
}
out.channel=[];
for(let k=0;k<32;k++){
  const r=run(touch,(t,i,j,v)=>{
    if(i!==5)return v;
    const mixed=v.slice();
    mixed[k]=base[t][j][k];
    return mixed;
  });
  out.channel.push([k,r.jet,r.others,r.sender]);
}
// Follow up on the three most sensitive individual receive times.
out.pins=[];
for(const tick of [70,95,97])for(const side of [4,6,null])for(let k=0;k<32;k++){
  const swap=(inputs,donor)=>run(inputs,(t,i,j,v)=>{
    if(t!==tick||i!==5||(side!==null&&j!==side))return v;
    const mixed=v.slice();
    mixed[k]=donor[t][j][k];
    return mixed;
  });
  const loss=swap(touch,base),gain=swap(a,changed);
  out.pins.push([tick,side,k,loss.jet,gain.jet]);
}
out.dose=[];
for(const [tick,k] of [[70,28],[95,28],[97,4]])for(const side of [4,6]){
  const original=changed[tick][side][k],replacement=base[tick][side][k];
  const jet=Array.from({length:11},(_,n)=>run(touch,(t,i,j,v)=>{
    if(t!==tick||i!==5||j!==side)return v;
    const mixed=v.slice();
    mixed[k]=original+n/10*(replacement-original);
    return mixed;
  }).jet);
  out.dose.push({tick,k,side,original,replacement,jet});
}
writeFileSync('kraken/results/lateral.json',JSON.stringify(out,null,1)+'\n');
