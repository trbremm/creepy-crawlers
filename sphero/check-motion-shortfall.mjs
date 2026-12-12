import { writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { record } from '../docs/sphero/twin.mjs';
import { traceMotionShortfall } from '../docs/sphero/shortfall.mjs';
import effort from '../docs/style/effortcell.js';

export function runShortfallBench() {
  const rows = [];
  for (const mode of ['free', 'impact', 'wall']) {
    for (const speed of [0.42, 0.62, 0.81]) {
      for (const seed of [11, 29, 47]) {
        const parameters = {
          width: mode === 'wall' ? 1.15 : 5,
          velocityNoise: 0.012, accelerationNoise: 0.1,
        };
        const target = mode === 'impact'
          ? { position: [1, 0.825], velocity: [0, 0], radius: 0.095, mass: 0.015 }
          : null;
        const trial = { mode, command: { speed, heading: 0 }, options: { parameters, seed, target } };
        const { telemetry, truth, parameters: config } = record(trial);
        const trace = traceMotionShortfall(telemetry, config, new effort.EffortCell(seed === 11 ? 1 : seed === 29 ? 2 : 3));
        const contact = truth.impacts[0]?.t ?? null;
        const onset = contact === null ? null : trace.find(s => s.t >= contact && s.t <= contact + 0.10 && s.impact);
        const sustained = trace.find(s => s.sustained);
        const tail = contact === null ? [] : trace.filter(s => s.t >= contact + 0.4 && s.t <= contact + 0.8);
        rows.push({
          mode, speed, seed, contact, contacts: truth.impacts.length,
          impulseDelay: onset ? onset.t - contact : null,
          impactBeforeContact: trace.some(s => s.impact && (contact === null || s.t < contact)),
          sustainedAt: sustained?.t ?? null,
          shortfallDelay: sustained && contact !== null ? sustained.t - contact : null,
          tailSamples: tail.length,
          tailImpulseSamples: tail.filter(s => s.impact).length,
          tailShortfallSamples: tail.filter(s => s.sustained).length,
          trace,
        });
      }
    }
  }
  return rows;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const rows = runShortfallBench();
  if (process.argv[2]) writeFileSync(process.argv[2], JSON.stringify(rows) + '\n', { flag: 'wx' });
  console.table(rows.map(({ trace, ...row }) => row));
}
