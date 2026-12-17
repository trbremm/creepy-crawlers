'use strict';
const fs=require('node:fs'), assert=require('node:assert/strict');
const {evaluate,isPulse}=require(process.argv[2]+'/arena.cjs');
const {run}=require(process.argv[2]+'/flight.cjs');
const scenes=require(process.argv[2]+'/fresh.json');
const sensor=require('../bearing/sensor.cjs').sensor(require('../bearing/b1.json'),require('../vision_check/tied.cjs')(1));
const cadence=require('../school/s1.cjs');
const pilot=require('./pilot.cjs');
const arms={
  restart:pilot,
  live:pilot,
  hand:()=>require('../results/20261212/worker-01/pilot.cjs')(),
  cut:()=>pilot(()=>0),
  seed29:()=>require('./seed29.cjs')(),
  seed47:()=>require('./seed47.cjs')()
};
for(const name of process.argv.slice(3)){
  const make=arms[name];
  let result;
  if(name==='live'||name==='hand') {
    const {summary,qualified,isolated,gateOnly,live}=evaluate(make,sensor,cadence,scenes);
    result={summary,qualified,isolated,gateOnly,visual:live.visual};
  } else {
    const subset=name==='restart'?scenes.slice(0,1):scenes;
    const visual=subset.map(scene=>{
      const fly=(reject,fed)=>run(make,sensor,scene,'visual',fed,{
        sensorPorts:{makeCadence:cadence},reject,brightness:t=>isPulse(t,scene,reject)?1:.25
      });
      return {food:fly(false,false),reject:fly(true,false),sated:fly(false,true)};
    });
    if(name==='restart'){
      assert.deepEqual(visual,require('./live.json').visual.slice(0,1));
      console.log('Cold restart matched the first food, reject and sated flight.');
      continue;
    }
    const sums=Object.fromEntries(['food','reject','sated'].map(k=>[k,visual.filter(r=>r[k].pass).length]));
    sums.safe=visual.flatMap(Object.values).filter(r=>r.safe).length;
    result={summary:{visual:sums},visual};
  }
  console.log(name,result.summary.visual);
  const path=name+'.json', data=JSON.stringify(result,null,2)+'\n';
  if(fs.existsSync(path)) assert.deepEqual(JSON.parse(fs.readFileSync(path,'utf8')),JSON.parse(data),'changed replay: '+path);
  else fs.writeFileSync(path,data);
}
