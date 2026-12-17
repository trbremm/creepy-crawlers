// Test the learned information on identical sensory records after freezing it.
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Sea} from '../docs/kraken/free.js';
import mendel from '../mendel/kraken_forecast.cjs';
const json=p=>JSON.parse(readFileSync(p));
const {nodes,plasticity:g}=mendel.read(json('kraken/results/forecast-v1/genome.json'));
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes,g);
const rows=[];
for(const r of json('kraken/results/forecast-v1/results.json').rows){
  sea.reset();
  const a=Math.cos(r.rotation),b=Math.sin(r.rotation);
  sea.food.forEach(([x,z],i)=>sea.place(i,[x*a-z*b,z*a+x*b]));
  const error={all:0,local:0,latest:0,oneTick:0,rotate:0,hold:0},rises=[];
  let weights,previous=0;
  for(let t=0;t<500;t++){
    const lobes=sea.brain.lobes;
    if(t===300)weights=lobes.map(l=>l.learn.map(p=>p.weights.slice()));
    const pre=t<300?null:lobes.map((l,i)=>l.learn.slice(8,16).map((p,j)=>{
      const w=weights[i][j+8],x=p.trace;
      const read=(v,n)=>p.last+x.slice(0,n).reduce((s,z,k)=>s+z*v[k],0);
      return {all:read(w,5),local:read(w,3),latest:read(w,1),
        oneTick:read([w[0],0,0,w[3],w[4]],5),rotate:read(weights[(i+4)%8][j+8],5),hold:p.last};
    }));
    sea.step();
    if(t>=300&&sea.cmd.jet>.5&&previous<=.5&&(!rises.length||t-rises.at(-1)>=18))rises.push(t);
    previous=sea.cmd.jet;
    if(pre)pre.forEach((v,i)=>v.forEach((p,j)=>{
      for(const k in p)error[k]+=(p[k]-sea.last.angle[i][j])**2;
    }));
  }
  assert(Math.abs(error.all-r.candidate.frozen.learned)<1e-10);
  assert(Math.abs(error.hold-r.candidate.online.hold)<1e-10);
  rows.push({rotation:r.rotation,error,rises});
}
sea.close();
console.log(rows);
writeFileSync('kraken/results/forecast-ports.json',JSON.stringify(rows,null,2)+'\n');
