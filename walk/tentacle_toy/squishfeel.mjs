import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const mj = await loadMujoco(), FD = JSON.parse(fs.readFileSync('./web/feel.json')), src = fs.readFileSync('./feel.js', 'utf8') + '\nreturn makeFeel;';
const SQ = process.argv[2] || 'solref="0.05 1" solimp="0.4 0.9 0.025" solmix="100"', NT = +(process.argv[3] || 100);
const mk = xml => new Function(src)()(mj, { ...FD, xml });
const hard = mk(FD.xml), soft = mk(FD.xml.replace(/<geom name="(g\d+)"/g, `<geom name="$1" ${SQ}`));
let s = 777; const rnd = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
const res = { hard: 0, soft: 0 }; let pen = 0;
for (let i = 0; i < NT; i++) { const p = hard.sample(rnd), pr = hard.press(p, rnd), B = hard.touchNew(); for (let t = 0; t < hard.NT; t++) hard.touchStep(B, pr.skin(t)); const m = hard.touchField(B).m;
  for (const [k, FL] of [['hard', hard], ['soft', soft]]) { const W = FL.world(p); const G = { field: m, on: 0 }; while (!W.tick(G)) { if (k === 'soft') for (let c = 0; c < W.d.ncon; c++) { const cc = W.d.contact.get(c); pen = Math.max(pen, -cc.dist); if (cc.delete) cc.delete(); } } res[k] += W.verdict().held; W.free(); } }
console.log(SQ, `held of ${NT}: hard ${res.hard}, soft ${res.soft}; deepest soft contact ${(pen * 100).toFixed(1)} cm`);
