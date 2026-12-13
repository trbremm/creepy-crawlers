'use strict';
// Independent probe of the rhythm reader + seam (verifier, not author).
// usage: node probe.cjs packetDir scenes.json weightsDir variants.json conditions.json out.json [live]
const fs = require('fs'), path = require('path');
const [packet, scenesFile, wdir, varFile, condFile, outFile, liveFlag] = process.argv.slice(2);
const {run} = require(path.resolve(packet, 'flight.cjs'));
const rhythmReader = require(path.resolve(__dirname, '../../docs/volume/rhythm.js'));
const makeSeam = require(path.resolve(__dirname, '../../docs/volume/seam.js'));
const scenes = JSON.parse(fs.readFileSync(scenesFile));
const variants = JSON.parse(fs.readFileSync(varFile));
const conds = JSON.parse(fs.readFileSync(condFile));
const live = liveFlag === 'live';
const TICK = 0.001;

function factory(v) {
  if (v.kind === 'hand') return require(path.resolve(packet, 'cadence.cjs'));
  const w = JSON.parse(fs.readFileSync(path.join(wdir, `rhythm_s${v.seed}.json`)));
  if (v.kind === 'orig') return () => { const t = rhythmReader(w); return x => t(x).alternating; };
  return () => {
    const t = rhythmReader(w);
    let m = 0, cross = null;
    if (v.kind === 'seam') cross = makeSeam(Math.sqrt(1 / Math.atanh(v.r)), v.crossed !== false, v.inj ?? .25);
    return x => {
      const o = t(x);
      if (x.pulse) {
        const g = o.short - o.long;
        if (cross) m = cross(g);
        else m = v.sign * v.r * m + (v.inj ?? .25) * g; // scalar control
      }
      return Math.abs(m) >= (v.gate ?? .8) ? o.alternating : 0;
    };
  };
}
// seam.js injects gap/4 fixed; wrap to allow other injection
function schedule(scene, c, k) {
  // deterministic RNG per scene and condition
  let s = (scene.seed * 7919 + k * 104729 + (c.rng || 0)) >>> 0;
  const rnd = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
  const gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(2 * Math.PI * rnd());
  const iv = ch => (ch === 'S' ? scene.short : scene.long) * (c.scale || 1) * (1 + (c.jitter || 0) * gauss());
  const on = []; let t = scene.onset, i = 0;
  const w1 = c.word, w2 = c.then;
  // random phase into the word so each scene starts elsewhere
  i = c.phase === 'rand' ? Math.floor(rnd() * w1.length) : 0;
  let j = 0, switched = false, switchAt = null;
  while (t < 4.2) {
    on.push(t);
    if (w2 && !switched && t >= c.at) { switched = true; switchAt = on.length; j = c.phase === 'rand' ? Math.floor(rnd() * w2.length) : 0; }
    const ch = switched ? w2[j++ % w2.length] : w1[i++ % w1.length];
    t += Math.max(iv(ch), (c.duty || .014) + .002);
  }
  return {on, switchAt};
}
function lit(on, duty, time) {
  // binary search last onset <= time
  let lo = 0, hi = on.length - 1, a = -1;
  while (lo <= hi) { const mid = (lo + hi) >> 1; if (on[mid] <= time) { a = mid; lo = mid + 1; } else hi = mid - 1; }
  return a >= 0 && time - on[a] < duty;
}
function replay(make, scene, c, k) {
  const cad = make(); const {on, switchAt} = schedule(scene, c, k); const duty = c.duty || .014;
  let was = false; const atPulse = [];
  for (let tick = 0; tick < 4200; tick++) {
    const time = tick * TICK, l = lit(on, duty, time);
    const level = cad({pulse: l && !was, dt: TICK});
    if (l && !was) atPulse.push(null);
    if (atPulse.length && tick % 1 === 0) atPulse[atPulse.length - 1] = level; // level just before next pulse
    was = l;
  }
  return {levels: atPulse, switchAt};
}
const out = {};
for (const v of variants) {
  const make = factory(v);
  const key = v.name;
  out[key] = {};
  conds.forEach((c, k) => {
    const rec = scenes.map(sc => {
      const r = {};
      const rp = replay(make, sc, c, k);
      r.levels = rp.levels.map(x => +x.toFixed(3)); r.switchAt = rp.switchAt;
      if (live) {
        const {on} = schedule(sc, c, k); const duty = c.duty || .014;
        const f = run(require(path.resolve(packet, 'pilot.cjs')), require(path.resolve(packet, 'sensor.cjs')), sc, 'visual', false,
          {sensorPorts: {makeCadence: make}, reject: !c.food, brightness: t => lit(on, duty, t) ? 1 : .25});
        r.pass = f.pass; r.capture = f.capture; r.safe = f.safe;
      }
      return r;
    });
    out[key][c.name] = rec;
  });
}
fs.writeFileSync(outFile, JSON.stringify(out));
