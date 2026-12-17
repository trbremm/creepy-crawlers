// Autonomous baseline. All comparisons are offline and never enter Sea.step.
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Sea,Cortex} from '../docs/kraken/free.js';
import {nodes} from './touch-donors.mjs';
const json=p=>JSON.parse(readFileSync(p));
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes);
const frames=[],pairs=[],focus=5;
const n=nodes[25];
console.log(n.inputs);
for(let t=0;t<650;t++){
  const before=t===132?structuredClone(sea.brain.lobes):null;
  const prev=sea.brain.lobes[focus].history.slice();
  const incoming=n.inputs.map(e=>n.gain*e.weight*prev[e.delay-1][e.from]);
  sea.step();
  const v=sea.brain.lobes.map(l=>l.history[0]),out=v[focus][25];
  const z=Math.atanh(out);
  assert(Number.isFinite(z));
  for(let i=0;i<incoming.length;i++)for(let j=i+1;j<incoming.length;j++){
    const a=incoming[i],b=incoming[j],o=Math.tanh(z-a-b);
    const x=Math.tanh(z-b),y=Math.tanh(z-a);
    if(before&&i===1&&j===2){
      for(const [omit,expected] of [[[i,j],o],[[j],x],[[i],y],[[],out]]){
        const copy=structuredClone(nodes);
        for(const k of omit)copy[25].inputs[k].weight=0;
        const c=new Cortex(copy);
        c.lobes=structuredClone(before);
        c.step(sea.last);
        assert(Math.abs(c.lobes[focus].history[0][25]-expected)<1e-12);
      }
    }
    if(t>120&&t<550&&a*b>0&&Math.abs(z)<6)
      pairs.push({t,i,j,a,b,o,x,y,out,error:out-x-y+o});
  }
  frames.push({v,center:sea.center,angle:sea.d.qpos[2],arms:sea.arms,food:sea.food,jet:sea.cmd.jet,incoming,z});
}
sea.close();
pairs.sort((a,b)=>Math.abs(b.error)-Math.abs(a.error));
console.log(pairs.slice(0,2),frames.filter((f,i)=>!(i%100)).map(f=>[f.center,f.angle]));
writeFileSync(process.argv[2],JSON.stringify({frames,edges:n.inputs,event:pairs[0]}));
