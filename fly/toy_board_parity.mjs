// Does the fly toy behave the same when its five-adder board comes from the compiled bundle?
// Runs the toy's own script (physics, senses, brain, world) headless from two page versions on the same worlds
// and compares every physics tick's state. Default options (field adders, brake on, normalizer eye).
//   node fly/toy_board_parity.mjs OLD.html NEW.html OUT.json [seconds]
// OLD_BUNDLE=path loads that compiled/flight.js for the old page (when the bundle's ports changed too).
import {readFileSync, writeFileSync} from 'node:fs';
import {resolve} from 'node:path';

const docs = resolve(import.meta.dirname, '../docs');
const asset = p => readFileSync(resolve(docs, p), 'utf8');
function load(htmlPath, bundle) {
  const window = {};
  for (const p of ['fly/fly_parts.js', 'fly/fly_norm.js', 'fly/fly_calib.js', 'fly/fly_field.js', 'style/volumes.js'])
    new Function('window', asset(p))(window);
  new Function('window', bundle ? readFileSync(bundle, 'utf8') : asset('fly/compiled/flight.js'))(window);
  const html = readFileSync(htmlPath, 'utf8');
  const start = html.indexOf("'use strict';\nconst P = window.FLY_PARTS");
  const end = html.indexOf('// ---------------------------------------------------------------- drawing', start);
  if (start < 0 || end < 0) throw Error('toy script not found in ' + htmlPath);
  return new Function('window', 'Volumes', 'BRAKE', asset('fly/adder.js') + html.slice(start, end) + `
    return {dt: DT, step: tick,
      begin(seed, m, world) { rngS = world; for (let i = 0; i < 3; i++) rnd(); opt.seed = String(seed); opt.m = String(m); if (BRAKE) opt.brake = BRAKE; reset(); },
      state() { return [...fly.p, ...fly.v, ...fly.w, ...fly.R.flat(), ...fruit]; },
      scores() { return {eaten, soft, crashes}; }};`)(window, window.Volumes, BRAKE);
}
const [oldHtml, newHtml, out, secs = '20'] = process.argv.slice(2);
const BRAKE = process.env.BRAKE;   // 'off' to fly without the landing brake
const A = load(oldHtml, process.env.OLD_BUNDLE), B = load(newHtml), rows = [];
for (const seed of [1, 2, 3]) for (const m of [1, 2]) for (const world of [751, 787, 1009]) {
  A.begin(seed, m, world); B.begin(seed, m, world);
  const ticks = Math.round(Number(secs) / A.dt); let diff = 0, first = -1;
  for (let t = 0; t < ticks; t++) {
    A.step(); B.step();
    const a = A.state(), b = B.state();
    for (let i = 0; i < a.length; i++) { const d = Math.abs(a[i] - b[i]); if (d > diff) diff = d; if (d > 0 && first < 0) first = t; }
  }
  rows.push({seed, density: m, world, ticks, maxStateDiff: diff, firstDiffTick: first, old: A.scores(), compiled: B.scores()});
  console.log(JSON.stringify(rows.at(-1)));
}
writeFileSync(out, JSON.stringify({seconds: Number(secs), brake: BRAKE || 'on', rows}, null, 2) + '\n', {flag: 'wx'});
