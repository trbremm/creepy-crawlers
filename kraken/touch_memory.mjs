import {readFileSync,writeFileSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';

import mendel from '../mendel/kraken_rhythm.cjs';
import {Sea,angles} from '../docs/kraken/free.js';
import load from '../docs/tentacle/mujoco.js';
import {createHash} from 'node:crypto';
let attempts=0;
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=function denied(){
  attempts++; throw Error('Disconnected');
};
const json=p=>JSON.parse(readFileSync(p));
const folder=process.argv[2],id=Number(process.argv[3]),angle=[0,.37,-.29][id];
const genome={...json(folder+'/genome.json'),seed:[11,29,47][id]};
assert.throws(()=>mendel.read({...genome,target:1}));
const {nodes,plasticity}=mendel.read(genome);
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes,plasticity);

sea.drive='arms';
const digest=()=>createHash('sha256').update(JSON.stringify(sea.save())).digest('hex');
const cells=()=>sea.brain.lobes.flatMap(l=>l.material);

function start(mode,learned){
  sea.foodCount=undefined;
  sea.reset();
  const a=Math.cos(angle),b=Math.sin(angle);
  sea.food.forEach(([x,z],i)=>sea.place(i,[a*x-b*z,b*x+a*z]));
  sea.mj.mj_forward(sea.m,sea.d);
  if(mode==='readOnly')sea.brain.lobes.flatMap(l=>l.rhythm).forEach((c,j)=>c.weights=learned[j].slice());
  sea.brain.cut[mode]=true;
}
const rest=()=>cells().map(m=>m.rest);
const held=json('kraken/results/active-v1/normal.json').held;
const results={};
for(const mode of ['live','noCredit']){
  const previous=json(folder+'/'+mode+id+'.json');
  start(mode);
  for(let t=0;t<2800;t++)sea.step();
  assert.equal(digest(),previous.digest);
  const birth=sea.save(),tape=[],levels=[];
  for(let t=0;t<70;t++){levels.push(sea.brain.reward.level);sea.step();tape.push(sea.last);}
  const end=rest();
  const maps=[];
  for(let arm=-1;arm<8;arm++){
    sea.restore(birth);
    sea.brain.cut[mode]=true;
    const series=[];
    for(const [t,s] of tape.entries()){
      const touch=s.touch.map(r=>r.slice());
      if(t<20&&arm>=0)touch[arm][7]=1;
      sea.brain.reward.level=levels[t];
      sea.brain.step({...s,touch});
      if(t===19||t===69)series.push(rest());
    }
    if(arm===-1)assert.deepEqual(rest(),end);
    maps.push(series);
  }
  const tests=[0,1].map(time=>maps.slice(1).map((series,arm)=>{
    const score=angles.map((_,j)=>Math.hypot(...series[time].slice(j*32,j*32+32)
      .map((v,k)=>v-maps[0][time][j*32+k])));
    const best=Math.max(...score);
    const guess=best>1e-12&&score.filter(v=>v===best).length===1?score.indexOf(best):-1;
    return {arm,guess,score};
  }));
  function reach(offer,source,erase=false){
    start('readOnly',previous.weights);
    const map=maps[erase?0:source+1][1];
    cells().forEach((m,j)=>m.bend=m.rest=map[j]);
    sea.foodCount=1;
    for(let i=1;i<8;i++)sea.place(i,[20+i,20]);
    const [arm,offset,r]=held[offer],a=angles[arm]+offset;
    sea.place(0,[r*Math.cos(a),r*Math.sin(a)]);
    sea.mj.mj_forward(sea.m,sea.d);
    let first=-1,longest=0,streak=0;
    const torque=[];
    for(let t=0;t<120;t++){
      sea.step();
      const hit=sea.last.touch.some(row=>row.some(Boolean));
      if(hit&&first<0)first=t;
      streak=hit?streak+1:0;
      longest=Math.max(longest,streak);
      torque.push(sea.cmd.torque.flat());
    }
    return {first,longest,torque};
  }
  const reaches=[0,5].map(offer=>{
    const arm=held[offer][0];
    const a=reach(offer,arm),b=reach(offer,7-arm);
    const rms=a.torque.map((r,t)=>Math.hypot(...r.map((v,k)=>v-b.torque[t][k]))/8);
    delete a.torque;delete b.torque;
    return {arm,same:a,opposite:b,rms};
  });
  if(!id)assert.deepEqual(reach(0,1,true),reach(0,6,true));
  results[mode]={digest:previous.digest,already:tape.slice(0,20).map(s=>s.touch.map(r=>r[7])),
    tests,reaches,maps};
  console.log(id,mode,tests.map(a=>a.filter(r=>r.arm===r.guess).length),
    reaches.map(r=>[r.same.first,r.opposite.first,Math.max(...r.rms)]));
}
sea.close();
assert.equal(attempts,0);
writeFileSync('kraken/results/touch-memory-'+id+'.json',JSON.stringify(results,null,2)+'\n');
