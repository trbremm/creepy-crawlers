// Check the JS water creatures (water.js) against Python (water/export_js.py reference runs). node water/web/water_test.js
const W0 = '../../walk/web/';
const S = require(W0 + 'sim.js'); globalThis.Sim = S; const V = require(W0 + 'vbug.js'); V.load(require(W0 + 'vbug_parts.json')); globalThis.VBUG = V;
const SB = require(W0 + 'seebug.js'); SB.load(require(W0 + 'seebug_parts.json')); globalThis.SEEBUG = SB;
const LB = require(W0 + 'libbug.js'); globalThis.LIBBUG = LB;
const WA = require('./water.js'); WA.load(require('./water_parts.json'));
const fs = require('fs'), REF = __dirname + '/../results/';
for (const f of fs.readdirSync(REF).filter(f => /^js_ref_.*\.json$/.test(f)).sort()) {
  const r = JSON.parse(fs.readFileSync(REF + f));
  if (r.name.startsWith('crab')) {
    const sp = r.spec, js = { clock: sp.clock.part, wave: [sp.wave[0][0]], seer: sp.seer, cord: [sp.cord[0][0]], legs: sp.legs, twist: sp.twist };
    let b = new LB.Brain(js, 4), eA = 0; for (const k of r.ticks) { const act = b.step(k.eye, k.a, k.h); act.forEach((p, i) => p.forEach((v, j) => eA = Math.max(eA, Math.abs(v - k.act[i][j])))); }
    b = new LB.Brain(js, 4); const e = new V.VMilli(4); e.reset(r.a0); e.th = r.th0; let eP = 0, eT = 0;
    r.ticks.forEach((k, t) => { const cl0 = WA.crabClaws(e, [0, 0]), eye = WA.ringEyes(cl0.mid, e.th, r.food); e.step(b.step(eye, e.a, e.h)); const cl = WA.crabClaws(e, b.seer.m);
      eP = Math.max(eP, Math.hypot(e.pos[0] - k.pos[0], e.pos[1] - k.pos[1])); cl.tips.forEach((p, i) => eT = Math.max(eT, Math.hypot(p[0] - k.tips[i][0], p[1] - k.tips[i][1]))); });
    console.log(`${f}: brain alone max |act diff| ${eA.toExponential(2)}; closed loop max pos diff ${eP.toExponential(2)} m, claw tip ${eT.toExponential(2)} m`); continue; }
  const name = r.name, octo = name.startsWith('octo'), body = octo ? WA.octopus() : WA.fish();
  const spec = { fish_hand: { i: 1, m: 'hand' }, fish_fin: { i: 2, m: null }, fish_fin_avgwave: { i: 2, m: null }, octo_hand: { i: 3, m: 'hand' } }[name];
  const i = spec.i, mus = spec.m || WA.parts.fins[WA.parts.fins.length - 1];
  const sp = { clock: ['wave_invert_s2', 'wave_invert_s3', 'wave_invert_s2'][i - 1], wave: r.wave || 'wave_body_avg_s2', cord: 'relay_avg_s3', bearing: `bearing_s${i}`, steer: `steer_s${i}`, muscle: mus };
  let br = octo ? new WA.OctoBrain(sp) : new WA.FishBrain(sp), eB = 0;
  for (const k of r.ticks) { const b = br.step(k.eye); b.forEach((x, c) => x.forEach((v, j) => eB = Math.max(eB, Math.abs(v - k.bends[c][j])))); }
  br = octo ? new WA.OctoBrain(sp) : new WA.FishBrain(sp); body.reset(0, 0, r.th0); let eP = 0;
  r.ticks.forEach(k => { const eye = WA.ringEyes(body.noseWorld(), body.th, r.food); body.step(br.step(eye)); eP = Math.max(eP, Math.hypot(body.x - k.pose[0], body.y - k.pose[1])); });
  console.log(`${f}: brain alone max |bend diff| ${eB.toExponential(2)}; closed loop max pose diff ${eP.toExponential(2)} m over ${r.ticks.length} ticks`);
}
