import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json'));
const [n, root, vmax, hang] = [+process.argv[2], process.argv[3], +(process.argv[4] || 0.6), +(process.argv[5] || 0.9)];
const S = makeSim(mj, R, n, 'hand', 'hunt', 'musc24', { root, vmax, hang }); S.twoMouths = false; S.MOUTHS = [[0.75, 1.45], [-0.75, 1.45]]; S.MOUTH = S.MOUTHS[0];
S.kick(1); S.dropBall(-0.6, 1.2); let ph = -1, t0 = 0, minD = 9;
for (let t = 0; t < 1500; t++) { S.step();
  if (S.held >= 0) { const b = S.ball[S.held]; minD = Math.min(minD, Math.hypot(b.x - 0.75, b.z - 1.45)); }
  if (S.held >= 0 && ph < 0) { t0 = t; minD = 9; console.log('catch', t, 'piv', S.piv.map(v => v.toFixed(2)).join(','), 'ball', S.ball[S.held].x.toFixed(2), S.ball[S.held].z.toFixed(2)); }
  if (S.held < 0 && ph >= 0) console.log(S.stage === 'eat' ? 'EAT' : 'drop', t, 'after', t - t0, 'closest to mouth', minD.toFixed(2), 'piv', S.piv.map(v => v.toFixed(2)).join(','), 'tgt', S.tgt.map(v => v.toFixed(2)).join(','));
  ph = S.held; if (!S.ball.some(b => b.on)) S.dropBall(-0.6 + Math.random() * 1.2, 1.2); }
console.log('eaten', S.eaten);
