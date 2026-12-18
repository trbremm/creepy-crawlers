import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {active} from '../volumes/reafference.mjs';
import {tissue} from '../volumes/voice.mjs';
import {develop} from '../volumes/inquiry.mjs';

const {board,seed,lags,worlds,window,noise,split}=JSON.parse(readFileSync(0,'utf8'));
const {mesh,sites,gain,sync,inquiry:g}=board;
const zero=()=>Array(8).fill(0);
function run(n,world,mode,start,schedule=[],offset=0){
  const practice=world==='practice';
  const body=tissue({...mesh,ports:[]},start?.body);
  const brain=active(board,seed,start?.brain);
  const ear=develop(board,start?.ear);
  const s=structuredClone(start?.wire??{x:[],y:[],next:zero()});
  const trace=createHash('sha256');
  const result={moves:[],probes:[],truth:[],answers:[],doubts:[],reports:[],unverified:[],faceMagnitude:0};
  const replay=new Map();
  for(const [t,k] of schedule){
    if(!replay.has(t))replay.set(t,zero());
    replay.get(t)[k]=-g.reverse;
  }
  for(let i=0;i<n;i++){
    const t=i+offset;
    const motor=brain.step(body.displacement(sites));
    const probe=mode==='live'?s.next:replay.get(t)??zero();
    const band=Math.floor(t/173)%2;
    const failing=t<window&&(world==='loss'||(world==='switch'&&band===0));
    const replace=t<window&&(['substitute','all'].includes(world)||
                                 (world==='switch'&&band===1));
    const command=motor.map((v,k)=>v+probe[k]);
    const impulses=[],external=[];
    if(world==='taps'&&t<window&&t%47===13)external.push([Math.floor(t/47)%8,1]);
    motor.forEach((v,k)=>{
      if(v){
        result.moves.push([t,k]);
        if(replace)result.truth.push([t,k]);
        impulses.push([k,v]);
      }
      if(probe[k]){
        result.probes.push([t,k]);
        impulses.push([k,probe[k]]);
      }
    });
    // Load intervention depends on physical impulse magnitude alone.
    // In 'all' even the smallest impulse is intercepted.
    const transmitted=impulses.filter(pair=>{
      if(!replace||(world!=='all'&&Math.abs(pair[1])<.5))return true;
      external.push(pair);
      return false;
    });
    function velocity(){
      if(!transmitted.length)return zero();
      const v=body.save().v;
      return mesh.inputs.map(j=>v[j]);
    }
    const before=velocity();
    for(const [k,v] of transmitted)body.excite(mesh.inputs[k],v);
    const delivery=velocity().map((v,k)=>(v-before[k])*gain);
    for(const [k,v] of external)body.excite(mesh.inputs[k],v);
    body.step({});
    const face=body.displacement(mesh.inputs);
    probe.forEach((v,k)=>{if(v)result.faceMagnitude+=Math.abs(face[k]);});
    trace.update(Buffer.from(new Float64Array(face).buffer));
    s.x.push(body.displacement(sites));
    s.y.push(face.map((v,k)=>failing?0:delivery[k]+sync.mount*v));
    const x=s.x.length>lags[0]?s.x.shift():Array(16).fill(0);
    const y=s.y.length>lags[1]?s.y.shift():zero();
    const heard=practice?y:y.map((v,k)=>v+noise[t][k]);
    const a=ear.step(x,heard,command,practice,mode==='cut');
    s.next=a.motorOut;
    for(const key of ['reports','unverified','doubts'])
      for(const k of a[key])result[key].push([t,k]);
    for(const row of a.answers)result.answers.push([t,...row]);
  }
  result.motionHash=trace.digest('hex');
  return {result,end:{body:body.save(),brain:brain.save(),ear:ear.save(),wire:s}};
}

const learned=run(3000,'practice','live').end;
const results={};
const duration=2*window+sync.depth+2*sync.transit+g.deadline;
for(const world of worlds){
  const trial=run(duration,world,'live',learned);
  // Permute times within each half so both arms act under the same exposure.
  let z=seed;
  const times=Array.from({length:duration},(_,t)=>t);
  for(const [lo,hi] of [[0,window],[window,duration]]){
    for(let i=hi-1;i>lo;i--){
      z=(Math.imul(z,1664525)+1013904223)>>>0;
      const j=lo+Math.floor((i-lo+1)*z/4294967296);
      [times[i],times[j]]=[times[j],times[i]];
    }
  }
  const schedule=trial.result.probes.map(([t,k])=>[times[t],k]);
  const replay=run(duration,world,'replay',learned,schedule);
  const off=run(duration,world,'off',learned);
  const cut=run(duration,world,'cut',learned,trial.result.probes);
  if(JSON.stringify(cut.result.probes)!==JSON.stringify(trial.result.probes)||
     cut.result.motionHash!==trial.result.motionHash||
     JSON.stringify(cut.end.body)!==JSON.stringify(trial.end.body))throw Error('physical cut drift');
  if(split&&world==='substitute'){
    const mid=trial.result.probes[0][0]+1;
    const a=run(mid,world,'live',learned);
    const b=run(duration-mid,world,'live',JSON.parse(JSON.stringify(a.end)),[],mid);
    if(JSON.stringify(b.end)!==JSON.stringify(trial.end))throw Error('restart state');
    for(const k of Object.keys(b.result))if(Array.isArray(b.result[k])&&
      JSON.stringify(a.result[k].concat(b.result[k]))!==JSON.stringify(trial.result[k]))
        throw Error('restart '+k);
  }
  results[world]={live:trial.result,replay:replay.result,off:off.result,cut:cut.result};
}
console.log(JSON.stringify({results,calibration:learned.ear.local.total/learned.ear.local.count,
  estimates:learned.ear.reader.timing.planes.map(p=>p.lag)}));
