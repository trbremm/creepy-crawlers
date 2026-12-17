// node kraken/recovery.mjs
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
const controls=json('kraken/results/tip-pairing.json').filter(r=>r.a===7&&r.b===7);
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
for(const [mode,amp,second] of [['touch',1,6],['touch',1,4],['probe',.4,6],['probe',.2,6],['erase',1,4],['carry',1,4]]){
  const variant=mode==='erase'||mode==='carry';
  const at=t=>t+(mode==='probe'?1:0);
  const event=(first,last)=>second===6?[first,last]:[last,first];
  const D=27,primed=[];
  for(let t=rises[0]-D;t<rises[6];t++){
    const u=at(t),c=brain(snapshots[u].lobes);
    primed[t]=[c.lobes.map(l=>({expected:l.expected.slice(),history:l.history.slice()}))];
    for(let i=0;i<Math.min(D,rises[6]-1-t)+10;i++){
      step(c,u+i,mode,...event(i?0:amp,0));
      if(!i&&variant){
        const original=snapshots[u+1].lobes;
        const after=c.lobes[6].expected[7];
        if(mode==='erase')c.lobes[6].expected[7]=original[6].expected[7];
        else{
          c.lobes=brain(original).lobes;
          c.lobes[6].expected[7]=after;
        }
      }
      primed[t].push(c.lobes.map(l=>({expected:l.expected.slice(),history:l.history.slice()})));
    }
  }
  const label=variant?mode:mode==='touch'?'to'+(second+1):'probe'+amp;
  const panel=[];
  for(let t=rises[0];t<rises[6];t++){
    const b=rises.findIndex(x=>x>t)-1,j=t-rises[b],period=rises[b+1]-rises[b];
    const u=at(t),base=trace(brain(snapshots[u].lobes),u,mode,0,0);
    const solo=trace(brain(snapshots[u].lobes),u,mode,...event(0,amp));
    const x=diff(solo.cell,base.cell),m=diff(solo.motor,base.motor);
    const idx=mode==='probe'?2:3;
    const gaps=range(D+1).map(d=>{
      if(!d&&variant)return null;
      const h=primed[t-d],c=brain(h[d]);
      const both=trace(c,u,mode,...event(d?0:amp,amp));
      const first=h.slice(d+1,d+11).map(l=>l[5].history[0]);
      const y=diff(both.cell,first.map(v=>v[6]));
      const motor=diff(both.motor,first.flatMap(v=>range(8).map(i=>.12*(v[i]-v[15-i]))));
      if(!d&&mode==='touch'){
        const ref=controls[t-rises[0]],i=second===6?1:0;
        assert(Math.abs(norm(motor)/Math.sqrt(80)-ref.paired[i])<1e-12);
      }
      return [norm(diff(y,x))/norm(x),y[idx]/x[idx],norm(diff(motor,m))/norm(m),norm(y)/norm(x)].map(round);
    });
    panel.push({t,b,j,period,solo:round(x[idx]),gaps});
  }
  rows.push({label,panel});
  for(const key of [0,2]){
    const recovery=panel.map(r=>Math.max(+variant,1+r.gaps.findLastIndex(g=>g&&g[key]>.1)));
    console.log(label,key,Math.min(...recovery),mean(recovery),Math.max(...recovery),range(9).slice(+variant).map(d=>round(mean(panel.map(r=>r.gaps[d][key])))).join(' '));
  }
  primed.length=0;
}
assert.equal(JSON.stringify(nodes),saved);
writeFileSync('kraken/results/recovery.json',JSON.stringify(rows)+'\n');
