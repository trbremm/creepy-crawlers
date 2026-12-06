import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('/tmp/tf/run/ref16.json')), Wt = JSON.parse(fs.readFileSync('/tmp/tf/run/feel_weights.json'));
const makeFeel = new Function(fs.readFileSync('./feel.js', 'utf8') + '\nreturn makeFeel;')(); const FL = makeFeel(mj, { xml: R.xml, bend: Wt.bend, touch: Wt.touch });
let s = 12345; const rnd = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const run = (p, mode) => { let G = null; if (mode === 'guess') { const pr = FL.press(p, rnd), B = FL.touchNew(); for (let t = 0; t < FL.NT; t++) FL.touchStep(B, pr.skin(t)); G = FL.touchRead(B, false); } else if (mode === 'true') G = p;
  const W = FL.world(p); while (!W.tick(G)); const v = W.verdict(); W.free(); return { v, G }; };
const T = R.touches, t0 = performance.now(); let hg = 0, ht = 0, hn = 0, side = 0, seg = 0, same = 0, by = [[0, 0], [0, 0], [0, 0]];
for (let i = 0; i < T.length; i++) { const a = run(T[i], 'guess'); hg += a.v.held; side += a.G.side === T[i].side; seg += a.G.seg === T[i].seg; same += a.v.held === R.held_guess[i]; by[T[i].shape][0] += a.v.held; by[T[i].shape][1]++;
  ht += run(T[i], 'true').v.held; if (i < 100) hn += run(T[i], 'none').v.held; }
console.log(`JS on the 300 test touches: held with its own guess ${(hg / 3).toFixed(1)}% (Python 81.3), told the truth ${(ht / 3).toFixed(1)}% (Python 88.0), no touch sense ${hn}% of 100 (Python 0)`);
console.log(`guess: side right ${(side / 3).toFixed(1)}%, segment right ${(seg / 3).toFixed(1)}% (Python 100, 80.3); same verdict as Python on ${same} of 300; round / square / long held ${by.map(b => (100 * b[0] / b[1]).toFixed(0)).join(' / ')}%; ${((performance.now() - t0) / 1000).toFixed(0)} s`);
