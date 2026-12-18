import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {rectangles,stretch} from './spectrum.mjs';
import {word} from './retention.mjs';
import {regulate} from '../docs/kraken/retention.js';
import {advance} from '../docs/kraken/routes.js';

function readout(sea,rate,age,rule,remove){
  const g=sea.plasticity.routes;
  const copy=sea.brain.lobes.map(({history,retention,channel})=>({
    history,retention:structuredClone(retention),channel}));
  if(remove)copy.forEach((l,i)=>{
    l.retention.w=l.retention.w.map((v,j)=>v-remove[32*i+j]);
  });
  const level=regulate(copy,g,{pulse:1,eye:Array(8).fill(0)},0,{});
  const phase=rule*(age%2?-1:1);
  const responses=[3,4].map(bits=>{
    const q=structuredClone(copy[6].channel);
    const pulses=word(bits,rate,2);
    for(let t=0;t<=124;t++)advance(q,g,Number(pulses.includes(t)),0,{lock:true},0,level);
    return {bits,drive:q.drive,target:phase*(bits===3?1:-1)};
  });
  return {age,level,phase,responses};
}
export function run({id,school,sea,trial,folder,offer,job}){
  const gaps=rectangles()[0],rate=id+1;
  const born=school(1,gaps,[-1,0,1].map(offset=>gaps.map(d=>stretch(d+offset,rate))));
  const histories=[];
  const dose=job==='dose',fuel=job==='fuel';
  for(const initial of [1,-1])for(const skip of (dose?[0,8]:[0])){
    let remove;
    sea.restore(born);
    sea.brain.cut.lock=true;
    const checkpoints=new Map(),history=[],choices=[];
    const sense=sea.sense.bind(sea);
    let pulse=0;
    sea.sense=()=>({...sense(),pulse});
    for(let n=1;n<=(dose?28:20);n++){
      const age=sea.t-born.t;
      assert.equal(age,131*(n-1));
      sea.brain.cut.noGlandLearning=n<=skip;
      const rule=dose?initial*(n>12?-1:1):(n>4&&n<=12?-1:1)*initial;
      const bits=[3,3,4,4][(n-1)%4];
      const side=rule*(age%2?-1:1)*(bits===3?1:-1);
      const schedule=word(bits,rate,0),probes=[],subtract=[];
      let level,drive;
      for(let t=0;t<131;t++){
        pulse=Number(schedule.includes(t));
        if(t===124){
          sea.foodCount=1;
          offer(0,side,1.285,2.1);
        }else if(t===125){
          sea.foodCount=0;
          sea.place(0,[20,20]);
        }
        if(t===124||t===125)sea.mj.mj_forward(sea.m,sea.d);
        sea.step();
        if(t===124){
          assert.equal(sea.d.ncon,0);
          const l=sea.brain.lobes[6];
          level=l.retention.level;
          drive=l.channel.drive;
        }
        if(t>=129&&remove)subtract.push(readout(sea,rate,age+t,rule,remove));
        if(t>=129)probes.push(readout(sea,rate,age+t,rule));
      }
      const weights=sea.brain.lobes.flatMap(l=>l.retention.w);
      assert.ok(weights.every(w=>Math.abs(w)<1));
      if(dose&&n===8&&!skip)remove=weights;
      history.push({n,age,rule,bits,side,level,drive,probes,...(dose?{subtract}:{}),norm:Math.hypot(...weights)});
      if(n%4===0)checkpoints.set(n,sea.save());
    }
    pulse=0;
    if(!dose)for(let t=0;t<400;t++)sea.step();
    checkpoints.set('wait',sea.save());
    delete sea.sense;
    if(dose){
      histories.push({initial,skip,history});
      writeFileSync(folder+'/dose'+id+'.json',JSON.stringify(histories)+'\n');
      console.log(id,initial,skip,history.slice(12).map(h=>h.probes.filter(p=>(p.level-.96)*p.phase>0).length).join(''));
      continue;
    }
    histories.push({initial,history,choices});
    console.log(id,initial,history.map(h=>h.probes.filter(p=>(p.level-.96)*p.phase>0).length).join(''));
    for(const [n,saved] of checkpoints){
      if(fuel&&n<12)continue;
      assert.deepEqual(saved.lobes.map(l=>l.channel.weights),born.lobes.map(l=>l.channel.weights));
      const rule=(n===8||n===12?-1:1)*initial;
      const old=n===12?4:n===20||n==='wait'?12:null;
      const branches=fuel?{live:saved,supported:saved}:{live:saved};
      if(old){
        const prior=structuredClone(saved);
        prior.lobes.forEach((l,i)=>l.retention.w=checkpoints.get(old).lobes[i].retention.w.slice());
        branches.prior=prior;
      }
      for(const delay of [14,15])for(const bits of [3,4]){
        const target=rule*(delay%2?-1:1)*(bits===3?1:-1);
        const onsets=word(bits,rate,2).map(t=>t+delay);
        let pose;
        for(const [name,state] of Object.entries(branches)){
          let level,energy;
          const {before,...r}=trial(null,delay+120,{school:state,cut:{lock:true},onsets,
            window:fuel?160:110,lag:4,angle:1.14,r:1.53,audit:true,
            observe:(s,t)=>{
              if(t===-1){
                level=s.brain.lobes[0].retention.level;
                energy=s.energy;
                if(fuel&&name!=='live')s.energy=Math.min(1,s.energy+.25);
              }
            }});
          if(pose)assert.deepEqual(before,pose);
          pose=before;
          if(name==='supported')assert.deepEqual(r.flow,choices.at(-1).flow);
          choices.push({n,delay,bits,name,level,target,...(fuel?{energy}:{}),...r});
        }
      }
      console.log(id,initial,n,choices.filter(r=>r.n===n&&r.name==='live'&&r.target===r.first&&r.held>=25).length);
      writeFileSync(folder+(fuel?'/fuel':'/life')+id+'.json',JSON.stringify(histories)+'\n');
    }
  }
}
