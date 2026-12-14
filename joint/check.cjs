// The page's brain against the compiled board, and its pond against the Python pond.
//   node joint/check.cjs        (exit 1 on any failure)
// 1. Each organ of docs/joint/joint.js (bearing_s2 ring + steer_s2, frozen) gives the steer the compiled board's
//    organ gives on the same 160 eye frames (joint/results/replay.json, written by python -m joint.build_page).
// 2. The JS translation of a genome equals joint/translate.py's card where it matters (needs, ports).
// 3. Four intents x 4 ponds: who lives agrees with the Python runs of the compiled board (joint/results/life.json).
const L = require('../bodygen/lab.cjs'), path = require('path');
globalThis.WATER = L.WA; globalThis.BodyBrain = require(path.join(L.ROOT, 'docs/bodygen/brain.js'));
const J = require(path.join(L.ROOT, 'docs/joint/joint.js'));
let bad = 0; const say = (ok, m) => { console.log((ok ? 'ok   ' : 'FAIL ') + m); if (!ok) bad++; };
const stock = L.json('autobrain/bodies/fish.body.json'), shape = L.json('bodygen/shapes/fish.shape.json');
const num = { amp: stock.numbers.wave_amp, gain: stock.numbers.steer_gain, vigour: stock.numbers.vigour };

{ const rows = L.json('joint/results/replay.json'), br = new J.OrganBrain(J.card('011110', stock).card, num); let e0 = 0, e1 = 0, es = 0, ev = 0;
  for (const r of rows) { br.step({ eye: r.eye, hunter_eye: r.hunter_eye }); e0 = Math.max(e0, Math.abs(br.so[0] - r.s0)); e1 = Math.max(e1, Math.abs(br.so[1] - r.s1));
    es = Math.max(es, Math.abs(br.s0 - r.s)); ev = Math.max(ev, Math.abs(br.v - r.v)); }
  say(Math.max(e0, e1, es) < 1e-4 && ev === 0, `page organs = compiled board organs on ${rows.length} frames (max steer difference food ${e0.toExponential(1)}, hunter ${e1.toExponential(1)}, sum ${es.toExponential(1)}; vigour ${ev})`); }

{ const py = L.json('joint/out/forager_011110.body.json'), js = J.card('011110', stock).card;
  say(JSON.stringify(py.needs) === JSON.stringify(js.needs) && Object.keys(py.senses).join() === Object.keys(js.senses).join(), 'JS card = Python card for 011110 (needs and sense ports)'); }

{ const py = L.json('joint/results/life.json'), arms = { '01': 'seek food, flee hunter', '00': 'seek both', '10': 'flee food, seek hunter', '11': 'flee both' }; const out = [];
  let agree = 0, n = 0;
  for (const [code, arm] of Object.entries(arms)) { let alive = 0, meals = 0;
    for (let w = 0; w < 4; w++) { const c = J.card(code + '1110', stock).card, body = L.BG.waterBody(L.BG.grow(stock, shape), L.WA), pond = new J.Pond(body, new J.OrganBrain(c, num), 5000 + w);
      for (let t = 0; t < J.POND.SECS / L.WA.WC.DT; t++) pond.step(); alive += pond.alive; meals += pond.meals; }
    const ref = py.filter(r => r.arm === arm), palive = ref.reduce((a, r) => a + r.alive, 0) / ref.length; n++; agree += (alive / 4 > 0.5) === (palive > 0.5);
    out.push(`${arm}: ${alive} of 4 alive, ${meals} meals`); }
  say(agree === n, `who lives agrees with the compiled board's ponds for ${agree} of ${n} intents (${out.join('; ')})`); }
process.exit(bad ? 1 : 0);
