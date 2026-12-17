// node kraken/third-tip.mjs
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
  if(t>=rises[0]-30)snapshots[t]=sea.save();
  sea.step();
  senses[t]=sea.last;

}
sea.close();
const range=n=>Array.from({length:n},(_,i)=>i);
const diff=(a,b)=>a.map((v,i)=>v-b[i]);
const norm=x=>Math.hypot(...x);
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const round=x=>+x.toPrecision(7);
function brain(l){
  const c=new Cortex(nodes);
  c.lobes=l.map(x=>({expected:x.expected.slice(),history:x.history.slice()}));
  return c;
}
function step(c,t,mode,a,b){
  const s=senses[t];
  if(mode!=='probe'){
    if(!a&&!b)return c.step(s);
    const touch=s.touch.map(x=>x.slice());
    if(a)touch[4][7]=1;
    if(b)touch[6][7]=1;
    return c.step({...s,touch});
  }
  for(const [k,i] of send.entries()){
    const msg=snapshots[t].lobes[i].history[0].slice();
    msg[7]-=k?b:a;
    c.lobes[i].history[0]=msg;
  }
  return c.step(s);
}
function trace(c,t,mode,a,b){
  const cell=[],motor=[];
  for(let n=0;n<10;n++){
    const cmd=step(c,t+n,mode,n?0:a,n?0:b);
    cell.push(c.lobes[5].history[0][6]);
    motor.push(...cmd.torque[5]);
  }
  return {cell,motor};
}

const original=senses.map(s=>s.touch[3][7]);
const ref=json('kraken/results/recovery.json').find(x=>x.label==='to5').panel;
for(const shift of [0,null,7]){
  const c=brain(snapshots[390].lobes);
  const history=[];
  for(let t=390;t<rises[6]+10;t++){
    senses[t].touch[3][7]=shift===null?0:original[t-shift];
    history[t]=brain(c.lobes).lobes;
    c.step(senses[t]);
  }
  const panel=[];
  for(let t=rises[0];t<rises[6];t++){
    const curve=[];
    function change(l){
      const on=trace(brain(l),t,'touch',1,0);
      const off=trace(brain(l),t,'touch',0,0);
      return diff(on.cell,off.cell);
    }
    const a=change(history[t]);
    for(let gap=1;gap<=27;gap++){
      const u=t-gap,first=brain(history[u]);
      for(let n=0;n<gap;n++)step(first,u+n,'touch',0,n===0?1:0);
      const b=change(first.lobes);
      const value=norm(diff(a,b))/norm(a);
      if(shift===0)assert(Math.abs(ref[t-rises[0]].gaps[gap][0]-value)<1e-7);
      curve.push(round(value));
    }
    const error=curve[9];
    const recovery=2+curve.findLastIndex(v=>v>.1);
    panel.push({t,error,solo:round(norm(a)),absolute:round(error*norm(a)),recovery,curve});
  }
  const high=panel.filter(x=>x.error>.1).map(x=>x.t);
  rows.push({shift,high,panel});
  console.log(shift,high,panel.filter(r=>r.recovery>3).map(r=>r.t));
}
writeFileSync('kraken/results/third-tip.json',JSON.stringify(rows)+'\n');
