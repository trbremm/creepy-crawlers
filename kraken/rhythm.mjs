import {readFileSync,writeFileSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import {observer} from '../cajal/observer.mjs';
import mendel from '../mendel/kraken_rhythm.cjs';
import {Sea} from '../docs/kraken/free.js';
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
const groups=json(0);
sea.drive='arms';
const digest=()=>createHash('sha256').update(JSON.stringify(sea.save())).digest('hex');
const cells=()=>sea.brain.lobes.flatMap(l=>l.material);
const weights=()=>sea.brain.lobes.flatMap(l=>l.rhythm.map(c=>c.weights.slice()));
function start(mode,learned){
  sea.reset();
  const a=Math.cos(angle),b=Math.sin(angle);
  sea.food.forEach(([x,z],i)=>sea.place(i,[a*x-b*z,b*x+a*z]));
  sea.mj.mj_forward(sea.m,sea.d);
  if(mode==='readOnly')sea.brain.lobes.flatMap(l=>l.rhythm).forEach((c,j)=>c.weights=learned[j].slice());
  sea.brain.cut[mode]=true;
}
function watch(tape){
  return groups.map(g=>{
    const v=observer(g,180);
    for(let i=0;i<240;i++){
      v.choose();
      const slice=tape.slice(10*i,10*i+10);
      v.observe(slice[0].map((_,k)=>{
        const x=slice.map(r=>r[k]);
        return Math.max(...x)-Math.min(...x);
      }),i);
    }
    return {seed:g.seed,rows:v.rows};
  });
}
let learned;
for(const mode of ['live','noCredit','readOnly']){
  start(mode,learned);
  const [x,z]=sea.massCenter;
  const tape=[],stats=[],body=[];
  let saved,check,work=0,torque=0;
  for(let t=0;t<2800;t++){
    sea.step();
    assert.equal(sea.cmd.jet,0);
    if(t===599)saved=sea.save();
    if(t===649)check=digest();
    tape.push(sea.brain.lobes.flatMap(l=>l.history[0]));
    work+=sea.effort;
    torque+=sea.cmd.torque.flat().reduce((s,v)=>s+v*v,0);
    if(t%50===49){
      const sites=cells();
      stats.push({sat:sites.filter(m=>Math.abs(m.rest)>=.34999).length,
        shifted:sites.filter(m=>Math.abs(m.rest)>.001).length,
        mean:sites.reduce((s,m)=>s+Math.abs(m.rest),0)/256,
        work,torque,net:Math.hypot(sea.massCenter[0]-x,sea.massCenter[1]-z)});
    }
    if(!id&&mode!=='noCredit'&&t%2===1&&t>=2400)
      body.push({center:sea.center,arms:sea.arms,angle:sea.d.qpos[2],food:sea.food,rest:cells().map(m=>m.rest)});
  }
  const result={mode,angle,seed:genome.seed,stats,rest:cells().map(m=>m.rest),weights:weights(),
    meals:sea.meals,digest:digest()};
  if(mode==='live')learned=result.weights;
  if(mode==='noCredit')assert.ok(result.weights.flat().every(x=>x===0));
  if(mode==='readOnly')assert.deepEqual(result.weights,learned);
  sea.restore(saved);
  sea.brain.cut[mode]=true;
  for(let t=0;t<50;t++)sea.step();
  assert.equal(digest(),check);
  const file=folder+'/'+mode+id;
  writeFileSync(file+'.bin',new Uint8Array(new Float64Array(tape.flat()).buffer));
  if(body.length)writeFileSync(file+'-body.json',JSON.stringify(body));
  result.eyes=watch(tape);
  writeFileSync(file+'.json',JSON.stringify(result)+'\n');
  console.log(id,mode,stats.at(-1));
}
sea.close();
assert.equal(attempts,0);
