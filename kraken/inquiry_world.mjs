// The volume requests an aperture between physical pulses. The world
// supplies torques, raw speeds and post-commitment teaching only.
import {readFileSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import {Sea} from '../docs/kraken/free.js';
import load from '../docs/tentacle/mujoco.js';

export function stream(seed){
  let x=seed;
  return ()=>{
    x=(Math.imul(x,1664525)+1013904223)>>>0;
    return x/4294967296;
  };
}
export async function tank(body,seed){
  let attempts=0;
  globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=()=>{attempts++;throw Error('offline');};
  const mj=await load(),monitor=Object.create(mj);
  let sample,pattern,frame,at,source;
  const roots=Array.from({length:8},(_,i)=>3+8*i);
  Object.defineProperty(monitor,'mj_step',{value:(m,d)=>{
    const force=pattern[at]??0;
    d.qfrc_applied[roots[source]]=force;
    mj.mj_step(m,d);
    d.qfrc_applied[roots[source]]=0;
    const values=roots.map(j=>d.qvel[j]);
    frame.push(values);
    sample(at++,values);
  }});
  const xml=JSON.parse(readFileSync('docs/tentacle/tent.json')).xml[8];
  const sea=new Sea(monitor,xml,body.nodes,body.plasticity);
  sea.drive='arms';
  const a=seed*.721;
  sea.food.forEach(([x,z],i)=>sea.place(i,[Math.cos(a)*x-Math.sin(a)*z,Math.sin(a)*x+Math.cos(a)*z]));
  mj.mj_forward(sea.m,sea.d);
  return {sea,run(j,forces,read){
    source=j;pattern=forces;sample=read;at=0;frame=[];
    sea.step();
    assert.equal(at,10);assert.equal(sea.cmd.jet,0);
    return frame;
  },close(){sea.close();assert.equal(attempts,0);}};
}
export function stimulus(rng,targets=[1,2,5,6]){
  const label=Math.floor(rng()*4);
  return {label,source:targets[label],forces:{4:20,9:35}};
}
