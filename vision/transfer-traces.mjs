import {createPillbug,DT} from '../docs/pillbug/sim.mjs';
import {GAP_TRIALS,GAP_GOAL,gapCourse} from '../docs/pillbug/gap.mjs';
import {trial} from '../sphero/axis-fixtures.mjs';
import {makeAxis} from '../docs/bolt/recall/axis.js';
import records from '../docs/bolt/recall/axis-weights.js';

const gaps=[],gyro=[];
for(const width of [.85,1.05,1.8])for(const [i,fixture] of GAP_TRIALS.entries()){
  const animal=createPillbug({world:gapCourse(width,fixture),goal:GAP_GOAL,seed:i+1});
  const rows=[];
  for(let t=0;t*DT<40;t++){
    animal.step();
    const s=animal.snapshot();
    rows.push([...s.senses.whiskers,s.senses.scent]);
    if(s.arrivedAt!==null)break;
  }
  gaps.push({width,fixture,rows});
}
for(const seed of [71,93,127])for(const x of [.28,.5,.72])for(const side of [0,-1,1]){
  const values=[];
  trial({course:[[x,.56]],seed,observe(p,t){
    if(t===35&&side)p.disturb('brush',side);
    if(t)values.push(p.midroll.spin);
  }},makeAxis(records));
  gyro.push({side,seed,x,values});
}
console.log(JSON.stringify({gaps,gyro,dt:DT}));
