import {createInterface} from 'node:readline';
import net from 'node:net';
import {createTwin} from '../docs/sphero/twin.mjs';

let attempts = 0, twin;
globalThis.fetch = net.Socket.prototype.connect = () => { attempts++; throw Error('offline'); };
for await (const line of createInterface({input:process.stdin})) {
  const request = JSON.parse(line);
  if (request.reset) twin = createTwin(request.reset);
  if (request.command) twin.interval(request.command, {}, 4);
  const {velocity,position,command} = twin.observe();
  console.log(JSON.stringify({velocity,position,command,attempts}));
}
