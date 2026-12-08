// Parity check of the scanning antenna board (libbug.js ScanAntenna) against Python (library/export_libbug.py --scan):
// the board alone, fed the recorded seek steer and feeler arrows tick by tick.   node scan_test.js
const fs = require('fs'); globalThis.VBUG = require('./vbug.js'); VBUG.load(JSON.parse(fs.readFileSync('vbug_parts.json'))); globalThis.SEEBUG = require('./seebug.js'); SEEBUG.load(JSON.parse(fs.readFileSync('seebug_parts.json')));
const L = require('./libbug.js'); L.load(JSON.parse(fs.readFileSync('libbug_parts.json')));
for (const k of [1, 2, 3]) {
  const r = JSON.parse(fs.readFileSync(`../../library/results/js_ref_scan_s${k}.json`)), a = new L.ScanAntenna(`scan_s${k}`); let e = 0, sameSign = 0, n = 0;
  for (const t of r.ticks) { const o = a.step(t.s, t.ar); e = Math.max(e, Math.abs(o - t.out)); if (Math.abs(t.out) > 0.05) { n++; if (Math.sign(o) === Math.sign(t.out)) sameSign++; } }
  console.log(`scan_s${k}: ${r.ticks.length} ticks, max |JS - Python| ${e.toExponential(2)}, same sign ${sameSign}/${n}`);
}
