import {readFileSync,writeFileSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import {observer} from '../cajal/observer.mjs';
import mendel from '../mendel/kraken_rhythm.cjs';
import {Sea} from '../docs/kraken/free.js';
import load from '../docs/tentacle/mujoco.js';
import {Clock,cases} from '../volumes/kraken_clock.mjs';
let attempts=0;
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=()=>{attempts++;throw Error('Offline');};
const root='kraken/results/rhythm-v1/',json=p=>JSON.parse(readFileSync(p));
const [folder,index,...names]=process.argv.slice(2),id=Number(index)||0,angle=[0,.37,-.29][id];
const {nodes,plasticity:g}=mendel.read({...json(root+'genome.json'),seed:[11,29,47][id]});
const sim=await load(),xml=json('docs/tentacle/tent.json').xml[8];
const body=Type=>new Type(sim,xml,nodes,g);
const start=(sea,c,fixed)=>{
  sea.reset();sea.drive='arms';
  const a=Math.cos(angle),b=Math.sin(angle);
  sea.food.forEach(([x,z],i)=>sea.place(i,[a*x-b*z,b*x+a*z]));
  sea.mj.mj_forward(sea.m,sea.d);
  const brain=sea.brain=new Clock(nodes,g,c);
  if(fixed){
    brain.cut.readOnly=true;
    const w=json(root+'live'+id+'.json').weights;
    brain.ring.forEach((l,i)=>l.rhythm.forEach((r,j)=>r.weights=w[Math.floor(i*8/brain.ring.length)*32+j].slice()));
  }
};
function arrival(c,closed,delta,quiet=false){
  const pair=[body(Sea),body(Sea)];
  pair.forEach(s=>start(s,c,false));
  const [a,b]=pair.map(s=>s.brain);
  b.lobes[0].history[0][0]+=delta;
  const sense=pair[0].sense();
  if(quiet)for(const key of Object.keys(sense))sense[key]=Array.isArray(sense[key])?sense[key].map(v=>Array.isArray(v)?v.map(()=>0):0):0;
  const first=a.ring.map(()=>null);
  let motor=null;
  for(let k=0;k<10;k++){
    const commands=pair.map(s=>closed?(s.step(),s.cmd):s.brain.step(sense));
    if(JSON.stringify(commands[0].torque)!==JSON.stringify(commands[1].torque))motor??=20*(k+1);
    a.frames.forEach((f,t)=>f.forEach((v,i)=>{
      if(v.some((x,j)=>Math.abs(x-b.frames[t][i][j])>1e-12))first[i]??=20*k+(t+1)*20/a.q;
    }));
  }
  pair.forEach(s=>s.close());
  return {first,motor};
}
if(index==='quiet'){
  const result={};
  for(const [name,c] of Object.entries(cases)){
    if(c.ms)continue;
    result[name]=arrival(c,false,.01,true);
  }
  console.log(JSON.stringify(result));assert.equal(attempts,0);process.exit(0);
}
if(index==='audit'){
  const result={};
  for(const [name,c] of Object.entries(cases)){
    if(c.ms)continue;
    const clamp=arrival(c,false,.01),live=arrival(c,true,.01);
    assert.ok(arrival(c,true,0).first.every(x=>x===null));
    if(c.cut)assert.ok(clamp.first.slice(1).every(x=>x===null));
    result[name]={clamp,live};
  }
  console.log(JSON.stringify(result));assert.equal(attempts,0);process.exit(0);
}
const group=json(0);
async function refined(){
  const url=new URL('../docs/kraken/',import.meta.url);
  const js=readFileSync(new URL('free.js',url),'utf8');
  assert.equal(js.split('.002').length,4);
  assert.equal(js.split('j<10;').length,2);
  const src=js.replaceAll('.002','.001').replace('j<10;','j<20;').replaceAll("from './","from '"+url.href);
  return (await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'))).Sea;
}
for(const name of names){
  const c=cases[name],sea=body(c.ms?await refined():Sea);
  for(const fixed of [true,false]){
    start(sea,c,fixed);
    const q=sea.brain.q,[x,z]=sea.massCenter,eye=observer(group,180);
    const tape=new Float64Array(400*q*256);
    let work=0,torque=0,saved,check,lo,hi;
    const save=()=>({body:sea.save(),mid:structuredClone(sea.brain.mid)});
    for(let k=0;k<2800;k++){
      sea.step();
      assert.equal(sea.cmd.jet,0);
      if(k===599)saved=save();
      if(k===649)check=save();
      work+=sea.effort;
      for(const row of sea.cmd.torque)for(const v of row)torque+=v*v;
      if(k%10===0){lo=Array(256).fill(Infinity);hi=Array(256).fill(-Infinity);}
      sea.brain.frames.forEach((frame,t)=>{
        for(let i=0;i<8;i++){
          const v=frame[c.dense?2*i:i];
          if(k>=2400)tape.set(v,((k-2400)*q+t)*256+i*32);
          else for(let j=0;j<32;j++){
            const h=i*32+j;
            lo[h]=Math.min(lo[h],v[j]);hi[h]=Math.max(hi[h],v[j]);
          }
        }
      });
      if(k<2400&&k%10===9){eye.choose();eye.observe(hi.map((v,j)=>v-lo[j]),Math.floor(k/10));}
    }
    const rest=sea.brain.lobes.flatMap(l=>l.material.map(m=>m.rest));
    const weights=sea.brain.lobes.flatMap(l=>l.rhythm.map(r=>r.weights));
    if(fixed)assert.deepEqual(weights,json(root+'live'+id+'.json').weights);
    if(name==='original'){
      const orig=json(root+(fixed?'readOnly':'live')+id+'.json');
      assert.ok(JSON.stringify(orig.rest)===JSON.stringify(rest)&&JSON.stringify(orig.weights)===JSON.stringify(weights),'baseline mismatch');
      assert.equal(orig.stats.at(-1).work,work);
    }
    const data={name,id,fixed,q,rest,work,torqueRms:Math.sqrt(torque/(2800*64)),meals:sea.meals,
      net:Math.hypot(sea.massCenter[0]-x,sea.massCenter[1]-z),
      hits:[0,1,2].map(j=>eye.rows.slice(180).filter(row=>row[j][1]>.25).length)};
    sea.restore(saved.body);
    const {lobes,reward}=sea.brain;
    sea.brain=Object.assign(new Clock(nodes,g,c),{lobes,reward,mid:saved.mid,cut:{readOnly:fixed}});
    for(let i=0;i<50;i++)sea.step();
    assert.ok(JSON.stringify(save())===JSON.stringify(check),'restart');
    const file=folder+'/'+name+id+Number(fixed);
    writeFileSync(file+'.bin',new Uint8Array(tape.buffer));
    writeFileSync(file+'.json',JSON.stringify(data));
    console.log(name,id,fixed);
  }
  sea.close();
}
assert.equal(attempts,0);
