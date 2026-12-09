// Check the fly toy's Adder class (docs/fly/index.html) on the exported field adders (fly/export_field.py): node fly/field_check.js
const fs = require('fs'), path = require('path'); const D = path.join(__dirname, '..', 'docs', 'fly');
const html = fs.readFileSync(path.join(D, 'index.html'), 'utf8');
const grab = (a, b) => { const i = html.indexOf(a); return html.slice(i, html.indexOf(b, i)); };
const win = {}; new Function('window', fs.readFileSync(path.join(D, 'fly_field.js'), 'utf8'))(win);
const AL = JSON.parse(fs.readFileSync(path.join(D, 'fly_parts.js'), 'utf8').replace(/^window.FLY_PARTS=/, '').replace(/;\s*$/, '')).consts.ALPHA;
const Sparse = new Function(grab('class Sparse', 'class Eye') + 'return Sparse;')();
const Adder = new Function('Sparse', 'AL', grab('class Adder', 'class NormEye') + 'return Adder;')(Sparse, AL);
let worst = 0;
for (const [s, byM] of Object.entries(win.FLY_FIELD.seeds)) for (const [m, a] of Object.entries(byM)) {
  const ad = new Adder(a); let e = 0;
  a.check.ins.forEach(([x, y], t) => { const o = ad.step(x, y); e = Math.max(e, Math.abs(o[0] - a.check.outs[t][0]), Math.abs(o[1] - a.check.outs[t][1])); });
  console.log(`field adder seed ${s} density ${m}: max |JS - Python| ${e.toExponential(2)} over ${a.check.ins.length} ticks`); worst = Math.max(worst, e); }
process.exit(worst < 1e-3 ? 0 : 1);
