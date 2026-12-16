import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { GAP_TRIALS, GAP_GOAL, gapCourse, gapObserver } from '../docs/pillbug/gap.mjs';
import { createPillbug, HEIGHT } from '../docs/pillbug/sim.mjs';

const file = name => new URL(name, import.meta.url);
const old = JSON.parse(readFileSync(file('results-gap-20261212.json'))).cases;
const src = file('../docs/pillbug/sim.mjs');
// Instrument a private module in memory so the toy and frozen weights stay untouched.
import { execFileSync } from 'node:child_process';
const raw = execFileSync('git',['show','79f8d87f:docs/pillbug/sim.mjs'],{encoding:'utf8'});
const asModule = source => import('data:text/javascript;base64,'+Buffer.from(source.replace(/from '([^']+)'/g, (_, path) => "from '" + new URL(path,src) + "'")).toString('base64'));
const original = await asModule(raw);
const current = readFileSync(src,'utf8');
const free = await asModule(current.replace('curl: 0.045','curl: 0'));
assert.equal(raw.match(/board\.avoid\(/g).length, 4);
assert.equal(raw.split('const [direct]').length, 2);
const code = raw.replace(/from '([^']+)'/g, (_, path) => "from '" + new URL(path,src) + "'")
  .replace(/board\.avoid\((.*)turnAway,/g, 'board.avoid($1seen,')
  .replace('const [direct]', `
      turnAway = intervention(time, turnAway);
      const seen = blind ? 0 : turnAway;
      const [direct]`) + `
let intervention, blind;
export function configure(fn, hide) { intervention = fn; blind = hide; }`;
const probe = await import('data:text/javascript;base64,' + Buffer.from(code).toString('base64'));
const round = x => +x.toFixed(5);
const runs = [];
function test(width, i, seed=i+1, mode='live', pulse=0, at=6, mirror=false) {
  const world = gapCourse(width, GAP_TRIALS[i]);
  const goal = [...GAP_GOAL];
  if (mirror) {
    world.start[1] = HEIGHT-world.start[1];
    world.heading *= -1;
    goal[1] = HEIGHT-goal[1];
  }
  let fired = 0;
  probe.configure((t,v) => {
    if (mode==='clear') return 0;
    if (pulse && Math.abs(t-at)<1e-7) {
      fired++;
      return Math.max(-1,Math.min(1,v+pulse));
    }
    return v;
  }, mode==='blind');
  const options = {world, goal, seed, clockAngle: mirror ? Math.PI : 0};
  const bug = (mode==='current'?createPillbug:mode==='free'?free.createPillbug:probe.createPillbug)(options), scorer = gapObserver(world);
  const reference = mode==='live' && !pulse ? original.createPillbug(options) : null;
  let s = bug.snapshot(), trace = [], peak=0, streak=0, longest=0;
  while (s.time<40 && s.arrivedAt===null) {
    const [a,b,c,d]=s.senses.whiskers;
    const l=Math.max(a,c), r=Math.max(b,d), prev=s.reflexes.turnAway;
    bug.step();
    s=bug.snapshot();
    scorer.update(s);
    if (reference) {
      reference.step();
      const ref=reference.snapshot();
      assert.deepEqual(s.position,ref.position);
      assert.equal(s.reflexes.turnAway,ref.reflexes.turnAway);
    }
    const v=s.reflexes.turnAway;
    if (!scorer.result().withdrew && !scorer.result().crossed) {
      peak=Math.max(peak,Math.abs(v));
      streak=Math.abs(v)>.77 ? (v*prev>0 ? streak+1 : 1) : 0;
      longest=Math.max(longest,streak);
    }
    trace.push([s.time,l,r,v,...s.position,s.speed,s.heading,s.stoneContacts].map(round));
  }
  if (pulse) assert.equal(fired,1);
  const result={width,start:'ABC'[i],seed,mode,pulse,at,mirror,...scorer.result(),
    arrival:s.arrivedAt===null?null:round(s.arrivedAt),peak:round(peak),longest};
  if (reference && seed===i+1 && !mirror) {
    const expected=old.find(row=>row.ratio===width).runs[i].active;
    assert.equal(result.arrival,expected.arrived);
    assert.equal(result.crossed,expected.crossed);
    assert.equal(s.stoneContacts,expected.contacts);
  }
  runs.push(result);
  return trace;
}
const traces={};
for (const width of [.85,.98,1.05]) for (const i of [0,1,2]) {
  traces[width+'ABC'[i]]=test(width,i);
  for(const mode of ['clear','blind','current','free']) {
    const trace=test(width,i,i+1,mode);
    if(width===.98 && i===2) traces[mode]=trace;
  }
}
for(const i of [0,1,2]) for(const seed of [1,2,3]) if(seed!==i+1) test(.98,i,seed);
for(const pulse of [-.5,-.1,.1,.5]) for(const at of [6,10,20]) {
  test(.98,2,3,'pulse',pulse,at);
  test(.98,2,3,'pulse',-pulse,at,true);
  const [a,b]=runs.slice(-2);
  assert.equal(a.crossed,b.crossed);
  assert.ok(Math.abs((a.arrival??0)-(b.arrival??0))<.061);
}
writeFileSync(file('escape-history.json'), JSON.stringify({runs,columns:
  ['seconds','leftBefore','rightBefore','turn','x','y','speed','heading','contacts'],traces}));
for(const r of runs.filter(r=>!r.mirror)) console.log(r.width,r.start,r.seed,r.mode,r.pulse,r.at,r.crossed,r.arrival,r.peak,r.longest);
console.table(traces['0.98C'].filter(([t])=>[2,3,4,5,5.98,6,7,8,10,20,30,40].includes(t)));

