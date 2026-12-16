// Replay one life through the toy's copies (docs/frankenbolt/dents/) and through the shipped worker
// (volumes/), and require the same seams, loads and headings at every step.
import {readFileSync} from 'node:fs';
import engine from '../docs/memory/engine.js';
import {grow} from '../docs/frankenbolt/dents/brain.mjs';
import {develop as toy} from '../docs/frankenbolt/dents/seams.mjs';
import {develop as shipped} from '../volumes/seams.mjs';
const board = JSON.parse(readFileSync(new URL('../docs/frankenbolt/dents/board.json', import.meta.url)));
const V = d => [.05 * Math.cos(d * Math.PI / 180), -.05 * Math.sin(d * Math.PI / 180)];
const life = [[20, [0, 0]], [40, V(0)], [200, [0, 0]], [40, V(90)], [100, [0, 0]], [40, V(180)], [60, [0, 0]]];
const birth = {time: null, light: null, bend: board.bonds.map((_, k) => 1e-6 * Math.sin(k * 7.3)),
  activity: Array(board.part.weights.n).fill(0), familiar: board.bonds.map(() => 0)};
const a = grow(toy, engine, board, structuredClone(birth)), b = grow(shipped, engine, board, structuredClone(birth));
let t = 0, steps = 0;
for (const [n, v] of life) for (let i = 0; i < n; i++, t++) {
  const s = {t: t / 10, light: 0, velocity: v, ports: {}};
  const x = a.sense(s), y = b.sense(s);
  const p = JSON.stringify(a.save().seams), q = JSON.stringify(b.save().seams);
  if (x.heading !== y.heading || p !== q) throw Error('toy differs from volumes/seams.mjs at step ' + t);
  steps++;
}
const s = a.save().seams;
console.log(`toy replay exact over ${steps} steps; ${s.sign.filter(x => x < 0).length} seams flipped, ${s.count} flips`);

// The cloud loop (Aster's tissue under Aster): same life at the shipped restoring and at a quiet one.
const {develop: toyCloud} = await import('../docs/frankenbolt/dents/hypercloud.mjs');
const {develop: shippedCloud} = await import('../volumes/hypercloud.mjs');
const cloudBoard = JSON.parse(readFileSync(new URL('../docs/frankenbolt/dents/board_cloud.json', import.meta.url)));
for (const restoring of [cloudBoard.cloud.restoring, .8]) {
  const B = structuredClone(cloudBoard); B.cloud.restoring = restoring;
  const c = grow(toyCloud, engine, B), d = grow(shippedCloud, engine, B);
  let u = 0;
  for (const [n, v] of life) for (let i = 0; i < n; i++, u++) {
    const smp = {t: u / 10, light: 0, velocity: v, ports: {}};
    const x = c.sense(smp), y = d.sense(smp);
    if (x.heading !== y.heading || JSON.stringify(c.save()) !== JSON.stringify(d.save()))
      throw Error(`cloud toy differs from volumes/hypercloud.mjs at step ${u} (restoring ${restoring})`);
  }
  const q = c.save().seams;
  console.log(`cloud toy replay exact over ${u} steps at restoring ${restoring}; ${q.count} flips`);
}
