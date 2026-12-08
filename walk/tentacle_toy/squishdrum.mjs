// The drum skin's grab with hard and with squishy arm contacts (the page's squishXml), on the 300 board touches of feel_ref/export_drum.py.
//   node squishdrum.mjs /tmp/drumref [N]
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const dir = process.argv[2] || '/tmp/drumref', NT = +(process.argv[3] || 300), mj = await loadMujoco(), R = JSON.parse(fs.readFileSync(dir + '/drum_ref16.json'));
const FD = JSON.parse(fs.readFileSync('./web/feel.json')), src = fs.readFileSync('./feel.js', 'utf8') + '\nreturn makeFeel;';
const SQ = 'priority="1" solref="0.04 1" solimp="0.5 0.95 0.015"';
const hard = new Function(src)()(mj, FD), soft = new Function(src)()(mj, { ...FD, xml: FD.xml.replace(/<geom name="(g\d+)"/g, `<geom name="$1" ${SQ}`) });
const res = {};
for (const S of [0.025, 0.0125, 0.05]) for (const [k, FL] of [['hard', hard], ['soft', soft]]) { let h = 0;
  for (let i = 0; i < NT; i++) { const p = R.touches[i], d = R.spacings['0.025'].depth[i], zt = (p.seg + p.along) * FL.SL;
    // the skin of spacing S read by this page's geometry on the hanging arm, object at the end of its press (as drumparity.mjs)
    const L = 1.6, rad = z => FD.drum.R0 + (FD.drum.R1 - FD.drum.R0) * Math.min(1, z / L); let lo = 0, hi = 1;
    for (let it = 0; it < 40; it++) { const mid = (lo + hi) / 2; let mn = Infinity; for (let j = 0; j <= 800; j++) { const z = L * j / 800; mn = Math.min(mn, FL.sdf(p.shape, p.size, p.rot, p.side * mid, zt, p.side * (rad(z) + FD.drum.HS), z)); } if (mn > 0) hi = mid; else lo = mid; }
    const xx = p.side * hi - p.side * d, hang = Array.from({ length: FL.N + 1 }, (_, k) => [0, FL.BASEZ - k * FL.SL]);
    const sk = FL.drumSkinOf(hang, (x, z) => FL.sdf(p.shape, p.size, p.rot, xx, zt, x, FL.BASEZ - z), S), f = FL.drumField(sk, S, 1);
    const W = FL.world(p); while (!W.tick({ field: f.seg, on: 0 })); h += W.verdict().held; W.free(); }
  res[`${S * 100} cm ${k}`] = h / NT; console.log(`skin cells every ${S * 100} cm, ${k} contacts: held ${(100 * h / NT).toFixed(1)}% of ${NT}`); }
