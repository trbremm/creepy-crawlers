// Live feedback versus motor tape. Preserve requested torque before limiting it.
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Sea} from '../docs/kraken/free.js';
const json = file=>JSON.parse(readFileSync(new URL('../docs/'+file+'.json',import.meta.url)));
const sea=new Sea(await load(),json('tentacle/tent').xml[8],json('kraken/birth').nodes);
const N=400;
for(let t=0;t<N;t++)sea.step();
const start=sea.save(), sensory=[], ref=[], results={};
for(const [name,gain,replace] of [
  ['live',1,[]],['half',.5,[]],['quiet',0,[]],
  ['costTape',0,['effort','depletion']],
  ['motionTape',0,['turn','speed','angle']],
  ['bothTapes',0,['turn','speed','angle','effort','depletion']],
  ['motionEffort',0,['turn','speed','angle','effort']],
  ['motionReserve',0,['turn','speed','angle','depletion']],
  ['turnCost',0,['turn','effort','depletion']],
  ['turnEffort',0,['turn','effort']],
  ['effort',0,['effort']],
  ['reserve',0,['depletion']],
  ['fullTape',0,null]
]){
  sea.restore(start);
  const brain=sea.brain, step=brain.step.bind(brain);
  const jet=[];
  let work=0, contacts=0, requested=0;
  const mass=()=>[sea.d.subtree_com[3],sea.d.subtree_com[5]];
  const origin=mass();
  for(let t=0;t<N;t++){
    brain.step=s=>{
      if(name==='live')sensory.push(s);
      if(replace)for(const key of replace)s[key]=sensory[t][key];
      const cmd=step(replace?s:sensory[t]);
      if(name==='live')ref.push(cmd);
      if(name==='fullTape')assert.deepEqual(cmd,ref[t]);
      requested+=cmd.torque.flat().reduce((x,y)=>x+Math.abs(y),0);
      return {...cmd,torque:cmd.torque.map(row=>row.map(v=>gain*v))};
    };
    sea.step();
    assert.equal(sea.power,1);
    contacts+=Number(sea.d.ncon>0);
    work+=sea.effort;
    jet.push(sea.cmd.jet);
  }
  const amp=k=>2/N*Math.hypot(...[Math.sin,Math.cos].map(f=>
    jet.reduce((x,v,i)=>x+v*f(2*Math.PI*i*k/N),0)));
  const bins=Array.from({length:N/2},(_,i)=>amp(i+1));
  const peak=Math.max(...bins);
  const r=results[name]={gain,replace,net:Math.hypot(...mass().map((v,i)=>v-origin[i])),
    spent:N*.00003+.00007*work,meals:sea.meals-start.meals,contacts,
    meanTorqueRequest:requested/(64*N),meanJet:jet.reduce((x,y)=>x+y)/N,
    hz:(bins.indexOf(peak)+1)/8,peak,atOriginal:amp(15),jet};
  console.log(name,r.net,r.spent,r.meanJet,r.hz,r.atOriginal,r.meals);
}
sea.close();
writeFileSync('kraken/results/quiet.json',JSON.stringify(results,null,1)+'\n');
