// Reviewer 2026-12-06 (owner: "Maybe the rigid collisions are too much of an issue"): the four-arm game with other contact settings; no brain is changed.
//   SOFT=<base|soft|softonly|cushion|fric|roll|sticky|drag|softskin> TOUCH=<reflex|wrap> node multi/softrun.mjs both <games> [seed]
//   variants: both | reflect | anchor | none (operations on the reach cell) | duo (the old roof + floor mode, for reference)
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const VAR = process.argv[2] || 'both', G = +(process.argv[3] || 5), SEED = +(process.argv[4] || 1), N = +(process.env.NSEG || 16), SUCK = process.env.SUCK;
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync(new URL('../web/tent.json', import.meta.url))), C = JSON.parse(fs.readFileSync(new URL('./cell.json', import.meta.url)));
const TM = process.env.TOUCH || 'reflex', FD = JSON.parse(fs.readFileSync(new URL('../web/feel.json', import.meta.url))), FL = new Function(fs.readFileSync(new URL('../feel.js', import.meta.url), 'utf8') + '\nreturn makeFeel;')()(mj, FD);
const TS = { n: 0, side: 0, near: 0, exact: 0, noskin: 0 };
// core4.js is used unchanged; two small hooks are spliced into its text here: a patch of the model's XML, and a measure of how deep objects sit in the arm
let SRC = fs.readFileSync(new URL('./core4.js', import.meta.url), 'utf8');
const H1 = 'const m = mj.MjModel.from_xml_string(xml), d = new mj.MjData(m);', H2 = 'if (s1 && b2 >= 0) { ballTouch[b2] = true; segBall[s1[0]][s1[1]] = b2; } if (s2 && b1 >= 0) { ballTouch[b1] = true; segBall[s2[0]][s2[1]] = b1; }';
if (!SRC.includes(H1) || !SRC.includes(H2)) throw new Error('core4.js changed: hooks not found');
SRC = SRC.replace(H1, 'if (opts.xmlPatch) xml = opts.xmlPatch(xml); ' + H1).replace(H2, H2 + ' if ((s1 && b2 >= 0) || (s2 && b1 >= 0)) { const pen = Math.max(0, -c.dist); S.penN = (S.penN || 0) + 1; S.penSum = (S.penSum || 0) + pen; S.penMax = Math.max(S.penMax || 0, pen); }');
const mk = new Function(SRC + '\nreturn makeHoles;')();

const SOFT = process.env.SOFT || 'base';
const armG = (x, f) => x.replace(/<geom name="([ABCD]g\d+)"([^>]*)\/>/g, (m0, nm, rest) => `<geom name="${nm}"${f(rest)}/>`), objG = (x, f) => x.replace(/<geom name="(fg\d+)"([^>]*)\/>/g, (m0, nm, rest) => `<geom name="${nm}"${f(rest)}/>`);
const PATCH = {
  base: x => x,
  soft: x => objG(armG(x, r => r + ' solref="0.08 1" solimp="0.5 0.9 0.02"'), r => r + ' solref="0.08 1" solimp="0.5 0.9 0.02"'),                       // softer, slower contact (default 0.02 s, 0.9-0.95)
  cushion: x => objG(armG(x, r => r + ' margin="0.03" solref="0.08 1" solimp="0.3 0.9 0.03"'), r => r + ' solref="0.08 1" solimp="0.3 0.9 0.03"'),     // a 3 cm soft skin: force starts before the shapes meet
  reachy: x => armG(x, r => r + ' margin="0.03" gap="0.03"'),                                                                                         // suckers act from 3 cm away, no cushion force
  sticky: x => objG(armG(x, r => r.replace('condim="3" friction="1 0.01 0.001"', 'condim="6" friction="3 0.05 0.02"')), r => r.replace('condim="3" friction="1 0.01 0.001"', 'condim="6" friction="3 0.05 0.02"')),   // patch-like friction: resists sliding, twisting and rolling
  fric: x => objG(armG(x, r => r.replace('friction="1 0.01 0.001"', 'friction="3 0.01 0.001"')), r => r.replace('friction="1 0.01 0.001"', 'friction="3 0.01 0.001"')),                    // sliding friction 3, nothing else
  roll: x => objG(armG(x, r => r.replace('condim="3" friction="1 0.01 0.001"', 'condim="6" friction="1 0.05 0.02"')), r => r.replace('condim="3" friction="1 0.01 0.001"', 'condim="6" friction="1 0.05 0.02"')),   // twisting and rolling friction only
  softonly: x => objG(armG(x, r => r + ' solref="0.08 1"'), r => r + ' solref="0.08 1"'),                                                                                  // slower contact only (time constant 0.08 s instead of 0.02 s)
  drag: x => x.replace(/type="free" damping="0.6"/g, 'type="free" damping="3"'),                                                                      // objects stopped sooner by the water
  softskin: x => objG(armG(x, r => r.replace('condim="3" friction="1 0.01 0.001"', 'condim="6" friction="3 0.05 0.02"') + ' margin="0.03" solref="0.08 1" solimp="0.3 0.9 0.03"'), r => r.replace('condim="3" friction="1 0.01 0.001"', 'condim="6" friction="3 0.05 0.02"') + ' solref="0.08 1" solimp="0.3 0.9 0.03"'),
};
const HOLES = [[-0.95, 1.9], [0.95, 1.9], [-0.95, 0.78], [0.95, 0.78]], cell = { p: Float64Array.from(C.p), v: C.v };
let rs = SEED * 2654435761 >>> 0; const rnd = () => { rs = (rs * 1664525 + 1013904223) >>> 0; return rs / 4294967296; };
const PEN = { n: 0, sum: 0, max: 0 }; const tot = { eaten: 0, points: 0, lost: 0, passed: 0, faded: 0, dropped: 0, catches: 0, slipped: 0, slipD: 0 }, per = []; const t0 = performance.now();
for (let g = 0; g < G; g++) {
  const S = VAR === 'duo' ? mk(mj, R, 8, { armSpec: [{ x: 0, z: 2.2, up: false, brain: 'cell', w: 0 }, { x: 0, z: 0.4, up: true, brain: 'cell', w: 0.25 }], water: true, shapes: true, selfCollide: true, policy: 'claim', mouth: [0.75, 1.3], cell })
    : mk(mj, R, N, { armSpec: HOLES.map(h => ({ x: h[0], z: h[1], brain: 'cell' })), water: true, shapes: true, policy: 'claim', mouth: [0, 1.33], cell, ops: { reflect: VAR === 'both' || VAR === 'reflect', anchor: VAR === 'both' || VAR === 'anchor' }, feel: TM === 'reflex' ? null : FL, touch: TM, xmlPatch: PATCH[SOFT] });
  let lastSpawn = -9;
  for (let t = 0; t < 3000; t++) {
    if (S.ball.filter(b => b.on).length < 3 && S.t - lastSpawn > 2) { const side = rnd() < 0.5 ? -1 : 1, KS = S.kinds, Wt = KS.reduce((a, k) => a + k.w, 0); let u = rnd() * Wt, kd = KS[0]; for (const k of KS) { if (u < k.w) { kd = k; break; } u -= k.w; } S.dropBall(side * 1.95, 0.7 + rnd() * 1.3, -side * 0.3, kd.k, rnd() * 6.28); lastSpawn = S.t; }
    S.step();
  }
  for (const k of ['eaten', 'points', 'lost', 'passed', 'faded', 'dropped', 'slipped', 'slipD']) tot[k] += S[k] || 0; PEN.n += S.penN || 0; PEN.sum += S.penSum || 0; PEN.max = Math.max(PEN.max, S.penMax || 0); tot.catches += S.arms.reduce((a, A) => a + A.catches, 0); per.push(S.points - 2 * S.lost); if (S.touchStat) for (const k in TS) TS[k] += S.touchStat[k]; S.free();
}
const f = k => (tot[k] / G).toFixed(1);
if (TS.n) console.log(`touch cells at ${TS.n} catches: side right ${(100 * TS.side / Math.max(1, TS.n - TS.noskin)).toFixed(0)}%, segment within one ${(100 * TS.near / Math.max(1, TS.n - TS.noskin)).toFixed(0)}%, exact ${(100 * TS.exact / Math.max(1, TS.n - TS.noskin)).toFixed(0)}%, no skin reading ${TS.noskin}`);
console.log(`${SOFT} ${VAR} ${TM} (${G} games of 60 s, seed ${SEED}): eaten ${f('eaten')} (${f('points')} pts), knocked away ${f('lost')}, drifted past ${f('passed')}, left alone ${f('faded')}, let go ${f('dropped')}, catches ${f('catches')}, slipped off ${f('slipped')} (mean ${(tot.slipD / Math.max(1, tot.slipped)).toFixed(2)} m from the mouth) | sink mean ${(1000 * PEN.sum / Math.max(1, PEN.n)).toFixed(1)} mm, max ${(1000 * PEN.max).toFixed(0)} mm | score per game ${per.join(', ')} | ${((performance.now() - t0) / 1000).toFixed(0)} s`);
