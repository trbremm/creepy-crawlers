// Check turning by bending in the browser (libbug.js Bender + Brain.setBend/setReverse, vbug.js VMilli with bending) against Python
// (library/bendsteer.py --ref: library/results/js_ref_bend_*.json). node bend_test.js
const S = require('./sim.js'), V = require('./vbug.js'); V.load(require('./vbug_parts.json'));
const SB = require('./seebug.js'); SB.load(require('./seebug_parts.json'));
const B = require('./libbug.js'); B.load(require('./libbug_parts.json'));
const fs = require('fs'), REF = __dirname + '/../../library/results/';
function leadPose(e, rev) {                          // bendsteer.lead_pose: the head, or walking backwards the tail end facing back
  const [c, psi] = e.shape(e.q), SEG = B.parts.consts.SEG;
  if (!rev) return [e.world([c[0][0] + SEG / 2 * Math.cos(psi[0]), c[0][1] + SEG / 2 * Math.sin(psi[0])]), e.th];
  const k = c.length - 1; return [e.world([c[k][0] - SEG / 2 * Math.cos(psi[k]), c[k][1] - SEG / 2 * Math.sin(psi[k])]), e.th + psi[k] + Math.PI];
}
let bad = 0;
for (const f of fs.readdirSync(REF).filter(f => /^js_ref_bend_.*\.json$/.test(f)).sort()) {
  const r = JSON.parse(fs.readFileSync(REF + f)), T = r.ticks.length;
  // 1. brain and bender alone, on Python's inputs
  let b = new B.Brain(r.bug, r.ns); b.setReverse(r.rev); b.setBend(true); let eAct = 0, eB = 0;
  for (const k of r.ticks) { const act = b.step(k.eye, k.a, k.h); act.forEach((p, i) => p.forEach((v, j) => eAct = Math.max(eAct, Math.abs(v - k.act[i][j]))));
    const ba = b.bend.act(b.s0, k.q, k.vf); ba.forEach((v, j) => eB = Math.max(eB, Math.abs(v - k.bact[j]))); }
  // 2. closed loop: body, eyes at the leading end, food
  b = new B.Brain(r.bug, r.ns); b.setReverse(r.rev); b.setBend(true); const e = new V.VMilli(r.ns); e.reset(r.a0); e.th = r.th0;
  const food = r.food0.map(q => q.slice()), queue = r.new.flatMap(([t, idx, nf]) => nf); let eaten = 0, first = null, eCL = 0;
  for (let t = 0; t < T; t++) { const [head, hth] = leadPose(e, r.rev), eye = V.eyes(head, hth, food), act = b.step(eye, e.a, e.h); e.step(act, b.bend.act(b.s0, e.q, e.vlast || 0));
    for (let i = 0; i < food.length; i++) if (Math.hypot(food[i][0] - head[0], food[i][1] - head[1]) < 1.5) { eaten++; food[i] = queue.length ? queue.shift() : [1e3, 1e3]; }
    const d = Math.hypot(e.pos[0] - r.ticks[t].pos[0], e.pos[1] - r.ticks[t].pos[1]); eCL = Math.max(eCL, d); if (first === null && d > 0.01) first = t; }
  console.log(`${f}: bug ${r.bug}, ${r.ns} segments, ${r.rev ? 'backward' : 'forward'}, ${T} ticks`);
  console.log(`  alone (Python's inputs): max |leg command diff| ${eAct.toExponential(2)}, max |bend command diff| ${eB.toExponential(2)}`);
  console.log(`  closed loop: ate ${eaten} (Python ${r.eaten}); max position diff ${eCL.toExponential(2)} m; first > 1 cm at tick ${first === null ? 'never' : first}`);
  if (eAct > 1e-3 || eB > 1e-3 || eaten !== r.eaten) bad++;
}
console.log(bad ? `${bad} reference(s) differ` : 'all references agree');
