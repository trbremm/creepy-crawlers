/** Run the compiled controller in the planar twin. See volumes/robots/README.md. */
import {readFileSync} from 'node:fs';
import {loadLive} from '../volumes/robot_live.mjs';

const [change=24, period=12, stop=39, here=57, offset=0] = process.argv.slice(2,7).map(Number);
if (![change,stop,here].every(t => Number.isInteger(t) && t >= 0 && t <= 400) ||
    ![8,12,16].includes(period) || here <= stop || !Number.isInteger(offset) || offset<0 || offset>=8)
  throw Error('Expected ticks 0..400, period 8/12/16, stop before here, offset 0..7');
const path = process.argv[7] ?? new URL('../volumes/robots/listening.compiled.json', import.meta.url);
const step = loadLive(JSON.parse(readFileSync(path)));
const twin = FrankenParts.createTwin({start:[.32,.825]});
const phrases = new Map([[stop,[0,250,500,1700]], [here,[0,250,500,750]]]);
for (let t=0; t<=Math.max(change,here)+4*period; t++) {
  const beat = t < change ? t%8 === offset : (t-change)%period === 0;
  const {drive_mps:v, trace} = step({
    x_m:twin.observe().position[0], beat, knocks:phrases.get(t)
  });
  const {pulse={},ear={}} = trace;
  const cmd = {speed:Math.abs(v),heading:v < 0 ? Math.PI : 0};
  for (let j=0; j<40; j++) twin.step(cmd);
  if (beat || pulse.tick || ear.word || pulse.edit)
    console.log(t, beat ? 'flash' : '     ', ear.word ?? '', pulse.edit ?
      'fold '+pulse.edit.from+' -> '+pulse.cells+' carrying '+pulse.packet.id+'('+pulse.packet.v+')' : '',
      pulse.tick ? (v ? 'push '+v : 'parked') : '', 'x='+twin.observe().position[0].toFixed(3));
}
