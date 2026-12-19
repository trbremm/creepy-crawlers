import assert from 'node:assert/strict';
import {step} from '../docs/kraken/pressure_only.mjs';
import {empty} from '../docs/kraken/nest.mjs';
import {span} from '../kraken/garden.mjs';

// The central field is trained in isolation from an existing sensory tape.
// Reconstruct the very same field as the donor before transferring slow sites.
export function school(ring,tape,shift){
  let p=ring.sites.map(()=>0);
  tape.forEach(({eye,field},t)=>{
    const up=tape[(t+shift)%tape.length].up;
    p=step(ring,p,ring.sectors.flatMap((s,i)=>[[s.eye,.4*eye[i]],[s.up,up[i]]]));
    if(!shift)assert.deepEqual(p,field);
  });
  return ring.sectors.map(a=>p[a.memory]);
}
// Keep the learned part of each address. Release motor and pressure transients.
export function graft(l,donor){
  donor.learn.forEach(({weights},i)=>l.learn[i].weights=weights.slice());
  donor.rhythm.forEach(({weights},i)=>l.rhythm[i].weights=weights.slice());
  donor.contacts.forEach((row,i)=>row.forEach(({change},j)=>l.contacts[i][j].change=change));
  donor.material.forEach(({rest},i)=>l.material[i].rest=rest);
  l.tree=donor.tree.map(v=>({...empty(),w:v.w.slice(),bud:v.bud?{p:0,w:v.bud.w,last:0}:null}));
}
const distance=(a,b)=>Math.hypot(...a.map((v,j)=>v-b[j]));
export function join({world,sea,reset,get,save,sample,kind,g}){
  assert.equal(kind,'rich');
  const tapes=[...get('film0'),...get('film'+span)];
  const memory=school(g.ring,tapes,0),shifted=school(g.ring,tapes,93);
  const solo=Array.from({length:8},(_,i)=>get('solo'+i));
  const co=get('state'+2*span).body.lobes;
  const report={memory,shifted,touches:solo.map(v=>v.touches),trials:{}};
  world.kind='common';
  function trial(mode){
    reset();
    const L=sea.brain.lobes;
    if(!['naive','head'].includes(mode))L.forEach((l,i)=>
      graft(l,mode==='together'?co[i]:solo[mode==='rotate'?(i+4)%8:i].arm));
    L[0].field=g.ring.sites.map(()=>0);
    if(!['naive','arms'].includes(mode))g.ring.sectors.forEach((a,i)=>{
      L[0].field[a.memory]=(mode==='shift'?shifted:memory)[i];
    });
    const trace=Array.from({length:125},sample);
    save('join-'+mode,trace);
    return trace.map(f=>f.torque.flat());
  }
  const naive=trial('naive'),arms=trial('arms'),head=trial('head'),both=trial('both');
  const linear=naive.map((a,t)=>a.map((x,j)=>arms[t][j]+head[t][j]-x));
  const compare=(a,b)=>{
    const d=a.map((v,t)=>distance(v,b[t]));
    return {first:d.findIndex(v=>v>1e-10),early:d.slice(0,12),peak:Math.max(...d)};
  };
  report.trials={arms:compare(naive,arms),head:compare(naive,head),addHead:compare(arms,both),
    addArms:compare(head,both),interaction:compare(both,linear)};
  for(const mode of ['shift','rotate','together'])report.trials[mode]=compare(both,trial(mode));
  save('reunion',report);
  console.log(report.touches,Object.fromEntries(Object.entries(report.trials).map(([m,v])=>[m,[v.first,v.peak]])));
}
