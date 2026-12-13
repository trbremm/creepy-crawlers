'use strict';
const fs=require('node:fs'), assert=require('node:assert/strict');
const {isPulse}=require(process.argv[2]+'/arena.cjs');
const {run}=require(process.argv[2]+'/flight.cjs');
const pilot=require('../results/20261212/worker-01/pilot.cjs');
const cadence=require('../school/s1.cjs');
const {sensor}=require('../bearing/sensor.cjs');
const b1=require('../bearing/b1.json');
const original=n=>require('../retina/p'+n+'.cjs');
const tied=require('./tied.cjs');
function flight(scene,kind,detect,model=b1,trace=null){
  const reject=kind==='reject', lit=t=>isPulse(t,scene,reject);
  let tick=0;
  const events=[];
  function makeCadence(){
    const read=cadence();
    return input=>{
      if(input.pulse)events.push(tick);
      return read(input);
    };
  }
  const result=run(pilot,ports=>{
    const read=sensor(model,detect)(ports);
    return (ring,dt)=>{
      const cue=read(ring,dt);
      if(trace)trace.push(cue);
      tick++;
      return cue;
    };
  },scene,'visual',kind==='sated',{sensorPorts:{makeCadence},reject,brightness:t=>lit(t)?1:.25});
  assert.equal(tick,2800);
  const expected=[];
  let was=false;
  for(let i=0;i<tick;i++){
    const t=i*.001,on=(result.capture===null||t<result.capture)&&lit(t);
    if(on&&!was)expected.push(i);
    was=on;
  }
  return {result,events,expected,miss:expected.filter(t=>!events.includes(t)),extra:events.filter(t=>!expected.includes(t))};
}
function fresh(n){
  const rows=[];
  for(const contrast of ['stock',.43,.45]){
    for(const [i,s] of require('./fresh.json').entries()){
      const scene=contrast==='stock'?s:{...s,contrast};
      for(const kind of ['food','reject','sated']){
        rows.push({contrast,i,kind,clutter:s.clutter,base:flight(scene,kind,original(n)),fix:flight(scene,kind,tied(n))});
      }
    }
    console.log(n,contrast,'done');
    fs.writeFileSync('seed'+n+'.json',JSON.stringify(rows));
  }
}
if(process.argv[3]==='fresh')fresh(Number(process.argv[4]));
if(process.argv[3]==='isolate'){
  const scenes=require('../bearing/fresh.json');
  const failures=require('../bearing/controls.json').always.live.filter(r=>r.kind==='food'&&!r.result.pass);
  assert.equal(failures.length,6);
  const rows=failures.map(({i,result})=>{
    const scene=scenes[i],a=[],b=[],model={...b1,gate:0};
    assert(scene.clutter);
    const on=flight(scene,'food',original(1),model,a);
    assert.deepEqual(on.result,result);
    const off=flight({...scene,clutter:false},'food',original(1),model,b);
    const end=off.result.capture??2.8;
    const shared=r=>r.events.filter(t=>t*.001<end);
    const first=a.findIndex(([x,y],j)=>Math.hypot(x,y)>.8 && Math.hypot(...b[j])>.8 &&
      (x*b[j][0]+y*b[j][1])<Math.cos(Math.PI/12)*Math.hypot(x,y)*Math.hypot(...b[j]));
    return {i,on,off,matched:JSON.stringify(shared(on))===JSON.stringify(shared(off)),
      first,withClutter:a[first],clear:b[first],wake:scene.wake};
  });
  fs.writeFileSync('isolate.json',JSON.stringify(rows,null,2));
  console.table(rows.map(r=>[r.i,r.on.result.closestHungry,r.off.result.capture,r.off.result.pass,r.matched,r.first,r.wake]));
}
