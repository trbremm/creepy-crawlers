// node chatter/summary.mjs file.json ... -> one line per channel
import { readFileSync } from 'node:fs';
const med = a => { const b = [...a].sort((x, y) => x - y), n = b.length; return n % 2 ? b[(n - 1) / 2] : (b[n / 2 - 1] + b[n / 2]) / 2; };
const f2 = x => x.toFixed(2);
for (const file of process.argv.slice(2)) {
  const d = JSON.parse(readFileSync(file));
  console.log(`# ${file}: ${d.phases ?? 8} phases, ${d.ticks ?? 2} ticks, ${d.rounds} rounds, ${d.seeds} seeds, eval ${d.eval}`);
  for (const ch in d.res) {
    const R = d.res[ch];
    const both = R.filter(r => r.live.fedYin >= .95 && r.live.fedYang >= .95).length;
    const lop = R.filter(r => Math.abs(r.live.fedYin - r.live.fedYang) > .15).length;
    const mean = R.map(r => (r.live.fedYin + r.live.fedYang) / 2), worse = R.map(r => Math.min(r.live.fedYin, r.live.fedYang));
    const sp = R.flatMap(r => [r.live.miYinSpeaks, r.live.miYangSpeaks]), he = R.flatMap(r => [r.live.miYinHears, r.live.miYangHears]);
    const cut = R.flatMap(r => [r.cut.fedYin, r.cut.fedYang]), sh = R.flatMap(r => [r.shuffle.fedYin, r.shuffle.fedYang]);
    console.log(`${ch.padEnd(6)} both>=.95 ${both}/${R.length}  lopsided ${lop}/${R.length}  fed median ${f2(med(mean))} (worse ball median ${f2(med(worse))}, min ${f2(Math.min(...worse))})  speaker MI ${f2(med(sp))} bits  listener MI ${f2(med(he))}  cut ${f2(med(cut))}  shuffle ${f2(med(sh))}`);
  }
}
