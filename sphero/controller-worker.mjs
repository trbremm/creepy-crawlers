/** Run one fresh twin controller on timestamped observations from the host. */
import { createInterface } from 'node:readline';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

// Keep stdout for replies, including when a controller prints diagnostics.
console.log = console.error;
console.info = console.error;
console.debug = console.error;
const { createController } = await import(pathToFileURL(resolve(process.argv[2])).href);
const controller = createController();
const keys = process.argv[3] === 'deploy' ? ['left', 'right'] : ['speed', 'heading'];
process.stdout.write('{"ready":true}\n');

for await (const line of createInterface({ input: process.stdin, crlfDelay: Infinity })) {
  const { sample, frame } = JSON.parse(line);
  const command = await controller(sample, frame);
  if (!keys.every(key => Number.isFinite(command?.[key]))) {
    throw new TypeError('Expected finite ' + keys.join(' and '));
  }
  const reply = Object.fromEntries(keys.map(k => [k, command[k]]));
  // The host logs requested values but applies only the two motor channels.
  if (['deploy','value'].includes(process.argv[3]) && controller.traceMind === true) reply.mind = command.mind;
  process.stdout.write(JSON.stringify(reply) + '\n');
}
