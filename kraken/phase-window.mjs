// Run from root with node kraken/phase-window.mjs.
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Cortex,Sea} from '../docs/kraken/free.js';
import {nodes,N,donors} from './touch-donors.mjs';
const {lobes,a,b}=await donors();
const touched=structuredClone(a);
touched[60].touch[5][3]=1;
const src=readFileSync('docs/kraken/free.js','utf8');
const read='this.lobes[(i+j+8)%8].history[0]',term='const lateral = .09*';
assert.equal(src.split(read).length,2);
assert.equal(src.split(term).length,2);
const probe=src.replace(read,'this.message(i,(i+j+8)%8,'+read+')')
  .replace(term,'const lateral = this.current(i,id)+.09*');
const {Cortex:Probe}=await import('data:text/javascript;base64,'+Buffer.from(probe).toString('base64'));
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const amp=x=>2*Math.hypot(...[Math.sin,Math.cos].map(f=>
  mean(x.map((v,t)=>v*f(2*Math.PI*15*t/N)))));
const rms=(x,y)=>Math.sqrt(mean(x.map((v,t)=>(v-y[t])**2)));
const maxdiff=(x,y)=>Math.max(...x.map((v,t)=>Math.abs(v-y[t])));
const median=x=>x.slice().sort((a,b)=>a-b)[Math.floor(x.length/2)];
async function shifted(){
  const sea=new Sea(await load(),JSON.parse(readFileSync('docs/tentacle/tent.json')).xml[8],nodes);
  // One new food layout, same brain. Nobody steers during recording.
  sea.food.forEach(([x,y],i)=>sea.place(i,[x*.98-y*.2,y*.98+x*.2]));
  for(let t=0;t<N;t++)sea.step();
  const start=sea.save().lobes,inputs=[],jet=[];
  for(let t=0;t<N;t++){sea.step();inputs.push(sea.last);jet.push(sea.cmd.jet);}
  sea.close();
  return {start,inputs,jet};
}
function scan(inputs,start,check=false){
  const c=new Cortex(nodes);
  c.lobes=structuredClone(start);
  const snapshots=[],base=[],state=[];
  for(const s of inputs){
    snapshots.push(structuredClone(c.lobes));
    state.push(c.lobes[5].history[0][28]);
    base.push(c.step(s).jet);
  }
  function trial(k,mode='local',len=100,dose=1){
    const p=new Probe(nodes),jet=[];
    p.lobes=structuredClone(snapshots[k]);
    let t=k;
    p.current=(i,id)=>t===k && i===5 && id===28 && mode==='local'?-.09*dose:0;
    p.message=(i,j,v)=>{
      if(t!==k||i!==5||mode==='local')return v;
      const w=v.slice();
      w[28]-=dose*(mode==='split'?.5:Number(mode===j));
      return w;
    };
    for(;t<k+len;t++)jet.push(p.step(inputs[t]).jet);
    return jet;
  }
  const crossings=base.flatMap((v,t)=>v>.5 && base[t-1]<=.5?[t]:[]);
  const result={base,amplitude:amp(base),crossings};
  if(check){
    const ref=trial(95,'local',N-95);
    const old=JSON.parse(readFileSync('kraken/results/lateral.json'));
    assert(Math.abs(result.amplitude-old.touch.jet)<1e-10);
    result.wiring=[4,6,'split','local'].map(mode=>{
      const jet=trial(95,mode,N-95);
      const error=maxdiff(jet,ref);
      assert(error<1e-8);
      return {mode,error,amp:amp([...base.slice(0,95),...jet])};
    });
    result.dose=Array.from({length:21},(_,n)=>{
      const jet=trial(95,'local',N-95,n/20);
      return [n/20,amp([...base.slice(0,95),...jet])];
    });
  }
  const tests=crossings.filter(t=>t>99 && t<=N-100+3).slice(0,5);
  const rows=[];
  for(let k=60;k<=N-100;k++){
    const ref=base.slice(k,k+100),jet=trial(k);
    rows.push({k,before:state[k],rms:rms(jet,ref),late:rms(jet.slice(50),ref.slice(50))});
  }
  result.scan=rows;
  result.controls=[-5,-4,-3,-17].map(offset=>{
    const values=tests.map(t=>rows[t+offset-60].rms);
    return {offset,tests,values,median:values.length===5?median(values):null};
  });
  return result;
}
function crossover(k,alternate=b){
  const before=inputs=>{
    const c=new Cortex(nodes);
    c.lobes=structuredClone(lobes);
    for(const s of inputs.slice(0,k))c.step(s);
    return c.lobes;
  };
  const states=[before(touched),before(b)],results=[];
  for(const h of [0,1])for(const e of [0,1])for(const future of [0,1]){
    const replay=dose=>{
      const c=new Probe(nodes);
      c.lobes=structuredClone(lobes.map((_,i)=>({
        history:states[h][i].history,expected:states[e][i].expected
      })));
      c.message=(_i,_j,v)=>v;
      return [touched,alternate][future].slice(k,k+100).map((s,t)=>{
        c.current=(i,id)=>t===0 && i===5 && id===28?-.09*dose:0;
        return c.step(s).jet;
      });
    };
    const x=replay(0),y=replay(1);
    results.push({h,e,future,rms:rms(x,y),late:rms(x.slice(50),y.slice(50))});
  }
  return results;
}
const fresh=await shifted();
const out={touch:scan(touched,lobes,true),b:scan(b,lobes),fresh:scan(fresh.inputs,fresh.start)};
assert(maxdiff(out.fresh.base,fresh.jet)<1e-10);
for(const [k,v] of Object.entries(out))console.log(k,v.crossings,v.controls.map(x=>x.median));
console.log(out.touch.wiring);
out.crossovers={};
for(const k of [68,95,121,148]){
  const rows=out.crossovers[k]=crossover(k);
  assert(Math.abs(rows[0].rms-out.touch.scan[k-60].rms)<1e-10);
  assert(Math.abs(rows[7].rms-out.b.scan[k-60].rms)<1e-10);
  console.log(k,rows.map(r=>r.rms.toFixed(5)).join(' '));
}
// Which future signal distinguishes the sensitive hybrid?
out.future={};
for(const key of ['touch','pressure','eye','depletion','touch5','only53','except53']){
  const future=touched.map((s,t)=>{
    if(!['touch5','only53','except53'].includes(key))return {...s,[key]:b[t][key]};
    const touch=s.touch.map((row,i)=>row.map((v,j)=>{
      const pick=key==='touch5'?i===5:key==='only53'?i===5&&j===3:i!==5||j!==3;
      return pick?b[t].touch[i][j]:v;
    }));
    return {...s,touch};
  });
  out.future[key]=[68,95].map(k=>crossover(k,future)[1].rms);
  console.log(key,out.future[key]);
}
writeFileSync('kraken/results/phase-window.json',JSON.stringify(out,null,1)+'\n');
