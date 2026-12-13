// Run with node pillbug/agency.mjs [--far] [--json]. The experimenter controls
// both the temporary drive cut and the movie. Neither reaches the implant.
import assert from 'node:assert/strict';
import {createPillbug, course, DT} from '../docs/pillbug/sim.mjs';
import {implant} from '../docs/pillbug/implant.mjs';

const duration = 15, eps = 1e-9;
const distance = process.argv.includes('--far') ? 2.1 : .64;
const minus = (a,b) => a.map((value,i) => value-b[i]);
function play(seed, pause, movie) {
  const world = course('smooth');
  const brain = implant(seed);
  const goal = [world.start[0]+distance,world.start[1]];
  let tick, stimulus;
  const bug = createPillbug({seed, world, goal, mind:(scent,cover,effort) => {
    stimulus = [scent,cover,effort];
    const echo = brain(...stimulus);
    if (tick >= pause && tick < pause+duration) echo.gainNow = 0;
    return echo;
  }});
  const rows = [];
  for(tick=0;tick<=80;tick++){
    const {position} = bug.snapshot();
    // Replay relative vectors instead of directly feeding a scent trace.
    if(movie) bug.setGoal(position.map((x,i)=>x+movie[tick].offset[i]));
    const s = bug.snapshot();
    const offset = minus(s.goal, position);
    if(movie) assert.ok(Math.hypot(...minus(offset,movie[tick].offset))<eps);
    bug.step();
    const {echo} = bug.snapshot();
    rows.push({tick,offset,position,travel:s.distanceWalked+s.distanceRolled,
      gait:s.posture,stimulus,pulse:echo.pulse,command:echo.command,gain:echo.gainNow});
  }
  return rows;
}

function compare(ref, replay, start) {
  const end = start+duration;
  const first = fn => ref.findIndex((r,k) => fn(r,replay[k]));
  const drift = rows => rows[end].stimulus[0]-rows[start].stimulus[0];
  const firstInput = first((r,q)=>Math.hypot(...minus(r.stimulus,q.stimulus))>eps);
  const firstScent = first((r,q)=>Math.abs(r.stimulus[0]-q.stimulus[0])>eps);
  const firstGain = first((r,q)=>Math.abs(r.gain-q.gain)>eps);
  assert.ok(firstInput===-1 || firstInput>start);
  return {gait:ref[start].gait, mm:1000*(ref[end].travel-ref[start].travel),
    fixedTick:ref[start+1].stimulus[0]-ref[start].stimulus[0],
    movieTick:replay[start+1].stimulus[0]-replay[start].stimulus[0],
    fixedDrift:drift(ref),movieDrift:drift(replay),
    firstInput,firstScent,firstGain};
}

const results = [], traces = [];
for(const seed of [1,2,3]){
  const fixed = new Map([Infinity,50,30].map(t=>[t,play(seed,t)]));
  for(const [pause,film] of [[Infinity,Infinity],[50,Infinity],[50,50],[30,50]]){
    const reference = fixed.get(pause), replay = play(seed,pause,fixed.get(film));
    const row = {seed,stop:pause===Infinity?'none':pause,film:film===Infinity?'go':film,
      ...compare(reference,replay,pause===Infinity?50:pause)};
    if (pause===film) assert.equal(row.firstInput,-1);
    results.push(row);
    traces.push({row,reference,replay});
  }
}
if(process.argv.includes('--json')) console.log(JSON.stringify({DT,distance,duration,eps,traces}));
else console.table(results.map(r=>Object.fromEntries(Object.entries(r).map(
  ([k,v])=>[k,typeof v==='number'?+v.toFixed(6):v]))));
