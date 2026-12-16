// The same archived Pilot on every path. No access to calibration labels or tap schedules.
import pilot from './original/docs/bolt/echo-pilot.js';
export function createController(){
  const brains = Object.fromEntries(['hungry','fed','tired','deaf','forget'].map(name=>
    [name,new pilot.Pilot({seed:1,disconnect:name==='deaf',history:name!=='forget'})]));
  let mode;
  function controller(sample,tick){
    if(tick===0)mode=sample.mode;
    if(!['hungry','fed','tired','forget'].includes(mode)||sample.mode!==mode)
      throw Error('Invalid experiment state');
    const mind={};
    for(const [name,brain] of Object.entries(brains)){
      const row=brain.step({tick,acc:sample.acc,pose:sample.pose,
        meal:name==='fed'&&tick%30===0?1:0,work:name==='tired'&&tick<100?1:undefined});
      if(row.fault||!row.wheels.every(Number.isFinite))throw Error('Pilot fault');
      mind[name]=row;
    }
    const [left,right]=mind[mode].wheels;
    return {left,right,mind};
  }
  controller.traceMind=true;
  return controller;
}
