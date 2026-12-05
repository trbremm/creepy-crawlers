// Blend vs switch across world designs (owner chose "4", LOG 2026-12-05): is "blending beats switching" a law or a quirk of one arena?
//   node walk/web/lab_sweep.js docs/lab/index.html  -> walk/results/lab_sweep.json (+ summary on stdout)
// 27 designs (stones 8/14/24 x spider speed 3.0/3.6/4.2 m/s x food seeds 2/3/5) x 4 unit sets x {switch, blend}, 30 days each (seeds 2000-2029,
// the same days for every build). Points = food + mate visits - 2 x caught.
const fs = require('fs'), path = require('path');
const html = fs.readFileSync(process.argv[2], 'utf8'); const js = html.split('<script>')[1].split('// ---------- UI')[0];
eval(js + `
const DAYS = Array.from({length: 30}, (_, i) => 2000 + i);
function runDays(b) { const t = {p: 0, food: 0, mates: 0, caught: 0}, per = [];
  for (const d of DAYS) { const w = newWorld(d); while (w.t < 60) step(w, b); per.push(points(w)); t.p += points(w); t.food += w.eaten; t.mates += w.mates; t.caught += w.caught; }
  for (const k in t) t[k] /= DAYS.length; t.per = per; return t; }
const SETS = {four: ['flee', 'avoid', 'listen', 'seek'], fas: ['flee', 'avoid', 'seek'], fs: ['flee', 'seek'], as: ['avoid', 'seek']};
const out = []; const t0 = Date.now();
for (const stones of [8, 14, 24]) for (const spiderV of [3.0, 3.6, 4.2]) for (const food of [2, 3, 5]) {
  CFG.stones = stones; CFG.spiderV = spiderV; CFG.food = food;
  const row = {stones, spiderV, food};
  for (const [nm, us] of Object.entries(SETS)) for (const op of ['switch', 'blend']) row[nm + '_' + op] = runDays({op, lines: us.map(u => ({u, s: 1}))});
  out.push(row);
}
fs.writeFileSync(path.join(path.dirname(process.argv[2]), '..', '..', 'walk', 'results', 'lab_sweep.json'), JSON.stringify(out));
console.log('designs', out.length, 'seconds', ((Date.now() - t0) / 1000).toFixed(0));
const sem = a => { const m = a.reduce((x, y) => x + y, 0) / a.length; return Math.sqrt(a.reduce((x, y) => x + (y - m) ** 2, 0) / (a.length - 1) / a.length); };
for (const nm of Object.keys(SETS)) {
  let wins = 0, diffs = [], sig = 0;
  for (const r of out) { const a = r[nm + '_blend'], b = r[nm + '_switch'], d = a.per.map((x, i) => x - b.per[i]), md = d.reduce((x, y) => x + y, 0) / d.length; diffs.push(md); if (md > 0) wins++; if (Math.abs(md) > 2 * sem(d)) sig++; }
  console.log(nm.padEnd(5), 'blend better in', wins, 'of', out.length, 'designs; mean blend - switch', (diffs.reduce((x, y) => x + y, 0) / diffs.length).toFixed(2), 'points; |diff| > 2 SEM (paired days) in', sig);
}
for (const st of [8, 14, 24]) { const rs = out.filter(r => r.stones === st); console.log('four, stones', st, 'mean blend - switch', (rs.reduce((x, r) => x + r.four_blend.p - r.four_switch.p, 0) / rs.length).toFixed(2)); }
for (const v of [3.0, 3.6, 4.2]) { const rs = out.filter(r => r.spiderV === v); console.log('four, spider', v, 'mean blend - switch', (rs.reduce((x, r) => x + r.four_blend.p - r.four_switch.p, 0) / rs.length).toFixed(2), ' caught switch/blend', (rs.reduce((x, r) => x + r.four_switch.caught, 0) / rs.length).toFixed(2), '/', (rs.reduce((x, r) => x + r.four_blend.caught, 0) / rs.length).toFixed(2)); }
`);
