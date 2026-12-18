// Matched branch assays. No branch or rollout writes to the training swimmer.
import {readFileSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import reader from '../mendel/kraken_arrivals.cjs';
import {Bank} from '../volumes/kraken_arrivals.mjs';
import {rates} from '../docs/kraken/forecast.js';
import mendel from '../mendel/kraken_rhythm.cjs';
import {Sea} from '../docs/kraken/free.js';
import {update} from '../docs/kraken/forecast.js';
import load from '../docs/tentacle/mujoco.js';

let attempts=0;
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=()=>{attempts++;throw Error('offline');};
const id=Number(process.argv[2]),seed=[11,29,47][id];
const json=p=>JSON.parse(readFileSync(p));
const parent={...json('kraken/results/rhythm-v1/genome.json'),seed};
const {nodes,plasticity:g}=mendel.read(parent);
const extra=process.argv[3]==='extra';
const banks=[1,4].map(reach=>new Bank(reader.read({version:1,parent,reach})));
assert.throws(()=>reader.read({version:1,parent,reach:1,map:[]}));

const mj=await load(),xml=json('docs/tentacle/tent.json').xml[8];
const main=new Sea(mj,xml,nodes,g),test=new Sea(mj,xml,nodes,g);
main.drive='arms';
const angle=[0,.37,-.29][id],a=Math.cos(angle),b=Math.sin(angle);
main.food.forEach(([x,z],i)=>main.place(i,[a*x-b*z,b*x+a*z]));
mj.mj_forward(main.m,main.d);
function kick(s,i,v){
  s.d.qvel[3+8*i]+=v;
  mj.mj_forward(s.m,s.d);
}
const speed=s=>s.sense().speed.map(v=>v[0]);
const ports=s=>s.brain.lobes.map(l=>l.learn[16]);
const weights=s=>ports(s).map(p=>p.weights.slice());
// Run the shipped one-step rule on copies of the root speed ports.
// With learning frozen the glands have no influence on these forecasts.
function rollout(s,x,mode){
  const copy=structuredClone(ports(s)).map(p=>({learn:[p]}));
  const options={...g,glands:null};
  for(let i=0;i<8;i++){
    const w=copy[i].learn[0].weights;
    if(mode==='local')w.fill(0,g.depth);

  }
  // Multiplication by three mod eight is its own inverse. Keep the ports
  // and weights attached to their own joint but read +/-3 instead of +/-1.
  const order=Array.from({length:8},(_,i)=>mode==='wrong'?3*i%8:i);
  const circuit=order.map(i=>copy[i]);
  const out=[];
  for(let h=0;h<8;h++){
    update(circuit,order.map(i=>[x[i]]),options,{freeze:true});
    x=copy.map(l=>l.learn[0].forecast);
    assert.ok(x.every(Number.isFinite));
    out.push(x);
  }
  return out;
}
function branch(snapshot,source,v){
  test.restore(snapshot);
  test.brain.cut={freeze:true,readOnly:true};
  const fixed=weights(test);
  kick(test,source,v);
  const x=[speed(test)],forecast=[],cortex=[],torque=[];
  for(let k=0;k<9;k++){
    if(k<2)forecast.push(Object.fromEntries(['learned','local','wrong'].map(m=>[m,rollout(test,x[k],m)])));
    test.step();
    if(k<2)assert.deepEqual(ports(test).map(p=>p.forecast),forecast[k].learned[0]);
    x.push(speed(test));
    cortex.push(test.brain.lobes.map(l=>l.history[0].slice()));
    torque.push(test.cmd.torque.map(r=>r.slice()));
  }
  assert.deepEqual(weights(test),fixed);
  return {x,forecast,cortex,torque};
}
const diff=(a,b)=>a.map((v,i)=>v-b[i]);
function first(seq,threshold){
  return Array.from({length:8},(_,j)=>{
    const t=seq.findIndex(row=>Math.abs(row[j])>threshold);
    return t<0?null:t*20;
  });
}
function compare(p,z,source,v,at){
  const dx=p.x.map((row,k)=>diff(row,z.x[k]));
  const arrivals={};
  for(const eps of [1e-9,.001,.01])arrivals['speed'+eps]=first(dx,eps);
  for(const key of ['cortex','torque']){
    const series=p[key].map((row,k)=>row.map((u,j)=>Math.max(...diff(u,z[key][k][j]).map(Math.abs))));
    arrivals[key]=first(series,1e-9);
  }
  const forecasts=p.forecast.map((f,i)=>Object.fromEntries(Object.keys(f).map(m=>[m,
    f[m].map((r,h)=>diff(r,z.forecast[i][m][h]))])));
  // Each tick can introduce a new speed change from at most one graph hop.
  forecasts[0].learned.forEach((row,h)=>row.forEach((val,j)=>{
    if(Math.min(Math.abs(source-j),8-Math.abs(source-j))>h+1)assert.equal(val,0);
  }));
  return {source,v,at,arrivals,dx,forecasts};
}
let rng=seed;
function draw(){rng=(Math.imul(1664525,rng)+1013904223)>>>0;return rng/4294967296;}
// Observe the velocity after each real substep. Keep MuJoCo unchanged.
let substeps=null;
const monitor=Object.create(mj);
Object.defineProperty(monitor,'mj_step',{value:(m,d)=>{
  mj.mj_step(m,d);
  if(substeps)substeps.push(Array.from({length:8},(_,i)=>d.qvel[3+8*i]));
}});
if(extra)test.mj=monitor;
function probe(snapshot,source,v,command){
  test.restore(snapshot);
  test.brain.cut={freeze:true,readOnly:true};
  kick(test,source,v);
  const x=speed(test);
  const predictions=command?null:{
    ring:banks[0].predict(x),full:banks[1].predict(x),wrong:banks[1].predict(x,true)
  };
  if(command)test.brain.step=()=>command;
  substeps=[];
  test.step();
  assert.equal(substeps.length,10);
  if(!command)assert.deepEqual(predictions.ring.direct[0],ports(test).map(p=>p.forecast));
  const result={sample:substeps,predictions,cmd:test.cmd};
  substeps=null;
  return result;
}
function extraPair(snapshot,i,v,t,sham){
  const kick=probe(snapshot,i,v),replay=probe(snapshot,i,v,sham.cmd);
  const series=p=>p.sample.map((row,k)=>diff(row,sham.sample[k]));
  const forecasts={};
  for(const name of ['ring','full','wrong']){
    for(const mode of ['direct','rollout']){
      forecasts[name+mode]=kick.predictions[name][mode].map((r,h)=>
        diff(r,sham.predictions[name][mode][h]));
    }
  }
  return {source:i,v,at:t,live:series(kick),replay:series(replay),forecasts};
}
const rows=[],checks=[];
for(let t=0;t<1200;t++){
  if(t%12===0)kick(main,Math.floor(draw()*8),draw()<.5?-.6:.6);
  if(extra){
    const x=speed(main),r=rates(main.brain.lobes,g);
    for(const bank of banks)bank.observe(x,r);
  }
  main.step();
  if(extra)assert.deepEqual(banks[0].cells.map(p=>p.heads[0].w),weights(main));
  if(![599,899,1199].includes(t))continue;
  const snapshot=main.save();
  if(extra){
    const control=probe(snapshot,0,0);
    for(let i=0;i<8;i++)for(const v of [-.9,.9])rows.push(extraPair(snapshot,i,v,t+1,control));
    checks.push({tick:t+1,weights:weights(main)});
    assert.deepEqual(main.save(),snapshot);
    continue;
  }
  const sham=branch(snapshot,0,0);
  assert.deepEqual(sham,branch(snapshot,0,0));
  for(let i=0;i<8;i++)for(const v of [-.9,.9]){
    const p=branch(snapshot,i,v);
    if(i===0&&v>0)assert.deepEqual(p,branch(snapshot,i,v));
    rows.push(compare(p,sham,i,v,t+1));
  }
  assert.deepEqual(main.save(),snapshot);
  checks.push({tick:t+1,weights:weights(main)});
}
main.close();test.close();assert.equal(attempts,0);
console.log(JSON.stringify({seed,angle,checks,rows}));
