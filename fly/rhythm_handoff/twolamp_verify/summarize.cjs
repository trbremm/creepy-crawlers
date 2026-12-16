'use strict';
// node summarize.cjs [results.json] -> per-arm counts, per-reader split, handoff timing
const {rows, worlds} = JSON.parse(require('fs').readFileSync(process.argv[2] || 'results.json', 'utf8'));
const med = a => { const b = a.slice().sort((x, y) => x - y); return b.length ? b[b.length >> 1] : null; };
const arms = [...new Set(rows.map(r => r.arm))];
const lines = [];
for (const arm of arms) {
  const R = rows.filter(r => r.arm === arm), c = e => R.filter(r => r.end === e).length;
  const byReader = [1, 2, 3].map(k => R.filter(r => r.reader === k && r.end === (arm.match(/^(A_alone|mirror_BA)$/) ? 'A' : 'B')).length);
  lines.push(`${arm.padEnd(13)} A ${String(c('A')).padStart(3)}  B ${String(c('B')).padStart(3)}  none ${String(c('none')).padStart(3)}  out ${String(c('out')).padStart(3)}  /${R.length}` +
    `  target-by-reader ${byReader.join('/')}  median ms ${med(R.filter(r => r.end !== 'none' && r.end !== 'out').map(r => r.ms))}` +
    `  median after handoff ${med(R.filter(r => r.after != null && r.end !== 'out').map(r => r.after))}  max drift ${Math.max(...R.map(r => r.drift)).toFixed(3)}`);
}
// paired delay of the reset arm against the plain handoff, same world/reader/body
const key = r => `${r.world}.${r.reader}.${r.body}`;
const plain = new Map(rows.filter(r => r.arm === 'handoff_AB').map(r => [key(r), r]));
const d = rows.filter(r => r.arm === 'reset_AB' && r.end === 'B').map(r => [r, plain.get(key(r))]).filter(([, p]) => p && p.end === 'B').map(([r, p]) => r.ms - p.ms);
lines.push(`reset delay vs plain handoff (paired, both reached B): n ${d.length}, median ${med(d)} ms, min ${Math.min(...d)}, max ${Math.max(...d)}, slower in ${d.filter(x => x > 0).length}`);
const g = rows.filter(r => r.arm === 'grouped_AB');
lines.push(`grouped handoff closest approach to B: median ${med(g.map(r => r.minD[1])).toFixed(3)} m`);
console.log(lines.join('\n'));
