// node kraken/two-tips.mjs
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Sea,Cortex} from '../docs/kraken/free.js';
import {nodes} from './touch-donors.mjs';
const json=p=>JSON.parse(readFileSync(p));
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes);
const {rises}=json('kraken/results/relative-phase.json')[0];
const snapshots=[],senses=[],jets=[],rows=[];
const send=[4,6], saved=JSON.stringify(nodes);
for(let t=0;t<rises[6]+10;t++){
  if(t>=rises[0])snapshots[t]=sea.save();
  sea.step();
  senses[t]=sea.last;
  jets[t]=sea.cmd.jet;
}
const sense=sea.sense.bind(sea);
function trial(t,history,live,mask,join){
  const c=live?(sea.restore(snapshots[t]),sea.brain):new Cortex(nodes);
  if(!live)c.lobes=structuredClone(snapshots[t].lobes);
  send.forEach((i,k)=>{
    c.lobes[i].history=structuredClone(snapshots[history[k]].lobes[i].history);
    if(join&&(mask&(1<<k)))c.lobes[i].history[0][7]+=.001;
  });
  const tap=s=>{
    if(join)return s;
    const touch=s.touch.map(v=>v.slice());
    send.forEach((i,k)=>{if(mask&(1<<k))touch[i][7]=1;});
    return {...s,touch};
  };
  if(live)sea.sense=()=>sea.t===t?tap(sense()):sense();
  const field=[],motor=[],tips=[];
  for(let n=0;n<10;n++){
    const cmd=live?(sea.step(),sea.cmd):c.step(n?senses[t+n]:tap(senses[t]));
    if(!mask&&history.every(h=>h===t))assert.equal(cmd.jet,jets[t+n]);
    if(!n)tips.push(...send.map(i=>c.lobes[i].history[0][7]));
    field.push(c.lobes[5].history[0][7]);
    motor.push(...cmd.torque[5]);
  }
  return {field,motor,tips};
}
const diff=(a,b)=>Math.hypot(...a.map((v,i)=>v-b[i]))/Math.sqrt(a.length);
for(let b=0;b<6;b++){
  const start=rises[b],period=rises[b+1]-start;
  for(let j=0;j<period;j++){
    const t=start+j;
    if(send.some(i=>senses[t].touch[i][7]))continue;
    for(const q of [0,1,-1]){
      const history=[q,-q].map(x=>start+(j+period+x*Math.round(period/4))%period);
      for(const mode of ['join','fixed','live']){
        const [none,a,d,both]=[0,1,2,3].map(mask=>trial(t,history,mode==='live',mask,mode==='join'));
        const r={t,b,j,period,q,mode};
        for(const key of ['field','motor']){
          r[key]=[d,a].map(x=>diff(both[key],x[key]));
          r[key+'Solo']=[a,d].map(x=>diff(x[key],none[key]));
        }
        if(mode==='join'){
          assert(Math.abs(a.field[0]-d.field[0])<1e-14);
          assert(diff(a.motor.slice(0,8),d.motor.slice(0,8))<1e-14);
        }else{
          r.tip=[d,a].map((x,i)=>Math.abs(both.tips[i]-x.tips[i]));
          if(mode==='fixed')assert(Math.abs(a.field[1]-d.field[1])<=.09*(r.tip[0]+r.tip[1])+1e-12);
        }
        rows.push(r);
      }
    }
  }
  console.log('beat',b);
}
sea.close();
assert.equal(JSON.stringify(nodes),saved);
writeFileSync('kraken/results/two-tips.json',JSON.stringify(rows)+'\n');
