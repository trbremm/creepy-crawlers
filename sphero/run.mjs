/** Headless entry point for the same twin used on the project site. */
import { readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { parseArgs } from 'node:util';
import { makeBumpTrial, record, TARGET_MODES } from '../docs/sphero/twin.mjs';

const { values } = parseArgs({ options: {
  mode: { type: 'string', default: 'all' },
  speed: { type: 'string', default: '0.62' },
  seed: { type: 'string', default: '11' },
  seconds: { type: 'string', default: '4' },
  parameters: { type: 'string' },
  controller: { type: 'string' },
  out: { type: 'string' },
} });
const parameters = values.parameters ? JSON.parse(await readFile(values.parameters, 'utf8')) : {};
const controllerModule = values.controller && await import(pathToFileURL(resolve(values.controller)));
const modes = values.mode === 'all' ? Object.keys(TARGET_MODES) : [values.mode];
const results = modes.map(mode => {
  const trial = makeBumpTrial({ mode, speed: Number(values.speed), seed: Number(values.seed), parameters });
  const control = controllerModule ? controllerModule.createController() : undefined;
  return record(trial, control, Number(values.seconds));
});
const data = { format: 1, results };
if (values.out) {
  await writeFile(values.out, JSON.stringify(data) + '\n', { flag: 'wx' });
  console.error(values.out);
}
console.log(JSON.stringify(results.map(r => ({
  mode: r.mode, samples: r.telemetry.length,
  firstTargetImpact: r.truth.impacts.find(event => event.kind === 'target') ?? null,
})), null, 2));
