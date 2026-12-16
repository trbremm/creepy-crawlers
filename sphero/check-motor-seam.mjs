import assert from 'node:assert/strict';
import {DriveCalibration} from '../docs/bolt/recall/drive-calibration.js';
import {PairedResponseCalibration,straight,crossed,joinSockets} from '../docs/catalog/calibration/paired-response.js';
import twin from '../docs/bolt/twin.js';

for(const seam of [straight,crossed]){
  assert.equal(joinSockets(straight,seam),seam);
  assert.equal(joinSockets(seam,seam),straight);
}
for(const [right,expected] of [[straight,2],[crossed,0],[joinSockets(crossed,crossed),2]]){
  const pair=new PairedResponseCalibration([1,1],[straight,right]);
  pair.advance(1,1);
  assert.equal(pair.samples[0].reduce((a,b)=>a+b),expected);
}
for(const seed of [13,29,53]){
  const bodies=[new twin.RollingBall(),new twin.RollingBall()];
  const tuners=[new DriveCalibration(),new DriveCalibration()];
  let state=seed,command;
  const random=()=>{state=(1664525*state+1013904223)>>>0;return state/2**32;};
  for(let t=0;t<400;t++){
    if(t%12===0)command=[0,1].map(()=>Math.round(100*(random()-0.5)));
    const motor=tuners[0].issue(command),reflected=tuners[1].issue(command.slice().reverse());
    assert.deepEqual(motor.slice().reverse(),reflected);
    for(const [i,pulse] of [motor,reflected].entries()){
      tuners[i].applied(pulse,twin.dt);
      const weak=i; // mirror the physical defect as well
      bodies[i].step(...pulse.map((v,j)=>j===weak?v*0.65:v));
      assert.ok(!bodies[i].hitWall);
      tuners[i].observe([{sensor:'gyro',tick:t+1,values:{yaw:bodies[i].yawRate*180/Math.PI}}]);
    }
    assert.ok(Math.abs(bodies[0].yawRate+bodies[1].yawRate)<1e-12);
    assert.ok(tuners[0].response.every((v,i)=>Math.abs(v-tuners[1].response[1-i])<1e-12));
  }
  assert.ok(tuners[0].response[0]<0.85);
}
console.log('Passed single and double seams, same-direction control and 1,200 mirrored live ticks.');
