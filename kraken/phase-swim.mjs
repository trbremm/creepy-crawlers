// Test the transient reset with live body feedback, original layout.
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Sea} from '../docs/kraken/free.js';
import {nodes} from './touch-donors.mjs';
const json=p=>JSON.parse(readFileSync(p));
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes);
const {rises,groups}=json('kraken/results/relative-phase.json')[0];
const snapshots=[],jet=[];
for(let t=0;t<rises[6]+10;t++){
  if(t>=rises[0])snapshots[t]=sea.save();
  sea.step();
  jet.push(sea.cmd.jet);
}
const epsilon=.001;
function run(t,u,delta){
  sea.restore(snapshots[t]);
  sea.brain.lobes[4].history=structuredClone(snapshots[u].lobes[4].history);
  sea.brain.lobes[4].history[0][28]+=delta;
  const field=[],motor=[];
  for(let n=0;n<10;n++){
    sea.step();
    if(delta===0)assert.equal(sea.cmd.jet,jet[t+n]);
    field.push(sea.brain.lobes[5].history[0][28]);
    motor.push(...sea.cmd.torque[5]);
  }
  return {field,motor};
}
const rows=[];
for(const {b,j,period,q,first} of groups[0].rows){
  if(![0,2,4,6].includes(q))continue;
  const t=rises[b]+j,u=rises[b]+(j+Math.round(period*q/8))%period;
  if(!q&&!j)run(t,t,0);
  const p=run(t,u,epsilon),m=run(t,u,-epsilon);
  const gain=k=>Math.sqrt(p[k].reduce((s,v,i)=>s+((v-m[k][i])/(2*epsilon))**2,0)/p[k].length);
  assert(Math.abs((p.field[0]-m.field[0])/(2*epsilon)-first)<1e-10);
  rows.push({b,j,period,q,first,field:gain('field'),motor:gain('motor')});
}
sea.close();
writeFileSync('kraken/results/phase-swim.json',JSON.stringify(rows)+'\n');
