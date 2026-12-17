// Does the selected pulse transfer to the moving, intact animal?
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Sea} from '../docs/kraken/free.js';
import {nodes,N} from './touch-donors.mjs';
const sea=new Sea(await load(),JSON.parse(readFileSync('docs/tentacle/tent.json')).xml[8],nodes);
for(let t=0;t<N;t++)sea.step();
const start=sea.save(),out={};
for(const flip of [null,59,60,61]){
  sea.restore(start);
  const step=sea.brain.step.bind(sea.brain),jet=[];
  let was=null;
  for(let t=0;t<N;t++){
    sea.brain.step=s=>{
      if(t===flip){was=s.touch[5][3];s.touch[5][3]^=1;}
      return step(s);
    };
    sea.step();
    jet.push(sea.cmd.jet);
  }
  const amp=2/N*Math.hypot(...[Math.sin,Math.cos].map(f=>
    jet.reduce((v,x,i)=>v+x*f(2*Math.PI*15*i/N),0)));
  out[flip]={was,amp,center:sea.center,energy:sea.energy,jet};
  console.log(flip,was,amp,sea.center);
}
assert.deepEqual(out.null.jet,JSON.parse(readFileSync('kraken/results/quiet.json')).live.jet);
sea.close();
writeFileSync('kraken/results/touch-live.json',JSON.stringify(out,null,1)+'\n');
