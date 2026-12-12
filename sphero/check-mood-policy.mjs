import {apartment,localizer} from '../docs/bolt/light-loop.js';
import {policies} from '../docs/bolt/mood-policy-weights.js';
import {logits} from '../docs/bolt/mood-policy.js';
import assert from 'node:assert/strict';
import {lagWeights,pool} from '../docs/bolt/mood-memory.js';

for(let n=1;n<=8;n++){
  const direct=Array.from({length:n},(_,i)=>{
    let w=0;
    for(let d=1;d<=i+1;d++)if((i+1)%d===0)w+=1/(i+1);
    return w;
  });
  const sum=direct.reduce((a,b)=>a+b);
  assert(lagWeights(n,'zeta').every((v,i)=>Math.abs(v-direct[i]/sum)<1e-12));
  assert(Math.abs(pool(direct.map(()=>[3]),'zeta')[0]-3)<1e-12);
}

for(const model of policies)for(const net of [model.route,model.admit]){
  const y=logits(net.example,net);
  assert(y.every((v,i)=>Math.abs(v-net.logits[i])<.001));
}
const fresh=process.argv.includes('--fresh');
const zeta=process.argv.includes('--zeta');
const seeds=Array.from({length:zeta?24:fresh?32:8},(_,i)=>zeta?1190001+191*i:fresh?850001+139*i:11+i);
const scenes=['day','steady','pace','dark','uniform','diffuse','extra','cloud','outage','detour'];
const arms=zeta?['pascal','equal','harmonic','zeta'].map(mode=>[mode,0]):
  [['mood',0],['pascal',0],['pascal',1],['pascal',2],['recent',0],['equal',0]];
const median=a=>{
  a.sort((x,y)=>x-y);
  return +((a[a.length/2-1]+a[a.length/2])*50).toFixed(2);
};
function run(room,mode,k,density){
  const read=localizer(mode,undefined,undefined,k),{path,start}=room;
  let calls=0,hits=0,far=0;
  const errors=[[],[],[]],modes=[0,0,0];
  const before=performance.now();
  for(let i=0;i<path.length;i++){
    const {reading,pass,pos}=path[i];
    // Half-rate photometry using zero-order hold. Inertial stream stays full rate.
    const input=density===.5&&i%2?{...reading,lux:path[i-1].reading.lux}:reading;
    const r=read(input,pass===0);
    errors[pass].push(Math.hypot(r.pos[0]+start[0]-pos[0],r.pos[1]+start[1]-pos[1]));
    if(pass!==1)continue;
    if(r.feeling){
      calls+=r.feeling.calls;
      modes[['Familiar','Investigating','Resting'].indexOf(r.feeling.action)]++;
    }
    if(r.match!==undefined){
      hits++;
      const p=path[r.match].pos;
      far+=Math.hypot(pos[0]-p[0],pos[1]-p[1])>.4;
    }
  }
  return {ms:performance.now()-before,calls,hits,far,modes,errors};
}
for(const [mode,k] of arms)run(apartment({seed:17}),mode,k,1);
let ok=true;
for(const density of [1,.5]){
  const rows=arms.map(()=>({}));
  for(const scene of scenes){
    if(density===.5&&!scenes.slice(0,5).includes(scene))continue;
    const rooms=seeds.map(seed=>apartment({seed,scene}));
    for(const [j,[mode,k]] of arms.entries()){
      const traces=rooms.map(room=>run(room,mode,k,density));
      const total=key=>traces.reduce((a,t)=>a+t[key],0);
      const err=pass=>median(traces.flatMap(t=>t.errors[pass]));
      const row={cm:err(1),last:err(2),far:total('far'),hits:total('hits'),scans:total('calls')/rooms.length,
        ms:+(total('ms')/rooms.length).toFixed(2),modes:[0,1,2].map(n=>traces.reduce((a,t)=>a+t.modes[n],0))};
      rows[j][scene]=row;
      console.log(density,scene,mode,k,JSON.stringify(row));
    }
  }
  if(density===1&&!zeta){
    const ref=rows[0];
    for(const m of rows.slice(1,4)){
      const pass=m.steady.scans<.65*ref.steady.scans&&!m.dark.hits&&!m.uniform.hits&&m.day.far<=3&&
        m.dark.last<35&&['day','steady','pace'].every(s=>m[s].cm<=ref[s].cm+3);
      console.log('passed',pass);
      ok&&=pass;
    }
  }
}
if(fresh)assert(ok);
