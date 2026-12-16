// The kraken's first test: one design, cut one path at a time, a mirrored body, the old water, a restart.
//   node kraken/experiment.cjs                 -> kraken/results/<OUT>.json   (env WORLDS=10, OUT=first)
//   SHARD=i/n runs every n-th arm into results/<OUT>.shard<i>.json; MERGE=n joins them (kraken/run.sh does both)
// Predictions: log/2026-12-16/2217-prediction-the-kraken-eight-arms-and-a-jet-in.md
const fs = require('fs'), path = require('path'), L = require('./lab.cjs');
const WORLDS = +(process.env.WORLDS || 10), OUT = process.env.OUT || 'first', MIXES = [1, 2, 3];
const DIR = process.env.OUTDIR || path.join(__dirname, 'results');
const TEST = Array.from({ length: WORLDS }, (_, i) => 5000 + i);
const plainBelief = {};                                    // what the plain body's own trial read, per mix (for the typed control)
const ARMS = {
  full: {},
  mirrored_trial: { axis: 'mirrored' },
  mirrored_typed: { axis: 'mirrored', typed: true },
  statocyst_cut: { cut: { statocyst: true } },
  eye_cut: { cut: { eye: true } },
  coil: { fetch: 'coil' },
  cord_cut: { cut: { cord: true } },
  reflex_cut: { cut: { reflex: true } },
  clock_cut: { cut: { clock: true } },
  drag_only: { inertia: false },
  restart: { restart: true },
};
function run(name, a, mix, w) {
  const fetch0 = L.genome.grip.fetch; if (a.fetch) L.genome.grip.fetch = a.fetch;
  let belief = null;
  if (a.typed) belief = plainBelief[mix];
  if (a.restart) { const [b0, br0] = L.make({ mix }); L.K.day(b0, br0, 9000 + w); belief = br0.memory().belief; }   // a life lived elsewhere, saved
  const [b, br] = L.make({ mix, axis: a.axis || 'plain', inertia: a.inertia !== false, cut: a.cut || {}, belief: belief ? JSON.parse(JSON.stringify(belief)) : null });
  const r = L.K.day(b, br, w); L.genome.grip.fetch = fetch0;
  return { mix, world: w, eaten: r.eaten, grabs: r.grabs, darts: r.darts, energy: +r.energy.toFixed(4), minEnergy: +r.minEnergy.toFixed(4), dist: +r.dist.toFixed(2), firstMeal: r.firstMeal, belief: r.belief };
}
// the plain body's trial reading per mix (one newborn, nothing seen: the trial is the first 64 ticks of any life)
for (const mix of MIXES) { const [b, br] = L.make({ mix }); L.K.day(b, br, 1, { secs: 2 }); plainBelief[mix] = br.memory().belief; }
const [SH, NSH] = (process.env.SHARD || '0/1').split('/').map(Number), names = Object.keys(ARMS), res = {}, t0 = Date.now();
if (process.env.MERGE) { for (let i = 0; i < +process.env.MERGE; i++) Object.assign(res, JSON.parse(fs.readFileSync(path.join(DIR, `${OUT}.shard${i}.json`))).arms); }
else names.forEach((n, k) => { if (k % NSH !== SH) return; res[n] = []; for (const mix of MIXES) for (const w of TEST) res[n].push(run(n, ARMS[n], mix, w));
  console.error(`${n} done [${((Date.now() - t0) / 1000).toFixed(0)}s]`); });
if (NSH > 1 && !process.env.MERGE) { fs.writeFileSync(path.join(DIR, `${OUT}.shard${SH}.json`), JSON.stringify({ arms: res })); process.exit(0); }
const mean = (xs, k) => xs.reduce((s, x) => s + (x[k] || 0), 0) / xs.length, summary = {};
for (const n of names) { const xs = res[n]; if (!xs) continue;
  summary[n] = { eaten: +mean(xs, 'eaten').toFixed(2), by_mix: MIXES.map(m => +mean(xs.filter(x => x.mix === m), 'eaten').toFixed(2)), grabs: +mean(xs, 'grabs').toFixed(2),
    eaten_per_grab: +(xs.reduce((s, x) => s + x.eaten, 0) / Math.max(1, xs.reduce((s, x) => s + x.grabs, 0))).toFixed(3), darts: +mean(xs, 'darts').toFixed(2),
    energy: +mean(xs, 'energy').toFixed(3), dist: +mean(xs, 'dist').toFixed(1), zero_days: xs.filter(x => x.eaten === 0).length,
    trial_signs: xs.reduce((m, x) => { const s = String(x.belief && x.belief.sign); m[s] = (m[s] || 0) + 1; return m; }, {}) };
  console.log(`${n.padEnd(15)} eaten ${summary[n].eaten.toFixed(2)} [${summary[n].by_mix.join(' ')}] grabs ${summary[n].grabs.toFixed(2)} eaten/grab ${summary[n].eaten_per_grab.toFixed(2)} darts ${summary[n].darts.toFixed(1)} energy ${summary[n].energy.toFixed(2)} dist ${summary[n].dist} zero ${summary[n].zero_days}/30 signs ${JSON.stringify(summary[n].trial_signs)}`); }
const loaded = Object.keys(require.cache).filter(f => /[\\/](pandora|agent_shelf)[\\/]/.test(f));
console.log(`modules from pandora/ or agent_shelf/ loaded: ${loaded.length}`);
fs.writeFileSync(path.join(DIR, OUT + '.json'), JSON.stringify({ made_by: 'kraken/experiment.cjs', worlds: TEST, mixes: MIXES, plain_belief: plainBelief,
  genome: 'kraken/genome.json', shrimp: L.K.KC.SHRIMP, hive_modules_loaded: loaded.length, summary, arms: res }, null, 1));
