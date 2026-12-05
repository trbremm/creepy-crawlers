// Mechanism check for the blend vs switch sweep (LOG 2026-12-05): does a blend work when every unit is quiet outside its moment?
// "Quiet flee" = flee whose senses read zero unless the spider is within 13 m (x[5] > 0.35, the switch's own trigger). Default world, 30 days.
//   node walk/web/lab_quiet.js docs/lab/index.html
const fs = require('fs'); const html = fs.readFileSync(process.argv[2], 'utf8'); const js = html.split('<script>')[1].split('// ---------- UI')[0];
eval(js + `
UNITS.fleeQ = Object.assign({}, UNITS.flee, {name: 'quiet flee'}); UNITS.listenQ = Object.assign({}, UNITS.listen, {name: 'quiet listen'}); let HUNGER = 0;   // quiet listen: hears only when not hungry (its switch moment)
const orig = unitCmd; unitCmd = (line, x, st) => { if (line.u === 'fleeQ') return x[5] > 0.35 ? orig({u: 'flee', s: line.s}, x, st) : 0; if (line.u === 'listenQ') return HUNGER < 0.3 && Math.max(x[16], x[17]) > 0.02 ? orig({u: 'listen', s: line.s}, x, st) : 0; return orig(line, x, st); };
const step0 = step; step = (w, b) => { HUNGER = w.hunger; step0(w, b); };
const DAYS = Array.from({length: 30}, (_, i) => 2000 + i);
function runDays(b) { const t = {p: 0, food: 0, mates: 0, caught: 0}; for (const d of DAYS) { const w = newWorld(d); while (w.t < 60) step(w, b); t.p += points(w); t.food += w.eaten; t.mates += w.mates; t.caught += w.caught; }
  for (const k in t) t[k] = +(t[k] / DAYS.length).toFixed(2); return t; }
const B = (op, ...u) => ({op, lines: u.map(k => ({u: k, s: 1}))});
for (const [nm, b] of [['fs switch', B('switch', 'flee', 'seek')], ['fs blend', B('blend', 'flee', 'seek')], ['fs blend, quiet flee', B('blend', 'fleeQ', 'seek')],
  ['fas switch', B('switch', 'flee', 'avoid', 'seek')], ['fas blend', B('blend', 'flee', 'avoid', 'seek')], ['fas blend, quiet flee', B('blend', 'fleeQ', 'avoid', 'seek')],
  ['four switch', B('switch', 'flee', 'avoid', 'listen', 'seek')], ['four blend', B('blend', 'flee', 'avoid', 'listen', 'seek')], ['four blend, quiet flee', B('blend', 'fleeQ', 'avoid', 'listen', 'seek')],
  ['four blend, both quiet', B('blend', 'fleeQ', 'avoid', 'listenQ', 'seek')], ['seek alone', B('switch', 'seek')]]) console.log(nm.padEnd(24), JSON.stringify(runDays(b)));
`);
