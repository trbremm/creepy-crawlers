'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {isPulse}=require(process.argv[2]+'/arena.cjs');
const {run}=require(process.argv[2]+'/flight.cjs');
const pilot=require('../results/20261212/worker-01/pilot.cjs');
const makeCadence=require('../school/s1.cjs');
const {pair,sensor}=require('../vision_check/rings.cjs');
const b1=require('../bearing/b1.json'),make=require('../bearing/sensor.cjs').sensor;
const extra=process.argv.includes('middle');
const fresh=extra&&process.argv[3]==='live'?require('./gain-scenes.json'):require('./fresh.json');
const arms=[['straight',0],['geometric',1]];
for(const n of [1,2,3]){
  const m=require('./s'+n+'.json'),f=require('./neural.cjs')(m);
  const [a,b]=m.sample.slice(0,2).map(r=>r.map(v=>({v})));
  assert(Math.abs(f(a,b)-m.sample[2])<1e-5);
  assert(Math.abs(f(a,b)+f(b,a))<1e-10);
  assert.equal(f(a,a),0);
  if(!extra)arms.push(['s'+n,1,f]);
  else{
    for(const name of ['constant','divide','pascal4','sphere4','ring4','equal4','pascal2','pascal3','sphere2','sphere3','ring2','ring3','equal2','equal3']){
      arms.push([name+'-'+n,1,require('./middle.cjs')(name,n)]);
    }
  }
}
function flight(scene,controller,observe=()=>{},kind='food'){
  const reject=kind==='reject';
  return run(pilot,controller,scene,'visual',kind==='sated',{observe,reject,
    sensorPorts:{makeCadence},brightness:t=>isPulse(t,scene,reject)?1:.25});
}
if(process.argv[3]==='live'){
  const [name,k,f]=arms.find(([id])=>id===process.argv[4])||arms[Number(process.argv[4])];
  const rows=[];
  for(const kind of ['food','reject','sated']){
    const results=fresh.map(scene=>flight(scene,sensor(k,f),undefined,kind));
    rows.push({kind,results});
  }
  console.log(name,rows.map(r=>r.results.filter(t=>t.pass).length));
  fs.writeFileSync((extra?'panel-':'')+name+'-live.json',JSON.stringify(rows,null,2));
}else{
  const out=[];
  for(const group of ['old','new']){
    const cases=group==='old'?require('../vision_check/isolate.json'):fresh.map((_,i)=>({i}));
    for(const {i,on} of cases){
      const scene=on?require('../bearing/fresh.json')[i]:fresh[i];
      const steps=arms.map(([name,k,f])=>({name,k,step:pair(0,f),mirror:pair(0,f),
        rises:0,quiet:0,error:0,max:0,bad:0,energy:0}));
      let last,peak;
      function observe(t,r,a,bright,capture){
        if(capture!==null)return;
        const trace=[];
        for(const row of steps){
          const p=row.step(r),m=row.mirror([r[0],...r.slice(1).reverse()]);
          if(!p||t<scene.wake)continue;
          assert(Math.abs(p.used+m.used)<(extra?1e-4:1e-8));
          const [x,y]=p.read(row.k),[u,v]=m.read(row.k);
          assert(Math.hypot(x-u,y+v)<(extra?1e-5:1e-9));
          if(bright===last){
            row.quiet++;row.energy+=x*x+y*y;
          }else if(bright>last){
            const e=(x||y)?Math.abs(Math.atan2(y*Math.cos(a)-x*Math.sin(a),x*Math.cos(a)+y*Math.sin(a)))*180/Math.PI:180;
            row.rises++;row.error+=e*e;row.max=Math.max(row.max,e);if(e>15)row.bad++;
            trace.push({e,shift:row.k*p.used});
          }
        }
        if(trace.length&&(!peak||peak.trace[0].e<trace[0].e))peak={t,trace};
        last=bright;
      }
      const result=flight(scene,make({...b1,gate:0}),observe);
      if(on)assert.deepEqual(result,on.result);
      out.push({group,i,peak,steps});
    }
  }
  fs.writeFileSync(extra?'middle-replay.json':'replay.json',JSON.stringify(out,null,2));
}
