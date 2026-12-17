import {readFileSync,writeFileSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {Socket} from 'node:net';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
import mendel from '../mendel/kraken_forecast.cjs';
import {Sea,Cortex} from '../docs/kraken/free.js';
import load from '../docs/tentacle/mujoco.js';

let attempts=0;
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=function denied(){
  attempts++; throw Error('Disconnected');
};
const json=p=>JSON.parse(readFileSync(p));
const {nodes,plasticity:g}=mendel.read(json('kraken/results/forecast-v1/genome.json'));
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes,g);
const hash=()=>createHash('sha256').update(JSON.stringify(sea.save())).digest('hex');
if(process.argv[2]==='resume'){
  sea.restore(json(0));
  for(let n=0;n<11;n++)sea.step();
  assert.equal(attempts,0);
  process.stdout.write(hash());
}else{
  const result=[];
  for(const [angle,i,sign] of [[.263,1,1],[-.652,5,-1],[.837,3,1]]){
    sea.reset();
    const a=Math.cos(angle),b=Math.sin(angle);
    sea.food.forEach(([x,z],k)=>sea.place(k,[x*a-z*b,z*a+x*b]));
    for(let n=0;n<300;n++)sea.step();
    const cold=new Cortex(nodes,g),frozen=new Cortex(nodes,g);
    frozen.lobes=structuredClone(sea.brain.lobes);
    frozen.cut.freeze=true;
    cold.lobes=structuredClone(frozen.lobes);
    for(const l of cold.lobes)for(const p of l.learn){
      p.weights.fill(0);p.forecast=p.last;
    }
    const [x,z]=sea.arms[i][7];
    sea.hand={i,k:7,p:[x,z+.65*sign],load:0};
    const errors=Array.from({length:3},()=>({online:0,hold:0,linear:0,cold:0,frozen:0}));
    let resumed;
    for(let n=0;n<120;n++){
      if(n===5){
        const child=spawnSync(process.execPath,[fileURLToPath(import.meta.url),'resume'],
          {input:JSON.stringify(sea.save()),encoding:'utf8'});
        assert.equal(child.status,0,child.stderr);
        resumed=child.stdout;
      }
      if(n===16)assert.equal(hash(),resumed);
      if(n===20)sea.hand=null;
      const err=errors[n<20?0:n<40?1:2];
      const predictions=sea.brain.lobes.map((l,h)=>l.learn.slice(8,16).map((p,k)=>({
        online:p.forecast,hold:p.last,linear:p.last+p.delta,
        cold:cold.lobes[h].learn[k+8].forecast,frozen:frozen.lobes[h].learn[k+8].forecast})));
      sea.step();
      predictions.forEach((row,h)=>row.forEach((pred,k)=>{
        for(const [method,value] of Object.entries(pred))err[method]+=(value-sea.last.angle[h][k])**2;
      }));
      cold.step(sea.last);frozen.step(sea.last);
    }
    result.push({angle,i,sign,resumed,errors});
  }
  assert.equal(attempts,0);
  console.log(result.map(r=>r.errors.map(e=>[e.online/e.hold,e.online/e.linear,e.online/e.cold])));
  writeFileSync('kraken/results/forecast-challenge.json',JSON.stringify(result,null,2)+'\n');
}
sea.close();
