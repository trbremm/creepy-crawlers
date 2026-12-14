/* Rolling lessons for the tap ear (sphero/rollear.py, log 2026-12-13 19:24).
   Short lives of the whole Frankenbolt's body and sensor (Skin and the planar twin of docs/frankenbolt/whole.js):
   a quiet second, then 16 ticks with own pushes and knocks at random, some on the same tick as in the locked animal.
   Every row carries the motor command the body gave at that moment (the efference copy).

   node sphero/rollear_world.cjs OUT.jsonl EPISODES SEED [self=lo,hi] [rumble=lo,hi] [lift=lo,hi] [levels=0,.05,...] [babble=1] [coincide=.45]
   One JSON line per episode: {d, self, rumble, lift, taps, pushes, rows: [[t, tt, x, y, z, cmd], ...]}. */
'use strict';
const fs = require('node:fs'), path = require('node:path');
const docs = path.join(__dirname, '..', 'docs');
globalThis.TapEar = require(path.join(docs, 'bolt', 'tapear.js'));
require(path.join(docs, 'frankenbolt', 'parts.js'));
require(path.join(docs, 'frankenbolt', 'live.js'));
require(path.join(docs, 'frankenbolt', 'whole.js'));
const {Skin} = globalThis.FrankenWhole, {createTwin} = globalThis.FrankenParts;
const STEP = .005, G = 9.81, TICK = .2;

// One life. `plan` (optional) fixes the events: {pushes: [tick...], knocks: [seconds after the quiet second...]}.
function episode(seed, {d, self, rumble, lift, ticks = 16, plan = null, babble = false, coincide = 0}) {
  const R = globalThis.TapEar.rng(seed ^ 0x0ea4), skin = new Skin(d, seed, {self, rumble, lift});
  const twin = createTwin({start: [R.uniform(.5, 2.3), .825]});
  let dir = R.uniform() < .5 ? 1 : -1;
  const rows = [], taps = [], pushes = [];
  const pushTicks = new Set(), knockAt = [];
  // babble: two silent pushes first (4 to 8 ticks apart, then 4 to 6 quiet ticks), so the ear can feel what its own
  // push does in this body before anything knocks
  const gap = babble ? 4 + Math.floor(R.uniform(0, 5)) : 0, lead = babble ? gap + 4 + Math.floor(R.uniform(0, 3)) : 0;
  if (babble) { pushTicks.add(0); pushTicks.add(gap); ticks += lead; }
  if (plan) { plan.pushes.forEach(k => pushTicks.add(k + lead)); knockAt.push(...plan.knocks.map(t => t + lead * TICK)); }
  else {
    const rest = R.uniform() < .15;              // some lives never push
    let lastPush = -9, lastKnock = -9;
    for (let k = lead; k < ticks; k++) {
      const push = !rest && k - lastPush >= 2 && R.uniform() < .22;
      if (push) { pushTicks.add(k); lastPush = k; }
      // Knocks do not depend on pushes: one tick in six, anywhere in the tick, pushing or not. `coincide` > 0 is
      // the first two schools' recipe (a knock on that share of pushes, half of them .02 s in as in the locked
      // animal, none on other push ticks): those ears learned "I pushed, so a knock is likely" (log 2026-12-13 21:1x).
      const u = R.uniform(), v = R.uniform();
      const when = coincide ? (push && u < coincide ? (v < .5 ? .02 : R.uniform(0, .18)) : !push && u < .16 ? R.uniform(0, TICK) : null)
        : u < .16 ? R.uniform(0, TICK) : null;
      if (when !== null && k * TICK + when - lastKnock >= .2) { lastKnock = k * TICK + when; knockAt.push(lastKnock); }
    }
  }
  knockAt.forEach(t => skin.knock(1 + t));
  for (let k = -5; k < ticks; k++) {
    const x = twin.observe().position[0];
    if (x > 2.42) dir = -1;
    if (x < .38) dir = 1;
    const push = pushTicks.has(k), cmd = {speed: push ? .72 : 0, heading: dir > 0 ? 0 : Math.PI};
    if (push) pushes.push(skin.t);
    for (let j = 0; j < 40; j++) {
      const v0 = twin.snapshot().robot.velocity[0];
      twin.step(cmd);
      const v1 = twin.snapshot().robot.velocity[0];
      for (const r of skin.advance(STEP, dir * (v1 - v0) / STEP / G, Math.abs(v1))) rows.push([r.t, r.tt, ...r.v, push ? 1 : 0]);
    }
  }
  const round = v => Math.round(v * 1e6) / 1e6;
  return {d, self, rumble, lift, lead, dt: skin.p.dt, taps: knockAt.map(t => round(1 + t)), pushes: pushes.map(round), rows: rows.map(r => r.map(round))};
}

if (require.main === module) {
  const [out, n, seed0, ...rest] = process.argv.slice(2);
  const opt = Object.fromEntries(rest.map(a => { const [k, v] = a.split('='); return [k, v.split(',').map(Number)]; }));
  const self = opt.self || [.25, 4], rumble = opt.rumble || [0, .09], lift = opt.lift || [-.3, .3];
  const levels = opt.levels || Array.from({length: 21}, (_, i) => i / 20), babble = !!(opt.babble && opt.babble[0]), coincide = opt.coincide ? opt.coincide[0] : 0;
  const fd = fs.openSync(out, 'wx');
  for (let i = 0; i < +n; i++) {
    const seed = +seed0 + i, R = globalThis.TapEar.rng(seed ^ 0x7001);
    const d = levels[i % levels.length];
    // one life in eight has a sensor its own motion cannot reach (self 0), the rest spread evenly in log gain
    const s = self[0] === self[1] ? self[0] : R.uniform() < .125 ? 0 : Math.exp(R.uniform(Math.log(self[0]), Math.log(self[1])));
    fs.writeSync(fd, JSON.stringify(episode(seed, {d, self: s, rumble: R.uniform(rumble[0], rumble[1]), lift: R.uniform(lift[0], lift[1]), babble, coincide})) + '\n');
  }
  fs.closeSync(fd);
}
module.exports = {episode};
