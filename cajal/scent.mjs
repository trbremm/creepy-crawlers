// Offline, identical chemical playback with live bodies and physical meals.
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {grow,restore,save,foods} from '../docs/kraken/lagoon.mjs';
import {blank,tide,samplePlume} from '../docs/kraken/plume.mjs';
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=()=>{throw Error('offline')};
const [out,index='0',variant='native']=process.argv.slice(2);
mkdirSync(out,{recursive:true});
const id=Number(index),lag=(variant==='later'||variant.endsWith('24'))?24:12;
import general from '../mendel/kraken_questions.cjs';
import mendel from '../mendel/kraken_scent.cjs';
assert.ok(['native','bridge','later','general','general24','generalAdapt','generalAdapt24','generalPhase','generalPhase24'].includes(variant));
const seed=JSON.parse(readFileSync('docs/kraken/lagoon-birth.json'));
if(variant!=='native'){
  const parent=JSON.parse(readFileSync('kraken/results/childhood-v1/genome.json'));
  const {nodes,plasticity}= (variant.startsWith("general")?general:mendel).read({parent,version:variant.includes("Phase")?3:variant.includes("Adapt")?2:1,depth:48,rate:.45});
  const {association,questions,...base}=plasticity;
  assert.deepEqual(base,seed.plasticity);
  assert.deepEqual(nodes,seed.nodes);
  seed.plasticity=plasticity;
}
const sea=grow(await load(),seed);
sea.brain.lobes=structuredClone(seed.joined);
const avg=v=>v.reduce((a,b)=>a+b)/v.length;
const cues=[15,96,185],testAt=275;
const zero={nose:Array(8).fill(0),chemical:Array.from({length:8},()=>Array(8).fill(0))};
const step=(odor=zero,meal=false)=>{
  const w=sea.environment,prior=sea.meals;
  if(meal)w.feed(sea,sea.center);
  const ordinary=w.illuminate;
  w.illuminate=function(body,s){
    ordinary.call(this,body,s);
    s.nose=odor.nose;s.chemical=odor.chemical;
  };
  sea.step();
  delete w.illuminate;
  if(meal)w.dwell[foods[(w.next-1)%foods.length]]=1e7;
  assert.equal(sea.meals-prior,Number(meal));
  const l=sea.brain.lobes;
  return {h:sea.last.hunger,relief:sea.last.hunger-avg(l.map(a=>a.learn[26].forecast)),
    contact:avg(l.flatMap(a=>a.learn.slice(0,8).map(x=>x.forecast))),
    bulb:avg(l.map(a=>a.odor.bulb)),torque:sea.cmd.torque.flat()};
};
const w=sea.environment;
w.settings.sun=0;w.settings.source=0;w.plume=blank();
for(const i of foods){sea.place(i,[10+i,10]);w.dwell[i]=1e7}
sea.gut=.08;
sea.mj.mj_forward(sea.m,sea.d);
for(let t=0;t<[20,48,77][id];t++)step();
const start=save(sea);
const [cx,cy]=sea.center,a=sea.d.qpos[2]+[0,.6,-.6][id];
const source=[cx+.48*Math.cos(a),cy+.48*Math.sin(a)];
const plume={plume:blank(),current:[0,0],noSource:true};
const tape=Array.from({length:4},()=>{
  plume.plume=tide(plume.plume,[0,0],[source]);
  const s={};samplePlume(sea,plume,s);return s;
});
const smell=t=>tape[t]??zero;
const cases={paired:[lag,lag,lag],empty:[],jitter:[43,4,34]};
const report={id,variant,lag,cues,testAt,tape,groups:{}};
function compact(x){const {torque,...v}=x;return v}
function probe(state,odor){
  restore(sea,state);
  return Array.from({length:55},(_,t)=>step(odor?smell(t):zero));
}
for(const [name,delays] of Object.entries(cases)){
  restore(sea,start);
  const meals=delays.map((d,i)=>cues[i]+d);
  const rows=[];
  for(let t=0;t<testAt;t++){
    const cue=cues.find(u=>t>=u&&t<u+4);
    rows.push(compact(step(cue===undefined?zero:smell(t-cue),meals.includes(t))));
  }
  const trained=save(sea);
  const record=report.groups[name]={meals,count:sea.meals,training:rows,probes:{}};
  for(const standard of [false,true]){
    const state=structuredClone(standard?start:trained);
    if(standard){
      state.body.lobes=structuredClone(trained.body.lobes);
      state.body.swimReward=structuredClone(trained.body.swimReward);
    }
    const cue=probe(state,true),air=probe(state,false);
    const trace=cue.map((r,t)=>({cue:compact(r),air:compact(air[t]),
      delta:r.relief-air[t].relief,motor:Math.hypot(...r.torque.map((v,k)=>v-air[t].torque[k]))}));
    if(variant!=='native'&&name==='paired'){
      state.extra.cut.noAssociation=true;
      const disconnected=probe(state,true),blank=probe(state,false);
      trace.forEach((v,t)=>{
        v.cut=disconnected[t].relief-blank[t].relief;
        v.motorCut=Math.hypot(...cue[t].torque.map((x,k)=>x-disconnected[t].torque[k]));
      });
    }
    record.probes[standard?'common':'live']=trace;
    console.log(id,name,standard,sea.meals,trace[lag].delta,Math.max(...trace.map(v=>Math.abs(v.delta))),Math.max(...trace.map(v=>v.motor)));
  }
}
writeFileSync(out+'/'+variant+id+'.json',JSON.stringify(report)+'\n');
sea.close();
