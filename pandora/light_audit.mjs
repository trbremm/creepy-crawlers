// Additional counterfactual checks on frozen predictions. No refitting.
import {readFileSync} from 'node:fs';
import {join} from 'node:path';
import {predict,actions,attribute,observation} from './light_mind.mjs';
import {simulate} from './light_world.mjs';
const read=name=>JSON.parse(readFileSync(join(process.argv[2],name+'.json'),'utf8'));
const {programs,motor}=read('compiled');
const pool=actions(motor.table);
const rows=[],aliases=[],probes=[];
for(const {seed} of read('evidence').runs){
  for(const {model,exam,env} of read('run-'+seed).runs){
    for(const d of exam.data){
      if(d.condition!=='ordinary'||!['east','west','north','south'].includes(d.action.name))continue;
      const swapped={...d.action,angle:d.action.angle+Math.PI};
      const rival=predict(model,swapped,programs);
      rows.push({original:d.error,swapped:Math.abs(d.observed-rival.delta)});
    }
    const a=pool[22], p=predict(model,a,programs);
    const natural=simulate(a,env,seed);
    const lampTrace=natural.truth.map(v=>v.motion);
    const external=simulate(a,{...env,gradient:0,directional:0,occlusion:0,tiltGain:0,lag:0},seed,{lampTrace});
    if(JSON.stringify(natural.frames)!==JSON.stringify(external.frames))throw Error('Alias mismatch');
    aliases.push(attribute(model,p,observation(a,external.frames)).cause);
    // Choose before either follow-up. A repeated lamp sequence should be
    // independent of the action. An adaptive lamp is a separate control.
    const distance=(x,y)=>Math.hypot(...x.map((v,i)=>v-y[i]));
    const first=observation(a,natural.frames).trace;
    const choice=pool.map(action=>{
      const forecast=predict(model,action,programs).trace;
      return {action,forecast,gap:distance(forecast,first)};
    }).sort((x,y)=>y.gap-x.gap)[0];
    const flat={...env,gradient:0,directional:0,occlusion:0,tiltGain:0,lag:0};
    const second=simulate(choice.action,env,seed+1);
    const repeat=simulate(choice.action,flat,seed+1,{lampTrace});
    const adaptive=simulate(choice.action,flat,seed+1,{lampTrace:second.truth.map(v=>v.motion)});
    if(JSON.stringify(adaptive.frames)!==JSON.stringify(second.frames))throw Error('Adaptive mismatch');
    const closer=test=>{
      const trace=observation(choice.action,test.frames).trace;
      return distance(trace,choice.forecast)<distance(trace,first)?'move':'lamp';
    };
    probes.push([choice.action.name,closer(second),closer(repeat)]);
  }
}
const mean=k=>rows.reduce((s,r)=>s+r[k],0)/rows.length;
console.log({n:rows.length,original:mean('original'),swapped:mean('swapped'),aliases});
console.log(probes);

