// Batch of identical one-axis rolling twins. No cue, target or field access.
import {createTwin} from '../docs/sphero/twin.mjs';
import {createInterface} from 'node:readline';
import net from 'node:net';
let attempts = 0, bodies;
globalThis.fetch = net.Socket.prototype.connect = () => { attempts++; throw Error('offline'); };
for await (const line of createInterface({input: process.stdin})) {
  const {reset, commands} = JSON.parse(line);
  if (reset) bodies = commands.map(() => createTwin({start:[1, .8], parameters:{observeEvery:20}}));
  const rows = bodies.map((body, i) => {
    const u = commands[i];
    if (!Number.isFinite(u) || Math.abs(u) > .65) throw Error('bad roll');
    const obs = body.interval({speed:Math.abs(u), heading:u < 0 ? Math.PI : 0}, {}, 20);
    return [obs.position[0] - 1, obs.velocity[0]];
  });
  console.log(JSON.stringify({attempts, rows}));
}
