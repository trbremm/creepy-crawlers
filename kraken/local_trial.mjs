import {readFileSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import {genome,read} from '../mendel/kraken_local.mjs';
import '../docs/style/inward-arbor.js';
import {Sea} from '../docs/kraken/free.js';
import load from '../docs/tentacle/mujoco.js';

globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=()=>{throw Error('offline')};
const {nodes,plasticity}=read(genome);
const {local,...parent}=plasticity;
const balanced=process.argv.includes('--balance');
const sea=new Sea(await load(),JSON.parse(readFileSync('docs/tentacle/tent.json')).xml[8],nodes,parent);
sea.drive='arms';
function run(angle,mode){
  sea.plasticity=mode==='parent'?parent:plasticity;
  sea.reset();
  sea.brain.cut.local=mode==='frozen';
  if(mode==='balance'){
    const obj=sea.brain.local, original=obj.motor.bind(obj);
    obj.motor=(cmd,...args)=>{
      const lengths=cmd.torque.map(row=>Math.hypot(...row));
      original(cmd,...args);
      cmd.torque.forEach((row,i)=>{
        const length=Math.hypot(...row);
        if(length&&length!==lengths[i])for(let j=0;j<row.length;j++)
          row[j]=row[j]*lengths[i]/length;
      });
      return cmd;
    };
  }
  const a=Math.cos(angle),b=Math.sin(angle);
  sea.food.forEach(([x,z],k)=>sea.place(k,[x*a-z*b,z*a+x*b]));
  const origin=sea.massCenter;
  let mid,work=0,low=sea.energy,save,atBirth,after;
  const commands=[];
  for(let t=0;t<400;t++){
    if(t===200)mid=sea.massCenter;
    if(t===360&&mode==='live')save=sea.save();
    sea.step();
    assert.equal(sea.cmd.jet,0);
    commands.push([...sea.d.ctrl]);
    if(t===143)atBirth=sea.brain.local?.counts();
    work+=sea.effort;
    low=Math.min(low,sea.energy);
  }
  const metrics={work,low,meals:sea.meals,net:dist(origin),late:dist(mid)};
  function dist(p){return Math.hypot(...sea.massCenter.map((v,k)=>v-p[k]));}
  after=sea.brain.local?.counts();
  if(save){
    const end=sea.save();
    sea.restore(save);
    for(let i=0;i<40;i++)sea.step();
    assert.deepEqual(sea.save(),end);
    // Same sensory record and old cortex. Clear only the newly learned gains.
    const ctx=sea.brain, sensory=sea.sense();
    ctx.cut.local=true;
    const full=ctx.step(sensory);
    sea.restore(end);
    const cold=sea.brain;
    cold.cut.local=true;
    for(const arm of cold.local.state.arms)
      for(const row of [arm.torque,arm.suck,Object.values(arm.branches)]) for(const p of row)p.weight=0;
    const stripped=cold.step(sensory);
    assert.notDeepEqual(full.torque,stripped.torque);
  }
  return {metrics,atBirth,after,commands};
}
if(balanced){
  for(const angle of [.11,-.26,.53,-.77,1.04,-1.19]){
    const results={angle};
    for(const mode of ['parent','live','balance'])results[mode]=run(angle,mode).metrics;
    console.log(JSON.stringify(results));
  }
}else for(const angle of [0,.37,-.61,.19,-.48,.82]){
  const original=run(angle,'parent'),frozen=run(angle,'frozen'),active=run(angle,'live');
  assert.deepEqual(original.commands,frozen.commands);
  assert.deepEqual(original.metrics,frozen.metrics);
  assert.equal(frozen.after.flatMap(row=>row[2]).reduce((a,b)=>a+b),0);
  const changed=active.commands.filter((c,i)=>c.some((x,k)=>x!==original.commands[i][k])).length;
  assert.ok(changed>0&&active.after[0][2]>active.atBirth[0][2]);
  console.log(JSON.stringify({angle,parent:original.metrics,live:active.metrics,changed,
    atBirth:active.atBirth,after:active.after}));
}
sea.close();
