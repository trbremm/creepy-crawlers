'use strict';
const fs=require('node:fs'), assert=require('node:assert/strict');
const {isPulse}=require(process.argv[2]+'/arena.cjs');
const {run}=require(process.argv[2]+'/flight.cjs');
const pilot=require('../results/20261212/worker-01/pilot.cjs');
const makeCadence=require('../school/s1.cjs');
const make=require('../bearing/sensor.cjs').sensor({...require('../bearing/b1.json'),gate:0});
const axes=Array.from({length:12},(_,i)=>[Math.cos(i*Math.PI/6),Math.sin(i*Math.PI/6)]);
function wave(ring){
  let x=0,y=0;
  ring.forEach((v,i)=>{x+=(v-.05)*axes[i][0];y+=(v-.05)*axes[i][1]});
  return [x,y];
}
function residual([x,y],[a,b],angle){
  const c=Math.cos(angle),s=Math.sin(angle);
  return Math.hypot(x-c*a+s*b,y-s*a-c*b);
}
const rows=require('./isolate.json').map(({i,on})=>{
  const scene=require('../bearing/fresh.json')[i];
  const sums={spot:Array(5).fill(0),combined:Array(5).fill(0),rise:Array(5).fill(0)};
  const gate=require('../bearing/b1.json');
  let lag=0,held=0;
  let last,quiet=0,rises=0,peak=null;
  function observe(t,ring,bg,bright){
    const spot=wave(bg),all=wave(ring),phase=Math.atan2(spot[1],spot[0]);
    if(last && t>=scene.wake && bright>=last.bright){
      const edge=bright>last.bright;
      if(edge)rises++;else quiet++;
      const angles=[0,phase-last.phase,last.phase-phase,lag,held];
      const b=angles.map(a=>residual(spot,last.spot,a));
      const r=angles.map(a=>residual(all,last.all,a));
      for(let j=0;j<5;j++){
        if(!edge)sums.spot[j]+=b[j]**2;
        sums[edge?'rise':'combined'][j]+=r[j]**2;
      }
      if(!edge&&(!peak||peak.b[0]<b[0]))peak={t,b,r};
    }
    if(last){
      lag=Math.atan2(all[1],all[0])-Math.atan2(last.all[1],last.all[0]);
      const change=ring.map((v,k)=>{
        const d=Math.abs(v-last.ring[k]);
        return .05+d*(gate.local[0]+gate.local[1]*d);
      });
      if(Math.hypot(...wave(change))<=gate.gate)held=lag;
    }
    last={spot,all,phase,bright,ring};
  }
  const result=run(pilot,make,scene,'visual',false,{observe,sensorPorts:{makeCadence},brightness:t=>isPulse(t,scene,false)?1:.25});
  assert.deepEqual(result,on.result);
  for(const k in sums)sums[k]=sums[k].map(v=>Math.sqrt(v/(k==='rise'?rises:quiet)));
  const ratios=Object.values(sums).map(v=>v[1]/v[0]);
  console.log(i,ratios.map(x=>x.toFixed(4)),sums.spot.map(x=>x.toPrecision(3)),peak.t, [3,4].map(j=>[sums.combined[j]/sums.combined[0],sums.rise[j]/sums.rise[0]].map(x=>x.toFixed(3))));
  return {i,quiet,rises,sums,ratios,peak};
});
fs.writeFileSync('stagger.json',JSON.stringify(rows,null,2));
