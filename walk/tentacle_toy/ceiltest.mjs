import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json'));
const S = makeSim(mj, R, 8, 'limp', 'hunt', 'musc24');
const i = S.dropBall(1.2, 2.0, 0); const v = S.m.jnt_dofadr[S.m.body_jntadr[S.m.nbody - 3 + i]];
// throw ball 0 up and ball 1 down
const j = S.dropBall(1.3, 0.8, 0);
for (let t = 0; t < 100; t++) { if (t < 5) { S.d.qvel[S.m.jnt_dofadr[S.m.body_jntadr[S.m.nbody - 3]] + 2] = 3; S.d.qvel[S.m.jnt_dofadr[S.m.body_jntadr[S.m.nbody - 2]] + 2] = -3; } S.step(); }
console.log('up ball z', S.ball[0].z.toFixed(3), '(roof underside 2.26, radius .05 → max 2.21)', 'down ball z', S.ball[1].z.toFixed(3), '(floor 0.4 → min 0.45)', S.ball.map(b => b.on));
