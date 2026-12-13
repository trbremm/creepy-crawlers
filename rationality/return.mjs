// Run from the project root with node rationality/return.mjs
import assert from 'node:assert/strict';
import {createPillbug, course, DT} from '../docs/pillbug/sim.mjs';
import {implant} from '../docs/pillbug/implant.mjs';

const rows = [];
function trial(seed, history, returns) {
  const bug = createPillbug({seed, world:course('smooth'), mind:implant(seed,history)});
  const path = [], pulses = [];
  let origin, contact, settled, spent, turn, delta;
  for (let t=0; t<800; t++) {
    const [x,y] = bug.snapshot().position;
    if (t===100) bug.setGoal([x+.65,y]);
    if (t===136) {
      origin = [x,y];
      bug.setGoal([x+1.35,y]);
    }
    if (returns && t===206) {
      const before = bug.snapshot().senses;
      bug.setGoal(origin);
      const after = bug.snapshot().senses;
      const [a,b] = before.gradient, [c,d] = after.gradient;
      turn = Math.atan2(Math.abs(a*d-b*c), a*c+b*d)*180/Math.PI;
      delta = after.scent - before.scent;
    }
    bug.step();
    const s = bug.snapshot();
    if(s.echo.pulse) pulses.push(t);
    path.push([s.position[0],s.position[1],s.goal[0],s.goal[1],s.echo.command,s.energy]);
    if(t>=206 && s.senses.cover) contact ??= t;
    if(t>=206 && s.arrivedAt!==null) {
      settled=t;
      spent=Object.values(s.energySpent).reduce((a,b)=>a+b,0);
      break;
    }
  }
  const gap = Math.hypot(...origin.map((v,i)=>v-path[205][i]));
  const row = {seed,history,returns,gap,contact,settled,spent,pulses,path,turn,delta};
  rows.push(row);
  return row;
}
for (const seed of [1,2,3]) {
  const a=trial(seed,true,false), b=trial(seed,true,true);
  const c=trial(seed,false,false), d=trial(seed,false,true);
  for (const [i,j] of [[a,b],[c,d]]) assert.deepEqual(i.path.slice(0,206),j.path.slice(0,206));
  assert.deepEqual(a.path.slice(0,141),c.path.slice(0,141));
  assert.deepEqual(b.path[206].slice(2,4),d.path[206].slice(2,4));
}
if(process.argv.includes('--json')) console.log(JSON.stringify({dt:DT,rows}));
else console.table(rows.map(({path,gap,spent,...r})=>({...r,cm:+(gap*100).toFixed(1),spent:+spent?.toFixed(3)})));
