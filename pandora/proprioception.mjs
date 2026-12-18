// The intervention harness owns the mechanics. No condition, gain,
// stimulus marker, success bit or label is passed to the predictors.
import {readFileSync} from 'node:fs';
import {tissue} from '../volumes/voice.mjs';
import {active} from '../volumes/reafference.mjs';
import {develop} from '../volumes/proprioception.mjs';
const {board,seed,start,ticks,train=false,delivery=1,extra=0,offset=0,
       passive=false,taps=[],mixed=false,mask=[],save=false}=JSON.parse(readFileSync(0,'utf8'));
const {mesh,g,sites,gain}=board;
const body=tissue({...mesh,ports:[]},start?.body);
const source=active(board,seed,start?.source);
const modes=train?['local']:['local','downstream','delayed','noise','dropout'];
const organs={},events={};
for(const m of modes){
  organs[m]=develop(g,structuredClone(start?.organs[m]??start?.organs.local));
  events[m]={intent:[],external:[],replacement:[]};
}
const zero=Array(8).fill(0);
let previous=start?.previous??zero;
let rng=start?.rng??seed+797;
function noise(){
  rng=(Math.imul(rng,1664525)+1013904223)>>>0;
  return (rng/2147483648-1)*gain*.05;
}
const frames=[],moves=[],outside=[],replaced=[],samples=[];
let j=0;
for(let t=0;t<ticks;t++){
  const motor=passive?zero:source.step(body.displacement(sites));
  const contact=motor.some(Boolean)||taps[j]?.[0]===t;
  // Unit mass. Sample velocity change across the actuator impulse,
  // then again across the complete load for the placement control.
  const velocities=()=>{
    if(!contact)return zero;
    const v=body.save().v;
    return mesh.inputs.map(i=>v[i]);
  };
  const initial=velocities();
  const read=()=>velocities().map((v,k)=>(v-initial[k])*gain);
  const interventions=[];
  motor.forEach((v,k)=>{
    if(!v)return;
    moves.push([t,k,v]);
    const [fraction,tap]=mask.length?(mask[moves.length-1]?[0,1]:[1,0]):
      mixed?[[1,0],[0,1],[0,0],[1,1]][(moves.length-1)%4]:[delivery,extra];
    body.excite(mesh.inputs[k],fraction*v);
    if(tap)interventions.push([t,(k+offset)%8,tap]);
    if(fraction<1&&tap&&offset===0)replaced.push([t,k]);
  });
  const local=read();
  while(j<taps.length&&taps[j][0]===t)interventions.push(taps[j++]);
  for(const hit of interventions){
    body.excite(mesh.inputs[hit[1]],hit[2]);
    outside.push(hit);
  }
  const total=read();
  if(contact)samples.push([t,local,total]);
  body.step({});
  const x=body.displacement(sites);
  frames.push(x);
  const channels={local,downstream:total,delayed:previous,
    noise:local.map(v=>v+noise()),dropout:zero};
  for(const m of modes){
    const r=organs[m].step(x,motor,channels[m],train);
    for(const key of Object.keys(r))for(const k of r[key])events[m][key].push([t,k]);
  }
  previous=local;
}
if(j!==taps.length)throw Error('unused tap');
const end=save?{body:body.save(),source:source.save(),previous,rng,
  organs:Object.fromEntries(modes.map(m=>[m,organs[m].save()]))}:undefined;
console.log(JSON.stringify({end,moves,frames,events,outside,replaced,samples}));
