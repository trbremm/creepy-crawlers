'use strict';
const fs=require('node:fs'), assert=require('node:assert/strict');
const {reader,sensor}=require('./sensor.cjs');
const {isPulse}=require(process.argv[2]+'/arena.cjs');
const {run}=require(process.argv[2]+'/flight.cjs');
const pilot=require('../results/20261212/worker-01/pilot.cjs');
const makeCadence=require('../school/s1.cjs');
const detect=require('../retina/p1.cjs');
const reference=require('../retina/sensor.cjs')(detect);
const scenes=require('./fresh.json');
const [p,q,y,angle]=require('./pairs.json');
const models=['b1','b2','b3'].map(id=>require('./'+id+'.json'));
const dot=([x,y],[u,v])=>x*u+y*v;
const aligned=(a,b)=>dot(a,b)>Math.cos(Math.PI/12);
function screen(model){
  let edges=0,bad=0,falseWrites=0;
  for(let i=0;i<p.length;i++){
    const [x,z]=reader(model)(p[i],q[i]);
    if(y[i]){
      edges++;
      if(!aligned([x,z],[Math.cos(angle[i]),Math.sin(angle[i])])) bad++;
    } else if(x||z) falseWrites++;
    const mirror=r=>[r[0],...r.slice(1).reverse()];
    const rotate=r=>r.slice(9).concat(r.slice(0,9));
    for(const [op,u,v] of [[mirror,x,-z],[rotate,-z,x]]){
      const [a,b]=reader(model)(op(p[i]),op(q[i]));
      assert(Math.hypot(a-u,b-v)<1e-10);
    }
  }
  const r=reader(model), dark=Array(12).fill(.05), flash=dark.slice();
  flash[0]+=.5;
  assert.deepEqual(r(dark,dark),[0,0]);
  assert.deepEqual(r(dark,flash),[1,0]);
  assert.deepEqual(r(flash,flash),[1,0]);
  flash[3]+=.5;
  assert(aligned(r(flash.slice(0,3).concat(dark.slice(3)),flash),[0,1]));
  return {edges,bad,quiet:p.length-edges,falseWrites};
}
const types=['food','reject','sated'];
function flights(make,replay=false){
  const rows=[];
  for(const [i,scene] of scenes.entries()) for(const kind of types){
    const reject=kind==='reject', checks=models.map(m=>sensor(m)({makeCadence}));
    const stats=models.map(()=>({active:0,disagree:0}));
    const result=run(pilot,ports=>{
      const read=make(ports);
      return (ring,dt)=>{
        const cue=read(ring,dt);
        if(replay) checks.forEach((f,j)=>{
          const other=f(ring,dt), level=Math.hypot(...cue);
          if(level>=.8){
            stats[j].active++;
            if(dot(cue,other)<level*level*Math.cos(Math.PI/12)) stats[j].disagree++;
          }
        });
        return cue;
      };
    },scene,'visual',kind==='sated',{sensorPorts:{makeCadence},reject,
       brightness:t=>isPulse(t,scene,reject)?1:.25});
    rows.push({i,kind,result,...(replay?{stats}:{})});
  }
  console.log(types.map(t=>rows.filter(r=>r.kind===t&&r.result.pass).length),
    rows.filter(r=>r.result.safe).length,rows[0].result.capture);
  return rows;
}
if(process.argv.includes('--controls')){
  const controls={};
  for(const [name,model] of Object.entries({
    unit:{...models[0],local:[1,0]}, always:{...models[0],gate:0}
  })){
    const fixed=screen(model);
    console.log(name,fixed);
    controls[name]={fixed,live:flights(sensor(model))};
  }
  fs.writeFileSync('controls.json',JSON.stringify(controls,null,2));
  process.exit(0);
}
const fixed=models.map(screen);
console.log(fixed);
const baseline=flights(reference,true);
console.log(models.map((_,j)=>['active','disagree'].map(k=>baseline.reduce((s,r)=>s+r.stats[j][k],0))));
const live=models.map(m=>flights(sensor(m)));
const off=flights(sensor({...models[0],gate:Infinity}));
fs.writeFileSync('scores.json',JSON.stringify({fixed,baseline,live,off},null,2));
