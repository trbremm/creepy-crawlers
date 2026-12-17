// node kraken/phase-tape.mjs. No change to Cortex or its wiring.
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
    if(t>=370)states[t]=structuredClone(sea.brain.lobes);
    sea.step();
    senses[t]=sea.last;
    jets[t]=sea.cmd.jet;
    if(t>=400&&jets[t]>.5&&jets[t-1]<=.5&&(!rises.length||t-rises.at(-1)>=18))rises.push(t);
  }
  assert(rises.length>=7);
  const result=out[rotation]={rises,groups:[]};
  // Shift only the 32-channel outgoing recording. Same ten consecutive
  // samples per donor window. No splicing within a trial. The recipient
  // continues to integrate, with its normal sensory inputs and connections.
  function trial(t,u,from,to,eps,mode){
    const c=new Cortex(nodes);
    c.lobes=states[t].map(l=>({expected:l.expected.slice(),history:l.history.slice()}));
    const field=[],motor=[];
    for(let n=0;n<10;n++){
      const msg=states[u+n][from].history[0].slice();
      const natural=states[t+n][from].history[0];
      if(mode==='only28')for(let i=0;i<32;i++)if(i!==28)msg[i]=natural[i];
      if(mode==='except28')msg[28]=natural[28];
      if(n===0)msg[28]+=eps;
      c.lobes[from].history[0]=msg;
      const cmd=c.step(senses[t+n]);
      field.push(c.lobes[to].history[0][28]);
      motor.push(...cmd.torque[to]);
    }
    return {field,motor};
  }
  for(const [from,to] of [[4,5],[6,5],[5,4]]){
    const rows=[];
    for(let b=0;b<6;b++){
      const start=rises[b],period=rises[b+1]-start;
      for(let j=0;j<period;j++){
        const t=start+j;
        for(const [q,mode] of [[0,'full'],[2,'full'],[4,'full'],[6,'full'],[4,'only28'],[4,'except28']]){
          const u=start+(j+Math.round(period*q/8))%period;
          const epsilon=.001;
          const p=trial(t,u,from,to,epsilon,mode),m=trial(t,u,from,to,-epsilon,mode);
          const gain=key=>p[key].map((v,i)=>(v-m[key][i])/(2*epsilon));
          const g=gain('field');
          rows.push({b,j,period,q,mode,first:g[0],field:rms(g),motor:rms(gain('motor'))});
        }
      }
    }
    const group={from,to,rows};
    result.groups.push(group);
    console.log(rotation,from,to,...[0,2,4,6].map(q=>mean(rows.filter(r=>r.q===q&&r.mode==='full').map(r=>r.field)).toFixed(5)));
  }
}
assert.equal(JSON.stringify(nodes),saved);
sea.close();
writeFileSync('kraken/results/phase-tape.json',JSON.stringify(out)+'\n');
