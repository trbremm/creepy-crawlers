// node docs/memory/check.js: the JS rings against Python's reference runs (memory/export_js.py -> docs/memory/ref.json)
const fs = require('fs'), path = require('path'); const M = require('./engine.js');
const P = JSON.parse(fs.readFileSync(path.join(__dirname, 'parts.json'))), ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'ref.json'))); M.load(P.consts);
for (const k of ['bit', 'clock']) { const r = ref.relay[k], R = new M.RelayRing(P.parts[r.part], r.n); let worst = 0;
  r.x.forEach((row, t) => { const o = R.step(k === 'clock', t < r.write_ticks ? r.write : null); row.forEach((v, i) => { worst = Math.max(worst, Math.abs(v - o[i])); }); });
  console.log(`relay ring ${k}: ${r.x.length} ticks, worst |JS - Python| ${worst.toExponential(2)}`); }
{ const r = ref.bit, B = new M.BitRing(P.parts[r.part], r.n); let worst = 0;
  r.x.forEach((row, t) => { const o = B.step(r.c[t]); row.forEach((v, i) => { worst = Math.max(worst, Math.abs(v - o[i])); }); });
  console.log(`bit ring (${r.part}, n ${r.n}): ${r.x.length} ticks, worst |JS - Python| ${worst.toExponential(2)}`); }
