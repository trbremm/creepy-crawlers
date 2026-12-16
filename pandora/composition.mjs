import {createTwin} from '../docs/sphero/twin.mjs';
import {create} from '../volumes/fractal.mjs';
import {readFileSync} from 'node:fs';
import net from 'node:net';
import assert from 'node:assert/strict';
globalThis.fetch=net.Socket.prototype.connect=()=>{throw Error('offline')};
const {board,seeds,probes,warm}=JSON.parse(readFileSync(0,'utf8'));
const trials=[];
for(const seed of seeds){
  const brain=create(board), idle=createTwin({seed,parameters:{accelerationNoise:.002}});
  let tree;
  for(let i=0;i<(warm?100:12);i++){
    const {acceleration}=idle.observe();
    const intent=brain.sense(acceleration).request;
    // Motor disconnected while generating options.
    const u=warm?intent:[0,0];
    tree=brain.commit(u,false);
    idle.interval({speed:Math.hypot(...u),heading:Math.atan2(u[1],u[0])},{},4);
  }
  const sensation=idle.observe().acceleration;
  const {request}=brain.sense(sensation);
  tree=brain.commit(request,true);
  const actions=tree.roots[1].children.map(b=>b.action);
  if(probes){
    const state=brain.save();
    trials.push(probes[seed].map(({cue,signal})=>{
      const read=v=>{
        const copy=create(board,state);
        let x=copy.sense(cue,v).request;
        if(warm)for(let k=1;k<4;k++){
          copy.commit([0,0],false);
          x=copy.sense(cue,null).request;
        }
        return x;
      };
      const active=read(signal),cut=read([0,0]);
      assert.deepEqual(active,read(signal));
      return Math.hypot(active[0]-cut[0],active[1]-cut[1]);
    }));
    continue;
  }
  const tau=.15+.012*(seed%11);
  const forces=Array.from({length:4},(_,j)=>{
    const a=seed*2.399963+j*Math.PI/2+(warm===3&&j%2?Math.PI/4:0);
    return [.13*Math.cos(a),.13*Math.sin(a)];
  });
  const zero=[0,0];
  function run(traction,force,action){
    const w=createTwin({seed,parameters:{motorTau:tau,traction}});
    const drive=(u)=>w.interval({speed:Math.hypot(...u),heading:Math.atan2(u[1],u[0])},
                                {surfaceAcceleration:force},4);
    const h=[];
    for(let i=0;i<6;i++){drive(zero);h.unshift(w.observe().acceleration)}
    for(let i=0;i<5;i++)drive(action);
    return {h,u:action,y:w.observe().acceleration};
  }
  for(const traction of (warm>=2?[2.4,.07]:[2.4,.15])){
    const drift=forces.map(f=>run(traction,f,zero)), motor=actions.map(u=>run(traction,zero,u));
    const hidden=forces.flatMap(f=>actions.map(u=>run(traction,f,u).y));
    trials.push({seed,tau,traction,drift,motor,hidden});
  }
}
console.log(JSON.stringify(trials));
