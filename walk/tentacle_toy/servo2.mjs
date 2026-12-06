import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), B = JSON.parse(fs.readFileSync('web/tent.json')), PR = JSON.parse(fs.readFileSync('prof.json')); const n = 8;
const want = (c, k) => k === 0 ? 1.1 * c[0] : 0.9 * c[1];
for (const prof of ['now', 'flat3', 'scaffold5']) { const R = { ...B, xml: { ...B.xml, 8: PR[prof]['8'] } };
 for (const [kp, kdr] of [[0.3, 0.5], [0.5, 1], [1, 1], [1, 3], [3, 3]]) { const S = makeSim(mj, R, n, 'limp', 'follow'); const m = S.m, d = S.d;
  const gear = Array.from({ length: n }, (_, k) => m.actuator_gear[6 * k]), st = Array.from({ length: n }, (_, k) => m.jnt_stiffness[k]);
  let e = 0, c = 0, sat = 0, worst = 0;
  for (const l of [-0.8, 0, 0.8]) for (const cu of [-0.9, -0.4, 0, 0.4, 0.9]) { S.reset(55); const cm = [l, cu]; let ec = 0;
    for (let t = 0; t < 150; t++) { for (let k = 0; k < n; k++) { const tau = d.qfrc_bias[k] + st[k] * d.qpos[k] + gear[k] * (kp * (want(cm, k) - d.qpos[k]) - kdr * kp * d.qvel[k]); const u = Math.max(-1, Math.min(1, tau / gear[k])); if (t >= 100 && Math.abs(u) > 0.99) sat++; d.ctrl[k] = u; }
      for (let i = 0; i < 10; i++) mj.mj_step(m, d); if (t >= 100) { let ee = 0; for (let k = 0; k < n; k++) ee += Math.abs(d.qpos[k] - want(cm, k)); e += ee / n; ec += ee / n; c++; } }
    worst = Math.max(worst, ec / 50); }
  console.log(prof.padEnd(9), 'kp', kp, 'kd', kdr, 'mean err', (e / c).toFixed(3), 'worst shape', worst.toFixed(2), 'saturated while holding', (sat / (15 * 50 * n)).toFixed(2)); S.free(); } }
