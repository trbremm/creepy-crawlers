// Offline observer. Only the genome's pressure organ writes into cortex.
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {tank} from '../docs/kraken/feeding.js';
import {chamber} from '../docs/kraken/pressure.js';

const read=p=>JSON.parse(readFileSync(p));
const rms=a=>Math.sqrt(a.reduce((s,v)=>s+v*v,0)/a.length);
const distance=(a,b)=>rms(a.map((x,j)=>x-b[j]));
function frame(sea){
  const ls=sea.brain.lobes;
  return {cortex:ls.flatMap(l=>l.history[0]),motor:sea.cmd.torque.flat(),
    joints:[...sea.d.qpos.slice(3,67)],pos:sea.massCenter.slice(),
    signal:ls.map(l=>l.cavity.signal),error:ls.map(l=>l.retention.error??0),
    gauge:ls.map(l=>l.cavity.gauge),inputs:ls.map(l=>[l.cavity.a,l.cavity.b])};
}
function compare(frames,ref){
  const result={};
  for(const name of ['signal','cortex','motor','joints','pos']){
    const series=frames.map((x,i)=>distance(x[name],ref[i][name]));
    result[name]={first:series.findIndex(d=>d>1e-10),rms:rms(series),max:Math.max(...series)};
  }
  return result;
}
function replay(frames,g){
  const rails=Array.from({length:8},()=>Array.from({length:6},()=>({})));
  const residual=[],straight=[],gauge=[];
  for(const f of frames)f.inputs.forEach(([a,b],i)=>{
    const [xy,x,y,pq,p,q]=rails[i];
    const v=chamber(xy,g,a,b);
    assert.equal(v,f.gauge[i]);
    gauge.push(v);
    residual.push(v-chamber(x,g,a,0)-chamber(y,g,0,b));
    straight.push(chamber(pq,g,a,b,'straight')-chamber(p,g,a,0,'straight')-chamber(q,g,0,b,'straight'));
  });
  assert(rms(straight)<1e-10);
  return {gauge:rms(gauge),interaction:rms(residual),straight:rms(straight)};
}

export function run({id,sea,folder,job}){
  const src='kraken/results/omission-v1/';
  const snapshot=read(src+'start'+id+'.json');
  const {pressureOrgan:g,...parent}=sea.plasticity;
  assert.deepEqual(snapshot.plasticity,parent);
  // A matched graft into the v11 body. Keep every earlier contact.
  const body={...snapshot,energy:1,plasticity:sea.plasticity};
  const restore=(from,cut={})=>{
    sea.restore(from);
    Object.assign(sea.brain.cut,{lock:true},cut);
  };
  if(job==='pressureFilm'){
    const archive=read('kraken/results/pressure-v2/body'+id+'.json');
    const capture=()=>({arms:sea.arms,center:sea.center,angle:sea.d.qpos[2],
      energy:sea.energy,food:sea.food,signal:sea.brain.lobes.map(l=>l.cavity.signal)});
    restore(body);
    const swim=[];
    let path=0,last;
    for(let i=0;i<600;i++){
      sea.step();
      const p=sea.massCenter;
      if(i&&i<200)path+=Math.hypot(p[0]-last[0],p[1]-last[1]);
      last=p;
      if(i%2===0)swim.push(capture());
    }
    assert.equal(path,archive.blank.path[0]);
    restore(body);
    const ref=archive.rows[0];
    const lab=tank(sea,{rate:id+1,rounds:4,orientation:ref.timeline[0].rule,calories:.15,withhold:2});
    const feed=[];
    for(let i=0;!lab.done();i++){
      lab.step();
      if(i%2===0)feed.push(capture());
    }
    delete sea.sense;
    assert.deepEqual(lab.result().timeline,ref.timeline);
    writeFileSync(folder+'/frames.json',JSON.stringify({swim,feed,timeline:ref.timeline}));
    return;
  }
  const free=n=>Array.from({length:n},()=>{sea.step();return frame(sea);});
  restore(body);
  const first=free(100);
  const saved=JSON.parse(JSON.stringify(sea.save()));
  const after=free(100);
  restore(saved);
  assert.deepEqual(free(100),after);
  restore(body,{noPressure:true});
  const base=free(200),active=first.concat(after);
  const blank={delta:compare(active,base),rms:rms(active.flatMap(f=>f.signal)),
    path:[active,base].map(seq=>seq.slice(1).reduce((s,f,i)=>s+Math.hypot(...f.pos.map((v,j)=>v-seq[i].pos[j])),0))};
  const reference=read(src+'record'+id+'.json')[0].timeline;
  let ref;
  const rows=[];
  const modes=g.shunt?['live','noShunt','tonic','replay','shift','opposite','noPressure','noTastePressure','isolate']:['live','noPressure','noTastePressure','isolate','additive'];
  for(const mode of modes){
    const tonic=mode==='tonic'?ref[0].gauge.map((_,i)=>
      ref.reduce((s,f)=>s+g.shunt*Math.abs(f.gauge[i]),0)/ref.length):undefined;
    restore(body,mode==='live'?{}:tonic?{tonic}:{[mode]:true});
    const lab=tank(sea,{rate:id+1,rounds:4,orientation:reference[0].rule,calories:.15,withhold:2});
    const frames=[];
    while(!lab.done()){
      if(['replay','shift','opposite'].includes(mode)){
        const n=frames.length;
        const t=mode==='shift'?n-n%241+(n+20)%241:n;
        const values=ref[t].gauge;
        sea.brain.cut.tonic=values.map((_,i)=>g.shunt*Math.abs(values[(i+(mode==='opposite'?4:0))%8]));
      }
      lab.step();
      frames.push(frame(sea));
    }
    delete sea.sense;
    const result=lab.result();
    if(mode==='noPressure')assert.deepEqual(result.timeline.slice(0,2),reference.slice(0,2));
    if(mode==='live')ref=frames;
    if(mode==='replay')assert.deepEqual(frames,ref);
    const row={mode,tonic,localSlope:frames.reduce((s,f)=>
      s+f.cortex.reduce((a,x)=>a+(1-x*x),0),0)/(frames.length*256),delta:compare(frames,ref),signal:rms(frames.flatMap(f=>f.signal)),
      saturation:frames.reduce((n,f)=>n+f.cortex.filter(x=>Math.abs(x)>.99).length,0)/(frames.length*256),
      ...result};
    if(mode==='live'){
      row.mixing=replay(frames,g);
      row.firstError=frames.findIndex(f=>f.error.some(x=>Math.abs(x)>1e-9));
      row.trace=frames.slice(0,241).map(({signal,error,inputs,gauge})=>({signal,error,inputs,gauge}));
    }
    rows.push(row);
    console.log(id,mode,result.timeline.map(r=>r.result).join(''),row.delta.cortex.first,row.delta.motor.rms);
  }
  writeFileSync(folder+'/body'+id+'.json',JSON.stringify({blank,rows})+'\n');
}
