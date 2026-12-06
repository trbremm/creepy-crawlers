import loadMujoco from '@mujoco/mujoco'; import fs from 'fs'; import { makeCell, senses, TICK } from './tctl.mjs';
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('ref.json'));
for (const n of ['8', '16']) {
  const X = R.runs[n], N = +n, m = mj.MjModel.from_xml_string(X.xml), d = new mj.MjData(m);
  const bid = Array.from({ length: N }, (_, k) => mj.mj_name2id(m, 1, 's' + k)), gid = Array.from({ length: N }, (_, k) => mj.mj_name2id(m, 5, 'g' + k));
  for (let k = 0; k < N; k++) { d.qpos[k] = X.q0[k]; d.qvel[k] = X.v0[k]; } mj.mj_forward(m, d);
  const cell = makeCell(R.theta, N); let md = 0; const t0 = performance.now();
  for (let t = 0; t < 300; t++) { const tgt = X.targets[Math.min(2, Math.floor(t * 0.02 / 2))], S = senses(mj, m, d, N, bid, gid, tgt, 0), [tq, sk] = cell(S.own, S.nerve, S.loc);
    for (let k = 0; k < N; k++) { d.ctrl[k] = tq[k]; d.ctrl[N + k] = sk[k]; } for (let i = 0; i < TICK; i++) mj.mj_step(m, d);
    const S2 = senses(mj, m, d, N, bid, gid, tgt, 0), tip = S2.P[N]; md = Math.max(md, Math.hypot(tip[0] - X.tips[t][0], tip[1] - X.tips[t][1])); }
  console.log(`${n} segments: max tip difference over 6 s, browser vs Python: ${md.toExponential(1)} m (${(performance.now() - t0).toFixed(0)} ms)`);
}
