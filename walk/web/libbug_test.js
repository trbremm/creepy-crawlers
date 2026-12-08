// Check the JS all-library bug (libbug.js) against Python (library/export_libbug.py reference runs). node libbug_test.js
const S = require('./sim.js'), V = require('./vbug.js'); V.load(require('./vbug_parts.json'));
const SB = require('./seebug.js'); SB.load(require('./seebug_parts.json'));
const B = require('./libbug.js'); B.load(require('./libbug_parts.json'));
const fs = require('fs'), REF = __dirname + '/../../library/results/';
for (const f of fs.readdirSync(REF).filter(f => /^js_ref_lib_.*\.json$/.test(f)).sort()) {
  const r = JSON.parse(fs.readFileSync(REF + f)), T = r.ticks.length, ant = r.spec.antenna;
  const who = r.jsspec || r.bug; let b = new B.Brain(who, r.ns, ant), eAct = 0, eS = 0;
  for (const k of r.ticks) { const act = b.step(k.eye, k.a, k.h, k.feel); act.forEach((p, i) => p.forEach((v, j) => eAct = Math.max(eAct, Math.abs(v - k.act[i][j])))); eS = Math.max(eS, Math.abs(b.s0 - k.s0)); }
  let line = '';
  if (!ant) { b = new B.Brain(who, r.ns); const e = new V.VMilli(r.ns); e.reset(r.a0); e.th = r.th0;
    const food = r.food0.map(q => q.slice()), queue = r.new.flatMap(([t, idx, nf]) => nf); let eaten = 0, first = null, eCL = 0;
    for (let t = 0; t < T; t++) { const head = e.head(), eye = b.eyes(head, e.th, food); e.step(b.step(eye, e.a, e.h));
      for (let i = 0; i < food.length; i++) if (Math.hypot(food[i][0] - head[0], food[i][1] - head[1]) < 1.5) { eaten++; food[i] = queue.length ? queue.shift() : [1e3, 1e3]; }
      const d = Math.hypot(e.pos[0] - r.ticks[t].pos[0], e.pos[1] - r.ticks[t].pos[1]); eCL = Math.max(eCL, d); if (first === null && d > 0.01) first = t; }
    line = `  closed loop: ate ${eaten} (Python ${r.eaten}); max position diff ${eCL.toExponential(2)} m; first > 1 cm at tick ${first === null ? 'never' : first}`; }
  console.log(`${f}: library bug ${r.bug}${r.jsspec ? ' (mix)' : ''}${ant ? ' + ' + ant : ''}, ${r.ns} segments, ${T} ticks`);
  console.log(`  brain alone (Python's inputs): max |leg command diff| ${eAct.toExponential(2)}, steer ${eS.toExponential(2)}`); if (line) console.log(line);
}
