import {regulate} from '../docs/kraken/retention.js';
import {advance} from '../docs/kraken/routes.js';
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {rectangles,stretch} from './spectrum.mjs';
export function run({id,school,sea,trial,folder,job,offer}){
  const gaps=rectangles()[0];
  const lessons=[-1,0,1].map(offset=>gaps.map(d=>stretch(d+offset,id+1)));
  const born=school(1,gaps,lessons);
  if(job!=='pulseSurvey')return tides({born,sea,id,trial,offer,folder,job});
  const rows=[];
  for(let t=0;t<560;t++){
    sea.step();
    rows.push(sea.brain.lobes.map(l=>l.history[0].map((v,j)=>v-l.history[1][j])));
  }
  writeFileSync(folder+'/survey'+id+'.json',JSON.stringify(rows)+'\n');
}

export function word(bits,rate,noise){
  const onsets=[0];
  for(let j=0;j<3;j++){
    const d=(bits>>j)&1?14:19;
    onsets.push(40*j+stretch(d+(j===1?-noise:noise),rate),40*(j+1));
  }
  return onsets;
}
function tides({born,sea,id,trial,offer,folder,job}){
  const train=[],rows=[];
  function teach(convention,disabled){
    sea.restore(born);
    Object.assign(sea.brain.cut,{lock:true,noGlandLearning:disabled});
    let pulse=0;
    const sense=sea.sense.bind(sea);
    sea.sense=()=>({...sense(),pulse});
    for(const bits of [3,3,4,4]){
      const age=sea.t-born.t;
      const prior=bits===3?1:-1;
      const side=prior*convention*(age%2?-1:1);
      const schedule=word(bits,id+1,0);
      for(let t=0;t<131;t++){
        pulse=Number(schedule.includes(t));
        if(t===124){
          sea.foodCount=1;
          offer(0,side,1.285,2.1);
        }
        if(t===125){
          sea.foodCount=0;
          sea.place(0,[20,20]);
        }
        if(t===124||t===125)sea.mj.mj_forward(sea.m,sea.d);
        sea.step();
        if(t===124){
          assert.equal(sea.d.ncon,0);
          const cells=sea.brain.lobes.map(l=>l.retention);
          train.push({convention,disabled,age,bits,side,level:cells[0].level,
            norm:Math.hypot(...cells.flatMap(c=>c.w))});
        }
      }
    }
    delete sea.sense;
    return sea.save();
  }
  const strong=born.plasticity.routes.retention.slope===40;
  if(job==='tideFilm'){
    const school=teach(1,false);
    for(const delay of [14,15]){
      let level;
      const r=trial(null,delay+120,{school,cut:{lock:true},onsets:word(3,id+1,2).map(t=>t+delay),
        film:true,window:110,lag:4,angle:1.14,r:1.53,
        observe:(s,t)=>{if(t===-1)level=s.brain.lobes[0].retention.level;}});
      rows.push({...r,level,delay,target:delay===14?1:-1});
    }
    writeFileSync(folder+'/film.json',JSON.stringify(rows)+'\n');
    return;
  }
  const twins=[teach(1,false),teach(-1,false)];
  if(job==='phaseTest'){
    for(const [index,saved] of twins.entries()){
      const g=saved.plasticity.routes;
      sea.restore(JSON.parse(JSON.stringify(saved)));
      sea.brain.cut.lock=true;
      for(let delay=0;delay<128;delay++){
        sea.step();
        const lobes=sea.brain.lobes.map(({channel,history,retention})=>({
          channel,history,retention:structuredClone(retention)}));
        const level=regulate(lobes,g,{pulse:1,eye:Array(8).fill(0)},0,{});
        const stable=(index?-1:1)*(delay%2?-1:1);
        for(let bits=0;bits<8;bits++){
          const schedule=word(bits,id+1,2);
          const signs=[0,1,2].map(j=>(bits>>j)&1?1:-1);
          const target=stable===1?Math.sign(signs.reduce((a,b)=>a+b)):signs[2];
          const q=structuredClone(lobes[6].channel);
          for(let t=0;t<=124;t++)advance(q,g,Number(schedule.includes(t)),0,{lock:true},0,level);
          rows.push({index,delay,bits,level,stable,target,drive:q.drive});
        }
      }
    }
    writeFileSync(folder+'/phase'+id+'.json',JSON.stringify(rows)+'\n');
    return;
  }
  for(const convention of [1,-1]){
    const live=twins[convention===1?0:1];
    const donor=twins[convention===1?1:0];
    const swap=structuredClone(live);
    swap.lobes.forEach((l,i)=>l.retention.w=donor.lobes[i].retention.w.slice());
    const frozen=teach(convention,true);
    assert.ok(frozen.lobes.every(l=>l.retention.w.every(v=>v===0)));
    for(const r of [live,frozen])assert.deepEqual(r.lobes.map(l=>l.channel.weights),born.lobes.map(l=>l.channel.weights));

    for(const delay of (strong?[14,15,34,35]:[14,15])){
      const stable=convention*(delay%2?-1:1);
      for(const bits of [3,4]){
        const target=(bits===3?1:-1)*stable;
        let pose;
        const controls={live:{},inverse:{invertPulse:true},long:{fixedRetention:1},short:{fixedRetention:.92},frozen:{},silent:{noPulse:true}};
        if(strong)controls.swap={};
        for(const [name,change] of Object.entries(delay>30?{live:{},swap:{}}:controls)){
          const onsets=word(bits,id+1,2).map(t=>t+delay);
          let level;
          const {before,...r}=trial(null,delay+120,{school:name==='frozen'?frozen:name==='swap'?swap:live,cut:{lock:true,...change},
            onsets,window:strong?110:80,lag:4,angle:1.14,r:1.53,audit:true,
            observe:(s,t)=>{if(t===-1)level=s.brain.lobes[0].retention.level;}});
          if(name!=='frozen'){
            if(pose)assert.deepEqual(pose,before);
            pose=before;
          }
          rows.push({convention,delay,bits,name,target,stable,level,...r});
        }
      }
    }
    console.log(id,convention,rows.filter(r=>r.convention===convention&&r.name==='live').map(r=>[r.target,r.first,r.level,r.held]));
    writeFileSync(folder+'/tide'+id+'.json',JSON.stringify({train,rows})+'\n');
  }
}
