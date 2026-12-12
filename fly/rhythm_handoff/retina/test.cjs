'use strict';
const fs = require('node:fs');
const {isPulse} = require(process.argv[2]+'/arena.cjs');
const {run} = require(process.argv[2]+'/flight.cjs');
const scenes = require('./fresh.json');
const pilot = require('../results/20261212/worker-01/pilot.cjs');
const reference = require('../results/20261212/worker-01/sensor.cjs');
const cadence = require('../school/s1.cjs');
const swap = require('./sensor.cjs');
const readers = ['p1','p2','p3'];
const detect = Object.fromEntries(readers.map(k=>[k,require('./'+k+'.cjs')]));
function compare(expected, actual) {
  return {expected:expected.length, missed:expected.filter(t=>!actual.includes(t)),
    extra:actual.filter(t=>!expected.includes(t))};
}
function flight(name, scene, kind) {
  const reject = kind==='reject', lit = t=>isPulse(t,scene,reject);
  const rings=[], events=[];
  const makeCadence=()=>{
    const read=cadence();
    return input=>{
      if(input.pulse) events.push(rings.length-1);
      return read(input);
    };
  };
  const make = name==='reference'?reference:swap(name==='off'?()=>false:detect[name]);
  const result=run(pilot, ports=>{
    const sensor=make(ports);
    return (ring,dt)=>{rings.push(ring.slice()); return sensor(ring,dt);};
  },scene,'visual',kind==='sated',{sensorPorts:{makeCadence},reject,brightness:t=>lit(t)?1:.25});
  const expected=[];
  let was=false;
  for(let i=0;i<rings.length;i++) {
    const t=i*.001, on=(result.capture===null || t<result.capture) && lit(t);
    if(on&&!was) expected.push(i);
    was=on;
  }
  const replay={};
  if(name==='reference') for(const id of readers){
    const hits=[];
    for(let i=1;i<rings.length;i++) if(detect[id](rings[i-1],rings[i])) hits.push(i);
    replay[id]=compare(expected,hits);
  }
  return {result,events,expected,live:compare(expected,events),replay};
}
for(const name of ['reference',...readers,'off']){
  const rows=[];
  for(const [i,scene] of scenes.entries())
    for(const kind of name==='off'?['food']:['food','reject','sated'])
      rows.push({i,kind,...flight(name,scene,kind)});
  fs.writeFileSync(name+'.json',JSON.stringify(rows,null,2));
  console.log(name,rows.filter(r=>r.result.pass).length,rows.filter(r=>r.result.safe).length,
    rows.reduce((a,r)=>a+r.live.expected,0),rows.reduce((a,r)=>a+r.live.missed.length,0),
    rows.reduce((a,r)=>a+r.live.extra.length,0));
}
