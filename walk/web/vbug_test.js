// Check the JS volume bug (vbug.js) against the Python bug (bug/export_js.py reference runs). node vbug_test.js
// 1. brain alone: the Python eyes, angles and lifts in, compare the leg commands, steer line and clock tick by tick;
// 2. body alone: the Python leg commands in, compare the pose;
// 3. the whole bug closed-loop in JS (its own eyes, food as in Python), compare the pose and the food eaten.
const S = require('./sim.js'), V = require('./vbug.js'); V.load(require('./vbug_parts.json'));
const fs = require('fs'), REF = __dirname + '/../../bug/results/';
for (const f of fs.readdirSync(REF).filter(f => /^js_ref_.*\.json$/.test(f)).sort()) {
  const r = JSON.parse(fs.readFileSync(REF + f)), T = r.ticks.length;
  // 1. brain open loop
  let b = new V.Brain(r.bug, r.ns), eAct = 0, eS = 0, eC = 0, mAct = 0;
  for (const k of r.ticks) { const act = b.step(k.eye, k.a, k.h);
    act.forEach((p, i) => p.forEach((v, j) => { eAct = Math.max(eAct, Math.abs(v - k.act[i][j])); mAct = Math.max(mAct, Math.abs(k.act[i][j])); }));
    eS = Math.max(eS, Math.abs(b.s0 - k.s0)); eC = Math.max(eC, Math.abs(b.clockV - k.clock)); }
  // 2. body open loop
  let e = new V.VMilli(r.ns); e.reset(r.a0); e.th = r.th0; let eP = 0;
  for (const k of r.ticks) { e.step(k.act); eP = Math.max(eP, Math.hypot(e.pos[0] - k.pos[0], e.pos[1] - k.pos[1]), Math.abs(e.th - k.th)); }
  // 3. closed loop: food starts as in Python; when an item is eaten the next new position is taken from Python's list in order
  b = new V.Brain(r.bug, r.ns); e = new V.VMilli(r.ns); e.reset(r.a0); e.th = r.th0;
  const food = r.food0.map(q => q.slice()), queue = r.new.flatMap(([t, idx, nf]) => nf); let eaten = 0, firstOff = null, eCL = 0;
  for (let t = 0; t < T; t++) { const head = e.head(), eye = V.eyes(head, e.th, food); e.step(b.step(eye, e.a, e.h));
    for (let i = 0; i < food.length; i++) if (Math.hypot(food[i][0] - head[0], food[i][1] - head[1]) < 1.5) { eaten++; food[i] = queue.length ? queue.shift() : [1e3, 1e3]; }
    const d = Math.hypot(e.pos[0] - r.ticks[t].pos[0], e.pos[1] - r.ticks[t].pos[1]); eCL = Math.max(eCL, d); if (firstOff === null && d > 0.01) firstOff = t; }
  console.log(`${f}: bug ${r.bug}, ${r.ns} segments, ${T} ticks`);
  console.log(`  brain alone: max |leg command diff| ${eAct.toExponential(2)} (commands up to ${mAct.toFixed(2)}), steer ${eS.toExponential(2)}, clock ${eC.toExponential(2)}`);
  console.log(`  body alone:  max pose diff ${eP.toExponential(2)} m / rad`);
  console.log(`  closed loop: ate ${eaten} (Python ${r.eaten}); max position diff ${eCL.toExponential(2)} m; first > 1 cm at tick ${firstOff === null ? 'never' : firstOff}`);
}
