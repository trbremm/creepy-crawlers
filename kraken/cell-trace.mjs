// node kraken/cell-trace.mjs
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Sea,Cortex} from '../docs/kraken/free.js';
import {nodes} from './touch-donors.mjs';
const json=p=>JSON.parse(readFileSync(p));
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes);
const {rises}=json('kraken/results/relative-phase.json')[0];
const snapshots=[],senses=[],rows=[];
const send=[4,6], saved=JSON.stringify(nodes);
for(let t=0;t<rises[6]+10;t++){
  if(t>=rises[0])snapshots[t]=sea.save();
  sea.step();
  senses[t]=sea.last;

}
sea.close();
const prior=json('kraken/results/tip-pairing.json');
const stats={},example={},norm=x=>Math.hypot(...x.flat());
const sub=(x,y)=>x.map((v,i)=>v-y[i]);
const diff=(a,b)=>a.map((x,n)=>sub(x,b[n]));
const matrix=()=>Array.from({length:10},()=>Array(32).fill(0));
const steps=Array.from({length:10},(_,i)=>i);
for(let t=rises[0];t<rises[6];t++){
  const tape=send.map(i=>steps.map(n=>snapshots[t+n].lobes[i].history[0]));
  function run(a,b,signals){
    const c=new Cortex(nodes);
    c.lobes=structuredClone(snapshots[t].lobes);
    const field=[],motor=[],out=[[],[]];
    for(const n of steps){
      send.forEach((i,k)=>{
        if(signals){
          const msg=tape[k][n].map((v,j)=>v+(signals[k]?.[n][j]??0));
          c.lobes[i].history[0]=msg;
        }
        out[k].push(c.lobes[i].history[0]);
      });
      const s=senses[t+n],touch=s.touch.map(x=>x.slice());
      if(!n&&a)touch[4][a]=1;
      if(!n&&b)touch[6][b]=1;
      motor.push(c.step({...s,touch}).torque[5]);
      field.push(c.lobes[5].history[0]);
    }
    return {field,motor,out};
  }
  const base=run(0,0);
  const solo=send.map((i,k)=>[7,6].map(id=>run(k?0:id,k?id:0)));
  const signals=solo.map((pair,k)=>pair.map(x=>diff(x.out[k],tape[k])));
  const target=Math.min(...signals.flat().map(norm));
  function record(name,A,B,AB){
    const s=stats[name]??={count:0,ratio:0,solo:0,paired:0,meanInputNorm:0,first:{},peak:{},error:matrix(),local:matrix(),inherited:matrix(),response:matrix(),joint:Array(8).fill(0)};
    s.count++;
    const single=[A,B].map(x=>norm(diff(x.motor,base.motor)));
    const paired=[B,A].map(x=>norm(diff(AB.motor,x.motor)));
    if(name==='natural'){
      const ref=prior.find(r=>r.t===t&&r.a===7&&r.b===7);
      single.forEach((v,i)=>assert(Math.abs(v/Math.sqrt(80)-ref.solo[i])<1e-12));
      paired.forEach((v,i)=>assert(Math.abs(v/Math.sqrt(80)-ref.paired[i])<1e-12));
    }
    for(let i=0;i<2;i++){
      s.ratio+=paired[i]/single[i]/2;
      s.solo+=single[i]/2/Math.sqrt(80);
      s.paired+=paired[i]/2/Math.sqrt(80);
    }
    let peak=0,where='none',first='none';
    for(const n of steps){
      const err=sub(sub(AB.motor[n],B.motor[n]),sub(A.motor[n],base.motor[n]));
      err.forEach((v,i)=>s.joint[i]+=v*v);
      for(let j=0;j<32;j++){
        const [o,x,y,z]=[base,A,B,AB].map(r=>r.field[n][j]);
        const d=z-x-y+o;
        const ideal=Math.tanh(Math.atanh(x)+Math.atanh(y)-Math.atanh(o));
        assert(Number.isFinite(ideal));
        s.error[n][j]+=d*d;
        s.inherited[n][j]+=(z-ideal)**2;
        s.local[n][j]+=(ideal-x-y+o)**2;
        s.response[n][j]+=((x-o)**2+(y-o)**2)/2;
        if(Math.abs(d)>1e-10&&first==='none')first=(n+1)+'/'+j;
        if(Math.abs(d)>peak){peak=Math.abs(d);where=(n+1)+'/'+j;}
      }
    }
    s.first[first]=(s.first[first]??0)+1;
    s.peak[where]=(s.peak[where]??0)+1;
    if(t===573)example[name]=[base,A,B,AB].map(({field,motor})=>({field,motor}));
  }
  record('natural',solo[0][0],solo[1][0],run(7,7));
  for(const mode of ['raw','matched',.1,.4,.8]){
    const input=signals.map(pair=>pair.map((sig,k)=>{
      if(mode==='raw')return sig;
      if(mode==='matched'){
        const scale=target/norm(sig);
        const x=sig.map(row=>row.map(v=>v*scale));
        assert(Math.abs(norm(x)-target)<1e-12);
        return x;
      }
      const x=matrix(); x[1][7-k]=-mode;
      return x;
    }));
    const replay=(i,j)=>run(0,0,[input[0][i],input[1][j]]);
    const left=[0,1].map(i=>replay(i,-1)),right=[0,1].map(j=>replay(-1,j));
    for(const [i,j] of [[0,0],[1,1],[0,1],[1,0]]){
      const name=mode+'-'+(7-i)+(7-j);
      record(name,left[i],right[j],replay(i,j));
      stats[name].meanInputNorm+=(norm(input[0][i])+norm(input[1][j]))/2;
    }
  }
}
assert.equal(JSON.stringify(nodes),saved);
for(const [name,s] of Object.entries(stats)){
  assert.equal(s.count,160);
  for(const k of ['ratio','solo','paired','meanInputNorm'])s[k]/=s.count;
  for(const m of [s.error,s.local,s.inherited,s.response])for(const row of m)row.forEach((v,i)=>row[i]=Math.sqrt(v/s.count));
  if(name==='natural')s.meanInputNorm=null;
  console.log(name,s.ratio.toFixed(5),s.solo.toFixed(6),s.meanInputNorm?.toFixed(3),JSON.stringify(s.first),JSON.stringify(s.peak).slice(0,80));
}
writeFileSync('kraken/results/cell-trace.json',JSON.stringify({stats,example})+'\n');

const lab={};
for(const [name,s] of Object.entries(stats)){
  if(name.endsWith('67'))continue;
  const [o,x,y,z]=example[name];
  const cells=steps.map(n=>o.field[n].map((v,j)=>{
    const a=x.field[n][j]-v,b=y.field[n][j]-v;
    return [a,b,z.field[n][j]-v,s.error[n][j],s.local[n][j],s.inherited[n][j]]
      .map(d=>Math.abs(d)<1e-12?0:+d.toPrecision(6));
  }));
  lab[name]={ratio:s.ratio,cells};
}
writeFileSync('docs/kraken/cell-data.js','const cellData='+JSON.stringify(lab)+';\n');
