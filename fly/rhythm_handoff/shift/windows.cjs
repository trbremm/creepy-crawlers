const {run}=require(process.argv[2]+'/flight.cjs');
const {isPulse}=require(process.argv[2]+'/arena.cjs');
const pilot=require('../results/20261212/worker-01/pilot.cjs');
const makeCadence=require('../school/s1.cjs');
const make=require('../bearing/sensor.cjs').sensor({...require('../bearing/b1.json'),gate:0});
const rows=[];
for(const [i,scene] of require('./fresh.json').entries()){
  let last,history=[];
  function observe(t,r,a,bright,capture){
    if(capture!==null)return;
    const z=[Math.cos,Math.sin].map(f=>r.reduce((s,v,j)=>s+v*f(j*Math.PI/6),0)/12);
    if(t>=scene.wake&&bright>last){
      if(history.length<9)throw Error('Short gap');
      rows.push({i,t,a,z,history:history.slice(-9)});
    }
    if(bright!==last)history=[];
    history.push(z);last=bright;
  }
  run(pilot,make,scene,'visual',false,{observe,sensorPorts:{makeCadence},brightness:t=>isPulse(t,scene,false)?1:.25});
}
if(rows.length!==168)throw Error('Replay changed');
require('node:fs').writeFileSync('windows.json',JSON.stringify(rows));
