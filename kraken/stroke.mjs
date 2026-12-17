// Mechanical counterfactuals only. Run from root with node kraken/stroke.mjs.
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Sea} from '../docs/kraken/free.js';
const json = file=>JSON.parse(readFileSync(new URL('../docs/'+file+'.json',import.meta.url)));
const nodes=json('kraken/birth').nodes;
const sea=new Sea(await load(),json('tentacle/tent').xml[8],nodes);
const N=400, tape=[];
for(let i=0;i<N;i++)sea.step();
const at8=sea.save();
for(let i=0;i<N;i++){sea.step();tape.push(sea.cmd);}
const at16=sea.save();
sea.restore(at8);
for(const cmd of tape){sea.brain.step=()=>cmd;sea.step();}
assert.deepEqual([...sea.d.qpos],at16.q);
assert.deepEqual([...sea.d.qvel],at16.v);
assert.equal(sea.energy,at16.energy);
// Remove all food contacts. Keep discs out of the mouth by overriding
// their reported positions. No input from the world reaches a tape.
for(let id=65;id<73;id++){
  sea.m.geom_contype[id]=0;
  sea.m.geom_conaffinity[id]=0;
}
Object.defineProperty(sea,'food',{get:()=>[]});
sea.sense=()=>({});
const mean=f=>tape.reduce((a,c)=>a+f(c),0)/N;
const average=tape[0].torque.map((row,i)=>row.map((_,k)=>mean(c=>c.torque[i][k])));
const quiet=average.map(row=>row.map(()=>0));
const x=mean(c=>c.jet*Math.cos(c.steer)),y=mean(c=>c.jet*Math.sin(c.steer));
const constant={jet:Math.hypot(x,y),steer:Math.atan2(y,x)};
function run(commands,coast=false){
  const com=()=>[sea.d.subtree_com[3],sea.d.subtree_com[5]];
  sea.reset();
  const start=com();
  const delta=()=>com().map((v,i)=>v-start[i]);
  let path=0,armWork=0,jetSum=0;
  const trace=[];
  for(const cmd of commands){
    const [u,v]=sea.center;
    sea.brain.step=()=>cmd;
    sea.step();
    assert.equal(sea.d.ncon,0);
    assert.equal(sea.power,1);
    const [x,y]=sea.center;
    path+=Math.hypot(x-u,y-v);
    armWork+=sea.effort-.4*cmd.jet;
    jetSum+=cmd.jet;
    if(sea.t%50===0)trace.push([x,y,sea.d.qpos[2],sea.energy]);
  }
  const [x,y]=sea.center, cost=.86-sea.energy, net=Math.hypot(x,y);
  assert(Math.abs(cost-(N*.00003+.00007*(armWork+.4*jetSum)))<1e-10);
  const shift=delta(),massNet=Math.hypot(...shift);
  const rest=[];
  if(coast)for(let t=1;t<=300;t++){
    sea.step(true);
    if(t%50===0)rest.push({t:t/50,mouth:sea.center,com:delta()});
  }
  return {x,y,path,net,cost,armWork,jetSum,perReserve:net/cost,shift,massNet,rest,trace};
}
const results={};
for(const offset of [0,7,13,20]){
  const rows=results[offset]={};
  const shifted=tape.map((_,i)=>tape[(i+offset)%N]);
  for(const [name,change] of Object.entries({
    original:c=>c,
    armsLate: (c,i)=>({...c,torque:shifted[(i+N-13)%N].torque}),
    passive:c=>({...c,torque:quiet}),
    fixedPoseDrive:c=>({...c,torque:average}),
    armsAlone:c=>({...c,jet:0}),
    steadyJet:c=>({...c,...constant}),
    steadyBoth:c=>({...c,...constant,torque:average}),
    drift:c=>({...c,jet:0,torque:quiet})
  })){
    if(offset && ['drift','steadyBoth'].includes(name))continue;
    const r=rows[name]=run(shifted.map(change),name==='armsAlone' && offset===0);
    console.log(offset,name,...[r.x,r.net,r.path,r.cost,r.perReserve].map(v=>v.toFixed(5)));
    if(name==='drift')assert.equal(r.net,0);
  }
}
sea.m.opt.density=0;
sea.m.opt.viscosity=0;
assert.equal(sea.m.opt.density,0);
assert.equal(sea.m.opt.viscosity,0);
results[0].vacuum=run(tape.map(c=>({...c,jet:0})),true);
sea.close();
writeFileSync('kraken/results/stroke.json',JSON.stringify({constant,results},null,1)+'\n');
