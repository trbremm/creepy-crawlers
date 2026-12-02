const fs = require('fs'), { Brain, run } = require('./world.js');
const order = ['full', 'no_food', 'no_danger', 'no_ant', 'no_hunger', 'no_fear', 'no_mem', 'food_only', 'vib_raw', 'vib_sum', 'vib_raw_speed', 'full_speed'];
const R = {}; for (const f of fs.readdirSync('res')) { const d = JSON.parse(fs.readFileSync('res/' + f)); (R[d.name] = R[d.name] || []).push(d); }
const f2 = x => x.toFixed(1), pc = x => Math.round(x * 100) + '%';
console.log('variant | params | food/min rich (seeds) | caught | food/min sparse | caught | touch | memory off at test | no predator');
for (const k of order) { const L = (R[k] || []).sort((a, b) => a.seed - b.seed); if (!L.length) continue;
  const m = (f, g) => L.map(d => g(f(d))).join(' / ');
  console.log(`${k} | ${L[0].n} | ${m(d => d.rich.fpm, f2)} | ${m(d => d.rich.caught, pc)} | ${m(d => d.sparse.fpm, f2)} | ${m(d => d.sparse.caught, pc)} | ${m(d => d.rich.touch, pc)} | ${m(d => d.memoff.fpm, f2)} | ${m(d => d.nopred.fpm, f2)}`); }
console.log('\nhunger clamp (food/min, caught): h=0 vs h=1');
for (const k of order) for (const d of (R[k] || [])) if (d.h0) console.log(k, d.seed, f2(d.h0.fpm), pc(d.h0.caught), '|', f2(d.h1.fpm), pc(d.h1.caught), '| normal', f2(d.rich.fpm), pc(d.rich.caught));
console.log('\nfear clamped to 0 (caught): normal -> clamp0');
for (const k of order) for (const d of (R[k] || [])) if (d.f0) console.log(k, d.seed, pc(d.rich.caught), '->', pc(d.f0.caught), ' food', f2(d.rich.fpm), '->', f2(d.f0.fpm));
console.log('\nown-step noise off (vibration variants): food/min, caught');
for (const k of order) for (const d of (R[k] || [])) if (d.selfoff) console.log(k, d.seed, f2(d.rich.fpm), pc(d.rich.caught), '->', f2(d.selfoff.fpm), pc(d.selfoff.caught));
// behaviour probes on recorded runs: speed vs fear, turning vs hunger
console.log('\nbehaviour (20 worlds x 60 s, rich): mean speed factor when fear>0.3 vs fear<0.05; time with predator chasing');
for (const k of ['vib_raw_speed', 'full_speed']) for (const d of (R[k] || [])) { const b = new Brain(d.cfg); let a = [0, 0], n = [0, 0], ch = 0, tot = 0;
  for (let s = 0; s < 20; s++) for (const q of run(b, d.theta, 950000 + s, { secs: 60, nfood: 30, record: true }).trace) { tot++; if (q[7]) ch++; if (q[6] > 0.3) { a[0] += q[4]; n[0]++; } else if (q[6] < 0.05) { a[1] += q[4]; n[1]++; } }
  console.log(k, d.seed, 'speed scared', n[0] ? (a[0] / n[0]).toFixed(2) : '-', '(' + pc(n[0] / tot) + ' of time)', ' calm', (a[1] / n[1]).toFixed(2), ' chased', pc(ch / tot)); }
console.log('\nturning: mean |command| by hunger (full and no_fear), and distance travelled per minute');
for (const k of ['full', 'no_fear', 'no_danger']) for (const d of (R[k] || [])) { const b = new Brain(d.cfg); let lo = [0, 0], hi = [0, 0];
  for (let s = 0; s < 20; s++) for (const q of run(b, d.theta, 950000 + s, { secs: 60, nfood: 14, record: true }).trace) { const g = q[5] < 0.3 ? lo : q[5] > 0.7 ? hi : null; if (g) { g[0] += Math.abs(q[3]); g[1]++; } }
  console.log(k, d.seed, '|turn| fed', (lo[0] / lo[1]).toFixed(2), ' hungry', (hi[0] / hi[1]).toFixed(2)); }
