import {readFileSync} from 'node:fs';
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
const genome=json(process.argv[2]);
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
for(const [angle,i,sign,on] of [[.263,1,1,300],[-.652,5,-1,300],[.837,3,1,300],
  [.097,0,-1,279],[-.411,4,1,327],[.712,7,-1,354]]){
  const row={angle,i,sign,on};
  const segment=t=>t<on-80?0:t<on?1:t<on+20?2:t<on+40?3:4;
  for(const body of [parent,sea]){
    body.reset();
    const a=Math.cos(angle),b=Math.sin(angle);
    body.food.forEach(([x,z],k)=>body.place(k,[x*a-z*b,z*a+x*b]));
    const tape=[],jet=[];
    let saved,end;
    for(let t=0;t<on+120;t++){
      if(t===on){
        const [x,z]=body.arms[i][7];
        body.hand={i,k:7,p:[x,z+.65*sign],load:0};
      }
      if(t===on+20)body.hand=null;
      if(t===on+4)saved=JSON.parse(JSON.stringify(body.save()));
      if(t===on+16)end=body.save();
      body.step();tape.push(body.last);jet.push(body.cmd.jet);
    }
    const result={energy:body.energy,meals:body.meals,distance:Math.hypot(...body.center),
      jetSwing:Math.max(...jet.slice(-80))-Math.min(...jet.slice(-80))};
    const schedule=[];
    function replay(mode,control){
      const c=new Cortex(nodes,mode==='base'?base:g);
      const scores=Array(5).fill(0);
      tape.forEach((s,t)=>{
        if(mode==='glands')schedule.push(rates(c.lobes,g));
        if(control)c.cut.rates=control(t);
        if(t)c.lobes.forEach((l,h)=>s.angle[h].forEach((actual,k)=>{
          const p=l.learn[8+k];
          const guess=mode==='linear'?p.last+p.delta:p.forecast;
          scores[segment(t)]+=(guess-actual)**2;
        }));
        c.step(s);
      });
      return scores;
    }
    result.base=replay('base');
    result.linear=replay('linear');
    result.glands=replay('glands');
    const averages=constant(0).map((_,k)=>mean(schedule.map(v=>v[k])));
    result.constant=replay('constant',()=>averages);
    result.shift=replay('shift',t=>schedule[(t+schedule.length-50)%schedule.length]);
    result.shared=replay('shared',t=>constant(mean(schedule[t])));
    result.off=replay('off',()=>constant(g.rate));
    assert.deepEqual(result.off,result.base);
    delete result.off;
    result.rate=[1,2,3,4].map(phase=>mean(schedule.filter((_,t)=>segment(t)===phase).map(v=>v[i])));
    if(body===parent)row.parent=result;
    else{
      row.live=result;
      const twins=[];
      for(const clamp of [false,true]){
        body.restore(saved);
        if(clamp)body.brain.cut.rates=constant(g.rate);
        const ctrl=[];
        for(let t=0;t<12;t++){
          body.step();ctrl.push([...body.d.ctrl]);
        }
        twins.push(ctrl);
        if(!clamp)assert.deepEqual(JSON.parse(JSON.stringify(body.save())),JSON.parse(JSON.stringify(end)));
      }
      const deltas=twins[0].map((v,t)=>Math.max(...v.map((x,k)=>Math.abs(x-twins[1][t][k]))));
      assert(deltas[0]===0&&Math.max(...deltas)>0);
      row.deliveredDelta=deltas;
    }
  }
  rows.push(row);
}
sea.close();parent.close();
assert.equal(attempts,0);
process.stdout.write(JSON.stringify({attempts,rows}));
