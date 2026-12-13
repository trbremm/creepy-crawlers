'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {isPulse}=require(process.argv[2]+'/arena.cjs');
const {run}=require(process.argv[2]+'/flight.cjs');
const pilot=require('../results/20261212/worker-01/pilot.cjs');
const makeCadence=require('../school/s1.cjs');
const {pair,sensor}=require('./rings.cjs');
const b1=require('../bearing/b1.json'), make=require('../bearing/sensor.cjs').sensor;
function flight(scene,controller,observe=()=>{},kind='food'){
  const reject=kind==='reject';
  return run(pilot,controller,scene,'visual',kind==='sated',{observe,reject,
    sensorPorts:{makeCadence},brightness:t=>isPulse(t,scene,reject)?1:.25});
}
if(process.argv.includes('live')){
  const rows=[];
  for(const [name,controller] of [['baseline',make(b1,require('./tied.cjs')(1))],['straight',sensor(0)],['shift',sensor(1)]]){
    const passes=[];
    for(const kind of ['food','reject','sated']){
      const results=require('./direction-scenes.json').map(scene=>flight(scene,controller,undefined,kind));
      rows.push({name,kind,results});
      passes.push(results.filter(r=>r.pass).length);
    }
    console.log(name,passes);
  }
  fs.writeFileSync('direction-live.json',JSON.stringify(rows,null,2));
}else{
  const rows=[];
  for(const {i,on} of require('./isolate.json')){
    const scene=require('../bearing/fresh.json')[i],steps=[0,1,2,3].map(h=>[pair(h),pair(h)]);
    let last,peak=null;
    const tests=[0,1,-1,2,1,1,1].map((k,j)=>({k,h:Math.max(0,j-3),quiet:0,rises:0,energy:0,error:0,max:0,bad:0}));
    function observe(t,r,a,bright){
      const states=steps.map(([step,mirror])=>[step(r),mirror([r[0],...r.slice(1).reverse()])]);
      if(t>=scene.wake){
        for(const row of tests){
          const [p,m]=states[row.h];
          assert(Math.abs(p.used+m.used)<1e-8);
          const [x,y]=p.read(row.k),[u,v]=m.read(row.k);
          assert(Math.hypot(x-u,y+v)<1e-9);
          if(bright===last){
            row.quiet++;row.energy+=x*x+y*y;
            if(row.k===0&&(!peak||peak.length<Math.hypot(x,y)))
              peak={t,length:Math.hypot(x,y),shift:p.used,now:p.now,old:p.delayed,straight:[x,y],aligned:p.read(1)};
          }else if(bright>last){
            const e=(x||y)?Math.abs(Math.atan2(y*Math.cos(a)-x*Math.sin(a),x*Math.cos(a)+y*Math.sin(a)))*180/Math.PI:180;
            row.rises++;row.error+=e*e;row.max=Math.max(row.max,e);if(e>15)row.bad++;
          }
        }
      }
      last=bright;
    }
    assert.deepEqual(flight(scene,make({...b1,gate:0}),observe),on.result);
    for(const r of tests){r.rms=Math.sqrt(r.error/r.rises);r.q=Math.sqrt(r.energy/r.quiet);}
    console.log(i,tests.map(r=>[+(r.q/tests[0].q).toFixed(3),+r.rms.toFixed(3),r.bad]));
    rows.push({i,tests,peak});
  }
  fs.writeFileSync('direction.json',JSON.stringify(rows,null,2));
}
