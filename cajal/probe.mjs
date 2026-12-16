import {readFileSync} from 'node:fs';
import {tissue} from '../volumes/voice.mjs';

const {organ, channel} = JSON.parse(readFileSync(0, 'utf8'));
function measure(cut) {
  const block = tissue(organ);
  const taps = organ.ports.map(() => ({first: null, peak: 0, sitePeaks: [0, 0]}));
  for (let tick = 1; tick <= 10; tick++) {
    const loads = block.step(tick === 1 ? {message: [channel]} : {}, cut);
    const {x} = block.save();
    taps.forEach((tap, i) => {
      const load = loads[i];
      if (!Number.isFinite(load)) throw Error('nonfinite load');
      if (tap.first === null && Math.abs(load) > 1e-12) tap.first = tick;
      if (Math.abs(load) > Math.abs(tap.peak)) tap.peak = load;
      tap.sitePeaks = tap.sitePeaks.map((v, j) =>
        Math.max(v, Math.abs(x[organ.ports[i][j]])));
    });
  }
  return taps;
}
console.log(JSON.stringify({intact: measure({}), split: measure({split: true})}));
