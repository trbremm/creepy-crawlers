'use strict';
// Load the toy's flight board (docs/fly/rhythm-board.js) in Node and fly the two-lamp world
// with any reader seed, body seed, lamp layout, timing and handoff. Mirrors docs/fly/rhythm-world.js.
const fs = require('fs'), path = require('path'), vm = require('vm');
const root = path.resolve(__dirname, '../../..');
const H = path.join(__dirname, '..');
function board() {
  const ctx = {console, Math, Float64Array, Int32Array, Array, Object, JSON};
  ctx.window = ctx; ctx.globalThis = ctx;
  ctx.require = p => { throw new Error('require ' + p); };
  vm.createContext(ctx);
  for (const f of ['fly_parts.js', 'fly_calib.js', 'adder.js', 'rhythm-board.js'])
    vm.runInContext(fs.readFileSync(path.join(root, 'docs/fly', f), 'utf8'), ctx, {filename: f});
  return ctx.RhythmFlight;
}
const RF = board();
const tied = require(path.join(H, 'vision_check/tied.cjs'));
const bearing = require(path.join(H, 'bearing/sensor.cjs'));
const cadence = k => require(path.join(H, `school/s${k}.cjs`));
const pilotMod = require(path.join(H, 'results/20261212/worker-01/pilot.cjs'));
const bw = k => JSON.parse(fs.readFileSync(path.join(H, `bearing/b${k}.json`), 'utf8'));

// One flight. cfg: reader (1..3), body (1..3), lamps [[x,y,z],[x,y,z]], start [x,y,z],
// gaps: function(i) -> ms of i-th gap (i=0 first gap), first: first flash ms,
// plan: function(t, flashIndex) -> 0 (A), 1 (B) or -1 (dark) for the flash at time t,
// reset: ms at which the cadence reader is replaced by a fresh one (or null),
// limit: ms, gateOpen: force cadence evidence 1 (rhythm port open).
function fly(cfg) {
  const {Fly, Brain, DT, heading, mv, ommatidia} = RF;
  const r = cfg.reader || 1, lamps = cfg.lamps;
  const f = new Fly(cfg.start || [-.105, 0, .2], 0);
  const brain = new Brain(cfg.body || 1, 'part', '1', false, 'off');
  brain.eH = brain.eV = {step: () => [0, 0]};
  const pilot = pilotMod();
  const makeC = cfg.gateOpen ? () => () => 1 : cadence(r);
  // The sensor reads cadence through `live`, so a reset can swap in a fresh register
  // (bearing memory and the detector's previous frame are kept).
  let live = null;
  const sense = bearing.sensor(bw(r), tied(r))({makeCadence: () => { live = makeC(); return a => live(a); }});
  const resetSense = () => { live = makeC(); };
  let next = cfg.first ?? 25, k = 0, active = -1, last = [-1e9, -1e9];
  const out = {end: '', ms: 0, flashes: [], minD: [1, 1], path: [], drift: 0};
  for (let t = 0; t < (cfg.limit || 3500); t++) {
    if (cfg.reset != null && t === cfg.reset) resetSense();
    if (t === next) {
      active = cfg.plan(t, k);
      if (active >= 0) { last[active] = t; out.flashes.push([t, active]); }
      next += cfg.gaps(k, t); k++;
    }
    const ring = Array(12).fill(.05);
    if (active >= 0 && t - last[active] < 14) {
      const light = ommatidia(f, lamps[active], 'h');
      for (let i = 0; i < 12; i++) ring[i] = light[i];
    }
    const [frame] = heading(f.R);
    const cue = sense(ring, 2 * DT);
    const [fw, left, climb] = pilot({cue, hunger: 1, height: f.p[2], flow: mv(frame, f.v).slice(0, 2), dt: 2 * DT});
    brain.eh = [fw, left]; brain.ev = [0, climb];
    const u = brain.call(f, [0, 0, .2]);
    for (let i = 0; i < 2; i++) f.step(u);
    out.ms = t + 1;
    if (t % 20 === 0) out.path.push([t, +f.p[0].toFixed(4), +f.p[1].toFixed(4), +f.p[2].toFixed(4), +Math.hypot(...cue).toFixed(3)]);
    out.drift = Math.max(out.drift, Math.hypot(f.p[0] - (cfg.start || [-.105])[0], f.p[1] - (cfg.start || [0, 0])[1]));
    const d = lamps.map(p => Math.hypot(...p.map((x, i) => x - f.p[i])));
    out.minD = out.minD.map((m, i) => Math.min(m, d[i]));
    const c = d.findIndex(x => x <= .035);
    if (c >= 0) { out.end = 'AB'[c]; break; }
    if (Math.abs(f.p[0]) > .192 || Math.abs(f.p[1]) > .30 || f.p[2] <= 0 || f.R[2][2] < .17) { out.end = 'out'; break; }
  }
  out.final = f.p.map(x => +x.toFixed(4));
  return out;
}
module.exports = {fly, RF};
