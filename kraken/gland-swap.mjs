import {readFileSync,writeFileSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import mendel from '../mendel/kraken_glands.cjs';
import {Sea,Cortex} from '../docs/kraken/free.js';
import {rates} from '../docs/kraken/forecast.js';
import load from '../docs/tentacle/mujoco.js';
let attempts=0;
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=function denied(){
  attempts++; throw Error('Disconnected');
};
const json=p=>JSON.parse(readFileSync(p));
const genome=json('kraken/results/glands-v1/genome.json');
const {nodes,plasticity:g}=mendel.read(genome);
const {glands,...base}=g;
assert.deepEqual(nodes,json('docs/kraken/birth.json').nodes);
assert.deepEqual(glands,json('docs/kraken/glands.json'));
assert.deepEqual(base,json('docs/kraken/plasticity.json'));
assert.throws(()=>mendel.read({...genome,glands:{...glands,turn:1}}));
assert.throws(()=>mendel.read({...genome,glands:{...glands,slow:1}}));
const mj=await load(),xml=json('docs/tentacle/tent.json').xml[8];
const sea=new Sea(mj,xml,nodes,g),parent=new Sea(mj,xml,nodes,base);
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const constant=x=>Array(8).fill(x);

const rows=[];
for(const trial of json('kraken/results/glands-v1/results.json').rows){
  const {angle,i,sign,on}=trial;
  parent.reset();
  const a=Math.cos(angle),b=Math.sin(angle);
  parent.food.forEach(([x,z],k)=>parent.place(k,[x*a-z*b,z*a+x*b]));
  const c=new Cortex(nodes,g);
  for(let n=0;n<on;n++){parent.step();c.step(parent.last);}
  const [x,z]=parent.arms[i][7];
  parent.hand={i,k:7,p:[x,z+.65*sign],load:0};
  const tape=Array.from({length:20},()=>{parent.step();return parent.last;});
  const schedule=[];
  function play(control){
    const clone=new Cortex(nodes,g);
    clone.lobes=structuredClone(c.lobes);
    let loss=0;
    tape.forEach((s,t)=>{
      if(control)clone.cut.rates=control(t);
      else schedule.push(rates(clone.lobes,g));
      clone.lobes.forEach((l,h)=>s.angle[h].forEach((actual,k)=>{
        loss+=(l.learn[8+k].forecast-actual)**2;
      }));
      clone.step(s);
    });
    return loss;
  }
  const own=play();
  assert.equal(own,trial.parent.glands[2]);
  const average=schedule[0].map((_,k)=>mean(schedule.map(v=>v[k])));
  rows.push({angle,i,own,schedule,opposite:play(t=>schedule[t].map((_,k)=>schedule[t][(k+4)%8])),
    fixed:play(()=>average),reverse:play(t=>schedule[19-t]),off:play(()=>constant(g.rate))});
}
for(const key of ['opposite','fixed','reverse','off']){
  console.log(key,rows.filter(r=>r.own<r[key]).length,mean(rows.map(r=>r.own))/mean(rows.map(r=>r[key])));
}
assert.equal(attempts,0);
parent.close();sea.close();
writeFileSync('kraken/results/gland-swap.json',JSON.stringify(rows,null,2)+'\n');
