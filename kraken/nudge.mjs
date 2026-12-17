// node kraken/nudge.mjs. Intervene on the physical link only.
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Sea,Cortex} from '../docs/kraken/free.js';
import {nodes} from './touch-donors.mjs';
const mj=await load(),xml=JSON.parse(readFileSync('docs/tentacle/tent.json')).xml[8];
let force=null;
const physics=Object.create(mj);
physics.mj_step=(m,d)=>{
  if(force){
    d.xfrc_applied[6*force.link]+=force.x;
    d.xfrc_applied[6*force.link+2]+=force.z;
    force.n++;
  }
  mj.mj_step(m,d);
};
const sea=new Sea(physics,xml,nodes);
const rms=x=>Math.sqrt(x.reduce((s,v)=>s+v*v,0)/x.length);
const median=x=>{const y=x.slice().sort((a,b)=>a-b);return (y[2]+y[3])/2;};
const out={};
for(const [layout,rotation] of [['original',0],['new',.37],['fresh',-.27]]){
  sea.reset();
  if(rotation)sea.food.forEach(([x,z],i)=>{
    const c=Math.cos(rotation),s=Math.sin(rotation);
    sea.place(i,[x*c-z*s,z*c+x*s]);
  });
  const senses=[],jets=[],snaps=new Map(),speed=[],turn=[],contact=[];
  for(let t=0;t<720;t++){
    if(t>=400)snaps.set(t,sea.save());
    sea.step();
    senses.push(sea.last);
    jets.push(sea.cmd.jet);
    speed.push([...sea.d.qvel.slice(3,67)]);
    turn.push(sea.d.qvel[2]);
    contact.push(sea.last.touch.flat());
  }
  const raw=jets.flatMap((v,i)=>i>=400&&v>.5&&jets[i-1]<=.5?[i]:[]);
  // Preserve the original crossing test, even when a beat crosses twice.
  const grouped=[];
  for(const i of raw)if(!grouped.length||i-grouped.at(-1)>=18)grouped.push(i);
  for(const [key,rises] of [[layout,raw.slice(0,7)],[layout+'Grouped',grouped.slice(0,7)]]){
  if(key!==layout&&String(rises)===String(raw.slice(0,7)))continue;
  assert.equal(rises.length,7);
  const rows=[];
  for(let beat=0;beat<6;beat++)for(let q=0;q<4;q++){
    const t=rises[beat]+Math.round((rises[beat+1]-rises[beat])*q/4);
    for(const sign of [0,1,-1]){
      sea.restore(snaps.get(t));
      const a=sea.d.qpos[2],link=sea.ids[5][3];
      const delta=[],paths={};
      let dv,dw,touch=0;
      for(let j=0;j<=12;j++){
        if(j===1 && sign){
          // One read only. Same network state, swap one measurement at a time.
          const observed=sea.sense(),usual=senses[t+1];
          for(const what of ['none','turn','effort','both','all']){
            const copy=new Cortex(nodes);
            copy.lobes=structuredClone(sea.brain.lobes);
            const s={...observed};
            if(what==='turn'||what==='both')s.turn=usual.turn;
            if(what==='effort'||what==='both')s.effort=usual.effort;
            paths[what]=copy.step(what==='all'?usual:s).jet-jets[t+1];
          }
          assert.equal(paths.all,0);
        }
        if(!j)force={link,x:-3*sign*Math.sin(a),z:3*sign*Math.cos(a),n:0};
        sea.step();
        if(!j){
          assert.equal(force.n,10);
          force=null;
          dv=rms(speed[t].map((v,i)=>sea.d.qvel[i+3]-v));
          dw=sea.d.qvel[2]-turn[t];
          assert.equal(sea.cmd.jet,jets[t]);
        }else delta.push(sea.cmd.jet-jets[t+j]);
        if(sea.last.touch.flat().some((v,i)=>v!==contact[t+j][i]))touch++;
      }
      if(!sign){assert.equal(rms(delta)+dv+Math.abs(dw)+touch,0);continue;}
      assert.equal(paths.none,delta[0]);
      rows.push({paths,beat,q,t,sign,dv,dw,touch,delta,jet:rms(delta)});
    }
  }
  out[key]={rotation,rises,rows};
  for(const sign of [1,-1])for(let q=0;q<4;q++){
    const r=rows.filter(v=>v.sign===sign&&v.q===q);
    console.log(key,sign,q,...['dv','dw','jet'].map(k=>median(r.map(v=>Math.abs(v[k]))).toFixed(6)),
      r.map(v=>v.jet.toFixed(4)).join(' '));
  }
}
}
sea.close();
writeFileSync('kraken/results/nudge.json',JSON.stringify(out,null,1)+'\n');
