// Paired measurements on isolated copies, physical orientation always 5 minus 7.
import {readFileSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import mendel from '../mendel/kraken_glands.cjs';
import {Sea,Cortex} from '../docs/kraken/free.js';
import load from '../docs/tentacle/mujoco.js';
let attempts=0;
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=function denied(){
  attempts++; throw Error('Disconnected');
};
const json=p=>JSON.parse(readFileSync(p));
const {nodes,plasticity:g}=mendel.read(json('kraken/results/glands-v1/genome.json'));
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes,g);
const bank=json('kraken/results/river.json').filter(r=>r.kind==='glands');
const panels=[];
function sample(s,src){
  const touch=s.touch.map(v=>v.slice());
  for(const i of [4,5,6])touch[i][7]=Number(i===src);
  return {...s,touch};
}
for(const [block,angle] of [.142,-.276,.407,-.562,.689,-.824].entries()){
  sea.reset();
  const a=Math.cos(angle),b=Math.sin(angle);
  sea.food.forEach(([x,z],k)=>sea.place(k,[x*a-z*b,z*a+x*b]));
  const c=new Cortex(nodes,g),tape=[],panel=[];
  for(let t=0;t<265;t++){sea.step();tape.push(sample(sea.last));}
  for(let t=0;t<264;t++){
    if(t>=200){
      const step=(src,w,clamp)=>{
        const q=new Cortex(nodes,g);q.cut.freeze=true;
        q.lobes=structuredClone(c.lobes);
        const p=q.lobes[5].learn[7];
        p.weights.splice(3,2,...w);
        q.step(sample(tape[t],src));
        const forecast=p.forecast;
        if(clamp)for(const i of [4,6])q.lobes[i].history[0]=clamp[i];
        const lateral=.09*(q.lobes[4].history[0][7]+q.lobes[6].history[0][7]);
        const out=q.lobes.map(l=>l.history[0]);
        const torque=q.step(tape[t+1]).torque[5][7];
        return {forecast,lateral,torque,out};
      };
      const neutral=step(-1,[0,0]).out;
      const pair=bank.slice(block*2,block*2+2).map(row=>{
        const w=row.path[11],avg=(w[0]+w[1])/2;
        const measurements={};
        for(const [name,weights,clamp] of [['open',w,null],['equal',w,neutral],
          ['pool',[avg,avg],neutral],['swap',[w[1],w[0]],neutral]]){
          const x=step(4,weights,clamp),y=step(6,weights,clamp);
          measurements[name]=[x.lateral-y.lateral,x.torque-y.torque,x.forecast-y.forecast];
        }
        assert.equal(measurements.equal[0],0);
        assert(measurements.pool.every(v=>v===0));
        assert.equal(measurements.swap[1],-measurements.equal[1]);
        return {source:row.src+1,...measurements};
      });
      assert.equal(pair[0].source,5);assert.equal(pair[1].source,7);
      assert.equal(pair[0].open[0],pair[1].open[0]);
      panel.push(pair);
    }
    c.step(tape[t]);
  }
  panels.push({angle,trainingAngle:bank[2*block].angle,panel});
}
sea.close();
assert.equal(attempts,0);
process.stdout.write(JSON.stringify(panels));
