import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json')); const n = 8;
const S = makeSim(mj, R, n, 'limp', 'follow'); const m = S.m, d = S.d;
const gear = Array.from({ length: n }, (_, k) => m.actuator_gear[6 * k]), st = Array.from({ length: n }, (_, k) => m.jnt_stiffness[k]);
const want = (c, k) => k === 0 ? 1.1 * c[0] : 0.9 * c[1];
for (const kp of [0, 1, 3, 10]) { let e = 0, c = 0, sat = 0;
  for (const l of [-0.8, 0, 0.8]) for (const cu of [-0.9, -0.4, 0, 0.4, 0.9]) { S.reset(55); const cm = [l, cu];
    for (let t = 0; t < 150; t++) { for (let k = 0; k < n; k++) { const tau = d.qfrc_bias[k] + st[k] * d.qpos[k] + gear[k] * (kp * (want(cm, k) - d.qpos[k]) - 0.3 * kp * d.qvel[k]); const u = Math.max(-1, Math.min(1, tau / gear[k])); if (Math.abs(u) > 0.99) sat++; d.ctrl[k] = u; }
      for (let i = 0; i < 10; i++) mj.mj_step(m, d); if (t >= 100) { let ee = 0; for (let k = 0; k < n; k++) ee += Math.abs(d.qpos[k] - want(cm, k)); e += ee / n; c++; } } }
  console.log('hand joint servo kp', kp, 'mean joint error', (e / c).toFixed(3), 'rad, saturated share', (sat / (15 * 150 * n)).toFixed(2)); }
