'use strict';
// Fixed-head counterexample for the rhythm fly. Reproduce with
// node cog/skeptic_lamps.cjs
const assert = require('node:assert/strict');
const fly = '../fly/rhythm_handoff';
const {sensor} = require(fly + '/bearing/sensor.cjs');
const makeSensor = sensor(require(fly + '/bearing/b1.json'), require(fly + '/vision_check/tied.cjs')(1));
const pilot = require(fly + '/results/20261212/worker-01/pilot.cjs');
const edges = [20,80,220,280,420,480,620,680,820,880];
const last = edges.at(-1), stop = last + 321;
const magnitude = ({cue}) => Math.hypot(...cue);
const peak = trace => Math.max(...trace.map(magnitude));

function replay(seed, side, pattern) {
  const lights = Array(stop).fill(0);
  edges.forEach((t, i) => lights.fill(side * pattern[i], t, t+14));
  const makeCadence = require(fly + '/school/s' + seed + '.cjs');
  const read = makeSensor({makeCadence}), steer = pilot();
  return lights.map(light => {
    const ring = Array(12).fill(.05);
    if (light) ring[light === 1 ? 2 : 10] += .65;
    const cue = read(ring, .001);
    const drive = steer({cue, hunger:1, flow:[0,0], height:.20, dt:.001});
    return {cue, drive};
  });
}

for (const seed of [1,2,3]) for (const side of [1,-1]) {
  const alternating = edges.map((_,i) => i%2 ? 1 : -1);
  const run = pattern => replay(seed, side, pattern);
  const single = run(edges.map(() => 1));
  const pair = run(alternating);
  const onlyA = run(alternating.map(x => x === 1 ? 1 : 0));
  const onlyB = run(alternating.map(x => x === -1 ? -1 : 0));
  const stranger = run(edges.map(t => t === last ? 1 : -1));
  const alone = run(edges.map(t => t === last ? 1 : 0));
  const warm = pair.slice(650,1000);
  const strong = warm.filter(row => magnitude(row) >= .8).length;
  const delta = Math.max(...pair.map((row,t) => Math.abs(magnitude(row)-magnitude(single[t]))));
  console.log({seed, side, isolatedMax:Math.max(peak(onlyA), peak(onlyB)), strong,
    delta, firstFlashAlone:magnitude(alone[last]), inherited:magnitude(stranger[last]),
    lateralBefore:stranger[last-1].drive[1], lateralAfter:stranger[last].drive[1]});
  assert.ok(delta < 1e-12 && strong === warm.length);
  assert.ok(Math.max(peak(onlyA),peak(onlyB),peak(alone)) <= .2);
  assert.ok(magnitude(stranger[last]) >= .8);
  assert.ok(stranger[last-1].drive[1] * side < 0 && stranger[last].drive[1] * side > 0);
  for (const trace of [pair,stranger]) assert.deepEqual(trace.slice(last),single.slice(last));
}

// Same retinal stream from two physical histories. All angles in retinal columns.
// A stationary lamp with an observer turning between pulses vs a new lamp
// on a fixed head. The observer's turn is experimenter knowledge only.
function movie(side, turns) {
  const turn = turns ? -side : 0;
  const lamp = turns ? 0 : side;
  return {turn, rings:Array.from({length:stop},(_,t) => {
    const ring = Array(12).fill(.05);
    if (edges.some(e => t >= e && t < e + 14)) {
      const relative = t < last ? 0 : lamp-turn;
      ring[(relative+12)%12] += .65;
    }
    return ring;
  })};
}
function measured(rings, seed) {
  const makeCadence = require(fly + '/school/s' + seed + '.cjs');
  const read = makeSensor({makeCadence});
  return rings.map(r => read(r, .001));
}
function direction([forward,left]) { return Math.atan2(left,forward)*6/Math.PI; }
for(const seed of [1,2,3]) for(const side of [1,-1]){
  const familiar = movie(side,true), stranger = movie(side,false);
  assert.deepEqual(familiar.rings,stranger.rings);
  const trace = measured(familiar.rings,seed);
  assert.deepEqual(trace,measured(stranger.rings,seed));
  const shift = direction(trace[last])-direction(trace[edges.at(-2)]);
  const same = turn => Math.abs(shift+turn)<.5;
  assert.ok(!same(0));
  // Correct assignment, then swapping the turn between the two histories.
  const score = (a,b) => Number(same(a.turn)) + Number(!same(b.turn));
  assert.equal(score(familiar,stranger),2);
  assert.equal(score(stranger,familiar),0);
  console.log(seed, side, 'retinal shift (degrees)', Math.round(shift*30),
    'correct out of two, no turn / true / swapped',score(stranger,stranger),
    score(familiar,stranger),score(stranger,familiar));
}
