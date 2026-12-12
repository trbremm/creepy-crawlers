import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {address,upward,route,warningPorts} from '../docs/bolt/recall/curved.js';
import model from '../docs/bolt/recall/terrain-or.js';
import core from './terrain-router.mjs';
const require=createRequire(import.meta.url);
const {measureSymbols}=require('../energy/probe.js');
const {pruneUnits}=require('../energy/prune.js');
const range=n=>Array.from({length:n},(_,i)=>i);
const all=range(31), bits=m=>range(16).map(i=>(m>>i)&1);
const target=m=>[65535,15,240,3840,61440].map(mask=>Number(Boolean(m&mask)));
const signs=logits=>logits.map(x=>Number(x>0));
let worst=0;
for(const [m,ref] of Object.entries(model.reference)){
  const y=upward(bits(m),all);
  worst=Math.max(worst,...y.map((v,i)=>Math.abs(v-ref[i])));
}
assert.ok(worst<1e-10);
const patterns=[0,65535];
for(let i=0;i<16;i++){
  patterns.push(1<<i);
  for(let j=0;j<i;j++)patterns.push((1<<i)|(1<<j));
}
const trials=patterns.map(m=>({target:target(m),full:upward(bits(m),all)}));
const groups=[warningPorts,[1,2],range(8).map(i=>7+i),range(16).map(i=>15+i)];
const circuit={units:groups.map((ports,id)=>({ports,id,prunable:true}))};
for(const width of [.0625,.125]){
  const audit=({units})=>{
    const ports=units.flatMap(u=>u.ports);
    const observed=trials.map(({full})=>ports.map(i=>Math.round(full[i]/width)).join(','));
    const valid=warningPorts.every(i=>ports.includes(i)) &&
      trials.every(({full,target})=>signs(warningPorts.map(i=>full[i])).every((v,k)=>v===target[k]));
    return {valid,jointLeakedBits:measureSymbols(trials,observed).leakedBits};
  };
  const result=pruneUnits(circuit,audit,m=>m.valid);
  assert.deepEqual(result.circuit.units.flatMap(u=>u.ports),warningPorts);
  console.log({width,before:result.before,after:result.after});
}
// New masks after selecting the cuts. Compare raw outputs, held inputs,
// a small disturbance and a switch after the opposite input settled.
let peak=0,end=0,lateMisses=0,margin=Infinity;
const fresh=range(128).map(i=>(31717*i+9973)&65535);
for(const m of [...patterns,...fresh]){
  const x=bits(m), y=upward(x), history=[];
  const raw=upward(x,all,24,null,h=>history.push(h.slice()));
  assert.deepEqual(y,warningPorts.map(i=>raw[i]));
  assert.deepEqual(signs(y),target(m));
  margin=Math.min(margin,...y.map(Math.abs));
  assert.deepEqual(signs(upward(x,warningPorts,44)),target(m));
  const initial=Float64Array.from(range(248),i=>.001*Math.sin(i+m));
  const norm=Math.hypot(...initial);
  const disturbed=upward(x,warningPorts,24,initial,(h,t)=>{
    const gain=Math.hypot(...h.map((v,i)=>v-history[t][i]))/norm;
    peak=Math.max(peak,gain);
    end=t===23?Math.max(end,gain):end;
  });
  assert.deepEqual(signs(disturbed),target(m));
  let previous;
  upward(bits(~m),all,24,null,h=>previous=h);
  if(signs(upward(x,warningPorts,24,previous)).some((v,i)=>v!==target(m)[i]))lateMisses++;
  assert.deepEqual(upward(x),y); // Separate calls always start cold.
}
assert.ok(end<1);
console.log({worst,peak,end,margin,lateMisses,masks:patterns.length+fresh.length});
const addresses=range(128), sequence=[...addresses,...addresses.toReversed(),...addresses.map(i=>i^85)];
assert.deepEqual(route(core,sequence),sequence);
assert.deepEqual(route(core,sequence,true),[]);
assert.deepEqual(route(core,[127,0,127]),[127,0,127]);
for(let row=0;row<6;row++){
  const ids=addresses.map(i=>address([((i%32)+.5)/16,(row*4+Math.floor(i/32)+.5)/16]));
  assert.deepEqual(ids.toSorted((a,b)=>a-b),addresses);
  assert.deepEqual(route(core,ids),ids);
}
const edges=model.edges.map(row=>row.length/2);
const total=edges.reduce((a,b)=>a+b);
const saved=edges.reduce((s,n,i)=>s+(warningPorts.includes(i>>3)?0:n),0);
console.log({edges:total,saved,updatesSaved:208,readsSaved:26});
function time(fn){
  const samples=[];
  for(let i=0;i<9;i++){
    const t=performance.now();
    fn();
    samples.push(performance.now()-t);
  }
  return samples.sort((a,b)=>a-b)[4].toFixed(2);
}
console.log('median ms for 128 queries, separate and pipelined',
  time(()=>addresses.forEach(i=>route(core,[i]))),time(()=>route(core,addresses)));
console.log('median ms for 128 upward passes, full and cut',
  time(()=>fresh.forEach(m=>upward(bits(m),all))),time(()=>fresh.forEach(m=>upward(bits(m)))));
