// Run from the root with node kraken/effort.mjs. No change to the swimmer.
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Sea,Cortex} from '../docs/kraken/free.js';
const json = file=>JSON.parse(readFileSync(new URL('../docs/'+file+'.json',import.meta.url)));
const nodes=json('kraken/birth').nodes;
const sea=new Sea(await load(),json('tentacle/tent').xml[8],nodes);
const N=400, mean=a=>a.reduce((x,y)=>x+y,0)/a.length;
const cells=(brain,k)=>brain.lobes.map(l=>l.history[0][k]);
const previous=JSON.parse(readFileSync('kraken/results/quiet.json','utf8'));
const tape=[],fixed=[],matched=[],out={};
for(let t=0;t<N;t++)sea.step();
const start=sea.save();
function record(b,c){
  const r={jet:c.jet,torque:mean(c.torque.flat()),suction:mean(c.suck.flat())};
  for(const k of [25,28,4,27,23])r['c'+k]=mean(cells(b,k));
  return r;
}
function stats(rows){
  const r={};
  for(const key of Object.keys(rows[0])){
    const x=rows.map(row=>row[key]),m=mean(x);
    const amp=k=>2*Math.hypot(...[Math.sin,Math.cos].map(f=>
      mean(x.map((v,i)=>(v-m)*f(2*Math.PI*k*i/N)))));
    const spectrum=Array.from({length:N/2},(_,i)=>amp(i+1));
    const peak=Math.max(...spectrum);
    r[key]={atPulse:amp(15),peak,hz:(spectrum.indexOf(peak)+1)/8,sd:Math.sqrt(mean(x.map(v=>(v-m)**2)))};
  }
  return r;
}
const ref=[];
for(let t=0;t<2*N;t++){
  sea.step();
  if(t<N)tape.push(sea.last);
  ref.push(record(sea.brain,sea.cmd));
}
out.live=[stats(ref.slice(0,N)),stats(ref.slice(N))];
const variants=['motion','both','direct','network','delay13'];
function run(mode,frozen,inputs=fixed){
  sea.restore(start);
  const a=sea.brain, step=a.step.bind(a), b=new Cortex(nodes);
  b.lobes=structuredClone(start.lobes);
  const rows=[];
  for(let t=0;t<(frozen?N:2*N);t++){
    const evaluate=s=>{
      const v={...s};
      if(t<N){
        for(const key of ['turn','angle','speed'])v[key]=tape[t][key];
        if(!frozen && mode==='motion')fixed.push(v);
        if(!frozen && mode==='both')matched.push(v);
      }
      const effort=t<N?tape[(t+N-(mode==='delay13'?13:0))%N].effort:v.effort;
      const useNet=t<N && ['both','network','delay13'].includes(mode);
      const cmd=step({...v,effort:useNet?effort:v.effort});
      // Cell 27 has no incoming edges from other cell types. A twin
      // supplies only its alternate activity, with its own local history.
      if(t<N && ['direct','network'].includes(mode)){
        b.step({...v,effort:useNet?v.effort:effort});
        const other=cells(b,27);
        cmd.jet=mean(cells(a,25).map((x,i)=>Math.abs(x-other[i])/2));
      }
      rows.push(record(a,cmd));
      if(!frozen && t<N && ['motion','both'].includes(mode))
        assert.equal(cmd.jet,previous[mode==='motion'?'motionTape':'motionEffort'].jet[t]);
      return {...cmd,torque:cmd.torque.map(row=>row.map(()=>0))};
    };
    if(frozen)evaluate(inputs[t]);
    else { a.step=evaluate; sea.step(); assert.equal(sea.power,1); }
  }
  return rows;
}
assert.equal(nodes[27].inputs.length,0);
for(const mode of variants){
  const rows=run(mode,false);
  out[mode]=[stats(rows.slice(0,N)),stats(rows.slice(N))];
  console.log(mode,out[mode].map(s=>[s.jet.atPulse,s.c25.atPulse,s.jet.hz]));
}
const locked=Object.fromEntries(variants.map(m=>[m,run(m,true)]));
for(let t=0;t<N;t++)for(const key of Object.keys(locked.motion[t])){
  if(key==='jet')continue;
  assert.equal(locked.direct[t][key],locked.motion[t][key]);
  assert.equal(locked.network[t][key],locked.both[t][key]);
}
out.fixed=Object.fromEntries(variants.map(m=>[m,stats(locked[m])]));
// Change one remaining channel at a time between two recorded worlds.
out.swaps={};
for(const key of ['eye','touch','pressure','depletion','hunger','all']){
  const swap=(a,b)=>a.map((s,t)=>key==='all'?b[t]:{...s,[key]:b[t][key]});
  const into=run('both',true,swap(fixed,matched));
  const away=run('both',true,swap(matched,fixed));
  out.swaps[key]={into:stats(into),away:stats(away)};
  console.log(key,out.swaps[key].into.jet.atPulse,out.swaps[key].away.jet.atPulse);
  if(key==='all')assert.deepEqual(stats(into),out.both[0]);
}
sea.close();
writeFileSync('kraken/results/effort.json',JSON.stringify(out,null,1)+'\n');
