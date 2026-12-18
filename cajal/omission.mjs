import assert from 'node:assert/strict';
import {readFileSync,writeFileSync,existsSync} from 'node:fs';
import {tank} from '../docs/kraken/feeding.js';
import {rectangles,stretch} from '../kraken/spectrum.mjs';
import {launch,predict} from '../docs/kraken/retention.js';

const read=p=>JSON.parse(readFileSync(p));
const write=(p,x)=>writeFileSync(p,JSON.stringify(x)+'\n');
const cells=sea=>sea.brain.lobes.map(l=>l.retention);
const weights=sea=>cells(sea).flatMap(c=>c.w);

// Reconstruct the same taste projections using only gate openings and
// sensory arrivals. An artificial conduction delay is confined to replay.
function replay(history,g,delay){
  const tissue=Array.from({length:8},()=>({}));
  for(const row of history){
    tissue.forEach((c,i)=>{
      launch(c,g,row.flow[i]);
      for(let j=0;j<241;j++){
        const taste=Number(row.result==='+'&&row.at+delay===j&&row.hits.some(h=>h%8===i));
        predict(c,g,taste,{blockError:true});
      }
    });
  }
  return tissue.map(c=>c.forecast);
}

export function run({id,school,sea,folder,job}){
  const k=[32,40,32][id],rate=id+1,g=sea.plasticity.routes.retention.expect;
  const history=read('kraken/results/forage-v1/long-live'+id+'.json').timeline.slice(0,k);
  const old=history.at(-1).rule;
  const file=folder+'/start'+id+'.json';
  if(!existsSync(file)){
    const gaps=rectangles()[0];
    const born=school(1,gaps,[-1,0,1].map(offset=>gaps.map(d=>stretch(d+offset,rate))));
    sea.restore(born);
    Object.assign(sea.brain.cut,{lock:true,blockError:true});
    const life=tank(sea,{rate,rounds:k,orientation:-1,calories:.15});
    while(!life.done())life.step();
    delete sea.sense;
    assert.deepEqual(life.result().timeline,history);
    write(file,sea.save());
  }
  const state=read(file);
  const before=state.lobes.map(l=>l.retention.forecast);
  assert.deepEqual(replay(history,g,0),before);
  const delayed=replay(history,g,20);
  if(job==='ghost'){
    const probes=[];
    const masks=[sea.m.geom_contype,sea.m.geom_conaffinity];
    const saved=masks.map(a=>a.slice(65,67));
    for(const blockError of [false,true]){
      sea.restore(state);
      sea.energy=1;
      Object.assign(sea.brain.cut,{lock:true,blockError});
      const lab=tank(sea,{rate,rounds:8,orientation:-old,calories:.15,withhold:7});
      const pose=[];
      masks.forEach(a=>a.fill(0,65,67));
      while(!lab.done()){
        const age=sea.t-state.t;
        if(age===7*241)masks.forEach((a,i)=>a.set(saved[i],65));
        lab.step();
        if(age%241===220)pose.push([...sea.d.qpos.slice(0,67)]);
      }
      delete sea.sense;
      const result=lab.result();
      assert.equal(result.timeline.length,8);
      assert(result.timeline.slice(0,7).every(r=>r.touch===undefined));
      probes.push({blockError,pose,...result});
      console.log(id,blockError,result.timeline.map(r=>(r.flow[6]-r.flow[1])*r.edible>0?'N':'O').join(''),result.timeline.at(-1).result);
    }
    write(folder+'/ghost'+id+'.json',probes);
    return;
  }
  if(job==='missingGrip'){
    const trials=[];
    for(const mode of ['intact','restoreOne','restoreOthers','restoreAll']){
      for(const rule of [-old,old]){
        sea.restore(state);
        sea.energy=1;
        sea.brain.cut.lock=true;
        const lab=tank(sea,{rate,rounds:3,orientation:rule,calories:.15,withhold:2});
        let previous;
        while(!lab.done()){
          const t=sea.t-state.t;
          if(t===241)previous=cells(sea).map(c=>c.w.slice());
          if(t===482)cells(sea).forEach((c,i)=>{
            if(mode==='restoreAll'||mode===(i===1?'restoreOne':'restoreOthers'))c.w=previous[i];
          });
          lab.step();
        }
        delete sea.sense;
        const {timeline}=lab.result();
        trials.push({mode,rule,timeline});
        console.log(mode,rule,timeline[2].retention,timeline[2].flow[6],timeline[2].hits,timeline[2].result);
      }
    }
    write(folder+'/restore'+id+'.json',trials);
    return;
  }
  if(job==='silentLong'){
    const probes=[];
    for(const n of [3,7])for(const blockError of [false,true]){
      sea.restore(state);
      sea.energy=1;
      Object.assign(sea.brain.cut,{lock:true,blockError});
      const lab=tank(sea,{rate,rounds:n+1,orientation:n===3?old:-old,calories:.15,withhold:n});
      const mass=[];
      while(!lab.done()){
        const t=(sea.t-state.t)%241;
        lab.step();
        if(t===124)mass.push(0);
        if(t>124)mass[mass.length-1]+=cells(sea).reduce((a,c)=>a+c.predicted,0);
      }
      delete sea.sense;
      probes.push({n,blockError,mass,...lab.result()});
    }
    write(folder+'/probe'+id+'.json',probes);
    return;
  }
  const rows=[];
  for(const mode of ['live','cut','late','empty']){
    sea.restore(state);
    sea.energy=1;
    Object.assign(sea.brain.cut,{lock:true,blockError:mode==='cut'});
    cells(sea).forEach((c,i)=>{
      if(mode==='late')c.forecast=delayed[i].slice();
      if(mode==='empty')c.forecast.fill(0);
    });
    const trace=[],startWeights=weights(sea);
    const lab=tank(sea,{rate,rounds:4,orientation:-old,calories:.15,withhold:3});
    while(!lab.done()){
      const t=(sea.t-state.t)%241;
      lab.step();
      if(t===124)trace.push({phase:cells(sea).map(c=>c.phase),eligible:cells(sea).map(c=>c.eligible),
        weights:weights(sea),events:[],pose:[...sea.d.qpos]});
      if(t!==124&&trace.length){
        const events=trace.at(-1).events;
        cells(sea).forEach((c,i)=>{
          if(c.predicted||c.error)events.push([(t+117)%241,i,c.predicted,c.error,c.credit]);
        });
      }
      if((t===123&&trace.length)||lab.done())trace.at(-1).end=weights(sea);
    }
    delete sea.sense;
    rows.push({mode,startWeights,trace,...lab.result()});
    const signs=lab.result().timeline.map(r=>(r.flow[6]-r.flow[1])*r.edible>0?'N':'O');
    console.log(id,mode,signs.join(''),lab.result().timeline.at(-1).hits,trace[0].events.length);
  }
  write(folder+'/record'+id+'.json',rows);
}
