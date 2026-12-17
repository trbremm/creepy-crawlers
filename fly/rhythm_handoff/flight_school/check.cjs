'use strict';
const fs=require('node:fs'), assert=require('node:assert/strict');
const packet=process.argv[2], name=process.argv[3];
const {evaluate,isPulse}=require(packet+'/arena.cjs');
const {run}=require(packet+'/flight.cjs');
const scenes=require(packet+'/fresh.json');
const sensor=require('../bearing/sensor.cjs').sensor(require('../bearing/b1.json'),require('../vision_check/tied.cjs')(1));
const cadence=require('../school/s1.cjs');
const pilot=require('./pilot.cjs');
const prior=require('../pursuit/pilot.cjs');
function sever(...channels) {
  return ()=>{
    const act=pilot();
    return input=>act(input).map((value,i)=>channels.includes(i)?0:value);
  };
}
function fly(make,scene,reject,fed) {
  return run(make,sensor,scene,'visual',fed,{
    sensorPorts:{makeCadence:cadence},reject,brightness:t=>isPulse(t,scene,reject)?1:.25
  });
}
function visual(make, scene) {
  return {food:fly(make,scene,false,false),reject:fly(make,scene,true,false),sated:fly(make,scene,false,true)};
}
function test(){
  if(name==='live'||name==='prior') {
    const {summary,qualified,isolated,gateOnly,live}=evaluate(name==='live'?pilot:prior,sensor,cadence,scenes);
    console.log(name,summary.visual,qualified);
    return {summary,qualified,isolated,gateOnly,visual:live.visual};
  }
  if(name==='steer') {
    const rows=scenes.map(scene=>fly(sever(0,1),scene,false,false));
    console.log('steering cut captures',rows.filter(r=>r.pass).length);
    return rows;
  }
  if(name==='edges'){
    const result=visual(()=>pilot(undefined,true),scenes[0]);
    console.log("Cut motor group links",result);
    return result;
  }
  if(name==='vertical'){
    const offsetRun=require(packet+'/offset.cjs').run;
    const rows=[];
    for(const offset of [-.04,.04]) for(const [arm,make] of Object.entries({pilot,prior,cut:sever(2)})){
      const flight=offsetRun(make,sensor,scenes[0],'quiet',true,{offset});
      console.log(offset,arm,flight.finalHeight);
      rows.push({offset,arm,flight});
    }
    return rows;
  }
  if(name==='fixed'){
    const rows=[];
    for(const hunger of [0,1]) for(const sign of [-1,1]) for(const height of [.16,.20,.24]){
      const input={hunger,cue:[.4,sign*.55],flow:[.1,sign*.22],height,dt:.002};
      const response=act=>{
        const start=act(input);
        for(let i=1;i<20;i++) act(input);
        return {start,after:act({...input,flow:[0,0]})};
      };
      rows.push({input,live:response(pilot()),prior:response(prior()),cut:response(pilot(undefined,true))});
    }
    console.log(rows[0],rows.at(-1));
    return rows;
  }
  if(name==='restart'){
    assert.deepEqual(visual(pilot,scenes[0]),require('./live.json').visual[0]);
    console.log('Fresh process matched first three visual flights.');
    return;
  }
  throw Error(name);
}
const result=test();
if(result){
  const path=name+'.json', data=JSON.stringify(result,null,2)+'\n';
  if(fs.existsSync(path)) assert.deepEqual(JSON.parse(fs.readFileSync(path,'utf8')),JSON.parse(data),'changed replay: '+path);
  else fs.writeFileSync(path,data);
}
