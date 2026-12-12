import assert from 'node:assert/strict';
import {PairedResponseCalibration} from '../docs/catalog/calibration/paired-response.js';

// A carriage with two parallel drives. Both push in the same direction;
// only the carriage velocity sensor is available to the estimator.
function carriage(seed,gains,locked){
  let state=seed;
  function random(){
    state=(Math.imul(state,1664525)+1013904223)>>>0;
    return (state+0.5)/2**32;
  }
  const link=new PairedResponseCalibration();
  let traces=[0,0], velocity=0, command=[0,0],queue=[];
  let squared=0,baseline=0;
  for(let t=1;t<=2600;t++){
    const training=t<=2200;
    if(t%12===1){
      command=[2*random()-1,2*random()-1];
      if(training&&locked)command[1]=command[0];
    }
    const drag=0.16;
    velocity+=(command[0]*gains[0]+command[1]*gains[1]-velocity)*drag;
    traces=traces.map((v,i)=>v+(command[i]-v)*drag);
    link.advance(...traces);
    if(training){
      queue.push(velocity+0.01*(random()-0.5));
      if(queue.length>5)link.observe(t-5,queue.shift());
    }else{
      const predicted=traces.reduce((sum,v,i)=>sum+v*link.response[i],0);
      squared+=(predicted-velocity)**2;
      baseline+=(traces[0]+traces[1]-velocity)**2;
    }
  }
  return {response:link.response,errorRatio:Math.sqrt(squared/baseline)};
}
for(const seed of [13,29,53])for(const gains of [[0.65,1],[1,0.65]]){
  const trained=carriage(seed,gains,false),locked=carriage(seed,gains,true);
  assert.ok(trained.response.every((v,i)=>Math.abs(v-gains[i])<0.05));
  assert.ok(trained.errorRatio<0.25);
  assert.equal(locked.response[0],locked.response[1]);
  console.log(JSON.stringify({seed,gains,trained,locked}));
}
