// Floor sharing: do the two balls voice on the same ticks more or less than if each spread its voice evenly?
// ratio = mean_t(yin_t * yang_t) / (mean_t yin_t * mean_t yang_t); < 1 = they take turns, 1 = indifferent.
import { readFileSync } from 'node:fs';
const med = a => { const b = [...a].sort((x, y) => x - y), n = b.length; return n % 2 ? b[(n - 1) / 2] : (b[n / 2 - 1] + b[n / 2]) / 2; };
for (const file of process.argv.slice(2)) {
  const d = JSON.parse(readFileSync(file));
  for (const ch in d.res) {
    const ratios = d.res[ch].map(r => { const y = r.live.yinVoicedByTick, g = r.live.yangVoicedByTick, T = y.length, m = a => a.reduce((s, x) => s + x, 0) / T;
      return m(y.map((v, i) => v * g[i])) / (m(y) * m(g) || 1); });
    const sil = d.res[ch].map(r => 1 - (r.live.yinVoicedByTick.concat(r.live.yangVoicedByTick).reduce((s, x) => s + x, 0) / (2 * r.live.yinVoicedByTick.length)));
    console.log(file.split('/').pop().padEnd(34), ch.padEnd(6), 'floor-sharing ratio median', med(ratios).toFixed(2), 'min', Math.min(...ratios).toFixed(2), '| silence share median', med(sil).toFixed(2));
  }
}
