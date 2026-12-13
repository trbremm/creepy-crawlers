import { shelterMove } from '../docs/pillbug/shelter-demo.mjs';
import assert from 'node:assert/strict';
import { writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
import { Brain, Needs } from '../docs/pillbug/echo-donor.mjs';
import { implant, extendedMemory } from '../docs/pillbug/implant.mjs';
import { createPillbug, course } from '../docs/pillbug/sim.mjs';
import { GAP_TRIALS, GAP_GOAL, gapCourse, gapObserver } from '../docs/pillbug/gap.mjs';

if (process.argv[2]) {
  const donor=createRequire(import.meta.url)(resolve(process.argv[2],'docs/bolt/echo.js'));
  for(const seed of [1,2,3]) for(const history of [true,false]) {
    const expected=new donor.Brain(seed,{history}), actual=new Brain(seed,{history});
    const a=new donor.Needs(), b=new Needs();
    for(let k=0;k<600;k++) {
      const args=[k%150<25?1/60:0,(Math.sin(k*.03)+1)/2];
      const x=a.step(...args), y=b.step(...args);
      assert.deepEqual(x,y);
      const pulse=[20,56,149,161,340,389,500,550].includes(k);
      assert.deepEqual(actual.step(pulse,y),expected.step(pulse,x));
    }
  }
  console.log('Donor matches 3600 ticks');
}
for(const seed of [1,2,3]) {
  for (const gap of [6,11,12,47,48,49,50,51,198,199,200,201,205]) {
    for (const phase of [0,1,2,3]) {
      const brain=new Brain(seed,{memory:extendedMemory(seed)});
      let state;
      for (let t=0;t<=gap+phase;t++) state=brain.step(t===phase || t===gap+phase,[.8,0]);
      assert.equal(Boolean(state.prior),gap<200);
    }
  }
  const memory=extendedMemory(seed);
  for(let k=0;k<=205;k++) {
    const [recent,older]=memory.step(k===0);
    assert.equal(recent,Number(k<12));
    assert.equal(older,Number(k>=12 && k<200));
  }
}
const rows=[], round=x=>+x.toFixed(5);
function run(seed,mode,task) {
  const gap=typeof task==='number';
  const world=gap?gapCourse(task,GAP_TRIALS[seed-1]):course(task==='spatial'?'spatial':'smooth');
  const scorer=gap?gapObserver(world):null;
  const bug=createPillbug({seed,world,goal:gap?GAP_GOAL:undefined,
    mind:mode==='original'?null:implant(seed,mode!=='cut',mode==='extended')});
  let s=bug.snapshot(), empty=null, maxRest=0, moves=0;
  const pulses=[], choices=[], trace=[];
  const pair=task==='short'||task==='long';
  for(let k=0;k<(task==='shuttle'?3000:gap?2000:pair?240:3000);k++){
    const point=shelterMove(task,k,s);
    if(point) { bug.setGoal(point); moves++; }
    bug.step();
    s=bug.snapshot();
    scorer?.update(s);
    const e=s.echo;
    if(e?.pulse) pulses.push(k);
    if(e?.age===5) choices.push(e.motor);
    if(e) maxRest=Math.max(maxRest,e.rest);
    if(!s.energy) empty??=round(s.time);
    if(pair || k%50===49) trace.push([k,...s.position,s.energy,s.speed,e?.rest??0,e?.motor??0].map(round));
    if(!pair && task!=='shuttle' && s.arrivedAt!==null) break;
  }
  const row={task,seed,mode,arrival:s.arrivedAt===null?null:round(s.arrivedAt),empty,moves,
    reserve:round(s.energy),maxRest:round(maxRest),pulses,choices,route:scorer?.result(),trace};
  rows.push(row);
  console.log(task,seed,mode,row.arrival,empty,moves,row.reserve,row.maxRest,pulses.join(','),choices.join(','),row.route?.crossed??'');
  return row;
}
for(const task of ['short','long','smooth','spatial',.98,1.05,'shuttle']) for(const seed of [1,2,3]) {
  if(!['short','long'].includes(task)) run(seed,'original',task);
  const a=run(seed,'intact',task), b=run(seed,'cut',task);
  const c=run(seed,'extended',task);
  if(task==='short') {
    assert.deepEqual(a.trace.slice(0,141),b.trace.slice(0,141));
    assert.ok(a.choices[1]<0 && b.choices[1]>0);
    assert.ok(a.trace[205][1]-b.trace[205][1]>.9);
    assert.deepEqual(a.trace,c.trace);
  }
  if(task==='long') {
    assert.deepEqual(a.trace,b.trace);
    assert.ok(c.choices[1]<0 && a.choices[1]>0);
  }
  if(task==='shuttle') assert.ok(c.choices[1]<0 && a.choices[1]>0);
  if(['smooth','spatial',.98,1.05].includes(task)) {
    // 12-13: rolling uphill now pays for height (ENERGY.climb); the hillside trip of seed 3 went 27.1 -> 33.2 s.
    assert.ok(a.arrival!==null && a.arrival<(task==='spatial'?40:30));
    assert.deepEqual(a.trace,c.trace);
  }
}
writeFileSync(new URL('implant-results.json',import.meta.url),JSON.stringify({columns:['tick','x','y','reserve','speed','rest','motor'],rows}));
