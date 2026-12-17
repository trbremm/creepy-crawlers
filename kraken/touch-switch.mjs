// node kraken/touch-switch.mjs from root. A and B differ in touch only
// within each comparison. Test the reverse on donor B's own background.
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {Cortex} from '../docs/kraken/free.js';
import {nodes,N,donors} from './touch-donors.mjs';
const {lobes,a,b}=await donors();
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const amplitude=x=>2*Math.hypot(...[Math.sin,Math.cos].map(f=>
  mean(x.map((v,t)=>v*f(2*Math.PI*15*t/N)))));
const differences=[];
for(let i=0;i<8;i++)for(let j=0;j<8;j++){
  const ticks=[];
  for(let t=0;t<N;t++)if(a[t].touch[i][j]!==b[t].touch[i][j])ticks.push(t);
  if(ticks.length)differences.push({i,j,ticks});
}
function run(base,edits=[],select=()=>true,trace=null){
  const brain=new Cortex(nodes);
  brain.lobes=structuredClone(lobes);
  const x=base.map(s=>({...s,touch:s.touch.map(row=>row.slice())}));
  for(const {i,j,ticks} of edits)for(const t of ticks)
    if(select(t,i,j))x[t].touch[i][j]^=1;
  const cells=[],jet=[];
  for(const s of x){
    jet.push(brain.step(s).jet);
    cells.push(brain.lobes.map(l=>l.history[0][25]));
  }
  if(trace)Object.assign(trace,{cells,jet});
  const amps=lobes.map((_,i)=>amplitude(cells.map(row=>row[i])));
  const combined=amplitude(cells.map(mean));
  return {jet:amplitude(jet),combined,amps,individual:mean(amps),coherence:combined/mean(amps)};
}
const pair=(edits,select)=>[run(a,edits,select),run(b,edits,select)];
const out={differences,base:pair([]),all:pair(differences),arms:{},segments:{}};
const old=JSON.parse(readFileSync('kraken/results/effort.json'));
for(const [r,v] of [[out.base[0],old.fixed.both],[out.base[1],old.both[0]],
  [out.all[0],old.swaps.touch.into],[out.all[1],old.swaps.touch.away]])
  assert(Math.abs(r.jet-v.jet.atPulse)<1e-12);
for(const i of new Set(differences.map(d=>d.i)))
  out.arms[i]=pair(differences.filter(d=>d.i===i));
for(const d of differences)out.segments[d.i+'_'+d.j]=pair([d]);
for(const [key,r] of Object.entries({base:out.base,all:out.all,...out.arms,...out.segments}))
  console.log(key,r.map(s=>[s.jet,s.combined,s.individual,s.coherence].map(v=>v.toFixed(3)).join(' ')).join(' / '));
// Exploratory follow-up on the strongest segment, selected above.
const target=differences.find(d=>d.i===5 && d.j===3);
out.single=target.ticks.map(t=>[t,a[t].touch[5][3],...pair([{...target,ticks:[t]}]).map(s=>s.jet)]);
const one=(i,j,t=60)=>[{i,j,ticks:[t]}];
out.map=lobes.map((_,i)=>lobes.map((_,j)=>run(a,one(i,j)).jet));
out.traces={};
for(const t of [null,59,60,61]){
  const trace=out.traces[String(t)]={};
  run(a,t===null?[]:one(5,3,t),undefined,trace);
  trace.cells=trace.cells.map(row=>row.map(v=>+v.toFixed(7)));
  trace.jet=trace.jet.map(v=>+v.toFixed(7));
}
writeFileSync('kraken/results/touch-switch.json',JSON.stringify(out,null,1)+'\n');
