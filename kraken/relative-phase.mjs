// node kraken/relative-phase.mjs. No change to Cortex or its wiring.
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Sea,Cortex} from '../docs/kraken/free.js';
import {nodes} from './touch-donors.mjs';
const model=JSON.parse(readFileSync('docs/tentacle/tent.json')).xml[8];
const sea=new Sea(await load(),model,nodes);
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const rms=x=>Math.sqrt(mean(x.map(v=>v*v)));
const saved=JSON.stringify(nodes);
const out={};
for(const rotation of [0,.37,-.27]){
  const states=[],senses=[],rises=[],jets=[];
  sea.reset();
  if(rotation)sea.food.forEach(([x,z],i)=>{
    const c=Math.cos(rotation),s=Math.sin(rotation);
    sea.place(i,[x*c-z*s,z*c+x*s]);
  });
  for(let t=0;t<660;t++){
    if(t>=400)states[t]=structuredClone(sea.brain.lobes);
    sea.step();
    senses[t]=sea.last;
    jets[t]=sea.cmd.jet;
    if(t>=400&&jets[t]>.5&&jets[t-1]<=.5&&(!rises.length||t-rises.at(-1)>=18))rises.push(t);
  }
  assert(rises.length>=7);
  const result=out[rotation]={rises,groups:[]};
  // Every branch starts from an independent state. One-time phase reset
  // only. Paired probes add a tiny signed test signal to cell 28 activity.
  function trial(t,u,from,to,eps,len){
    const c=new Cortex(nodes);
    c.lobes=states[t].map((l,i)=>({expected:l.expected.slice(),
      history:(i===from?states[u][i]:l).history.map(row=>row.slice())}));
    c.lobes[from].history[0][28]+=eps;
    const field=[],motor=[],sender=[];
    for(let n=0;n<len;n++){
      const cmd=c.step(senses[t+n]);
      if(!eps&&t===u)assert.equal(cmd.jet,jets[t+n]);
      field.push(c.lobes[to].history[0][28]);
      sender.push(c.lobes[from].history[0][25]);
      motor.push(...cmd.torque[to]);
    }
    return {field,motor,sender};
  }
  for(const [from,to] of [[4,5],[6,5],[5,4]]){
    const rows=[];
    for(let b=0;b<6;b++){
      const start=rises[b],period=rises[b+1]-start;
      for(let j=0;j<period;j++){
        const t=start+j,original=trial(t,t,from,to,0,55);
        for(let q=0;q<8;q++){
          const u=start+(j+Math.round(period*q/8))%period;
          const epsilon=.001;
          const p=trial(t,u,from,to,epsilon,10),m=trial(t,u,from,to,-epsilon,10);
          const gain=key=>p[key].map((v,i)=>(v-m[key][i])/(2*epsilon));
          const g=gain('field');
          // At the first tick the only route is the fixed .09 lateral term.
          const center=(p.field[0]+m.field[0])/2;
          assert(Math.abs(g[0]-.09*(1-center**2))<1e-8);
          const row={b,j,period,q,first:g[0],field:rms(g),motor:rms(gain('motor'))};
          if(q===4){
            const shifted=trial(t,u,from,to,0,55);
            const diff=shifted.sender.map((v,i)=>v-original.sender[i]);
            row.gap=[0,13,26,52].map(i=>rms(diff.slice(i,i+3)));
          }
          rows.push(row);
        }
      }
    }
    const group={from,to,rows};
    result.groups.push(group);
    console.log(rotation,from,to);
    for(const key of ['first','field','motor']){
      console.log(key,Array.from({length:8},(_,q)=>mean(rows.filter(r=>r.q===q).map(r=>r[key])).toPrecision(4)).join(' '));
    }
  }
}
assert.equal(JSON.stringify(nodes),saved);
sea.close();
writeFileSync('kraken/results/relative-phase.json',JSON.stringify(out)+'\n');
