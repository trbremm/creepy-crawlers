// Ideal listener for frozen codebooks: how well can the partner's cue be read from what arrives,
// given the speakers' learned voice policies, under relay or air physics, when the listener does
// NOT use its own voice (as the organ without an efference copy) or DOES (as with the copy)?
// node chatter/decode.mjs results.json [channel-of-origin ...]
import { K, T, V, SIL, phasor, mulberry32, setVoices, setTicks } from '../docs/chatter/chatter.mjs';
import { readFileSync } from 'node:fs';
const file = process.argv[2], only = process.argv.slice(3);
const d = JSON.parse(readFileSync(file)); setVoices(d.phases ?? 8); setTicks(d.ticks ?? 2);
const sigma = 0.15;
function policy(wv) { // p[cue][t][v]
  const p = [];
  for (let c = 0; c < K; c++) { p.push([]); for (let t = 0; t < T; t++) {
    const l = wv.slice((c * T + t) * V, (c * T + t + 1) * V), m = Math.max(...l), e = l.map(x => Math.exp(x - m)), s = e.reduce((a, b) => a + b, 0);
    p[c].push(e.map(x => x / s)); } }
  return p;
}
function gauss(rng) { let u = 0; while (u === 0) u = rng(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * rng()); }
function pick(p, rng) { let r = rng(), c = 0; for (let i = 0; i < p.length; i++) { c += p[i]; if (r < c) return i; } return p.length - 1; }
const lik = (z, mu) => Math.exp(-((z[0] - mu[0]) ** 2 + (z[1] - mu[1]) ** 2) / (2 * sigma * sigma));
// accuracy of reading partner's cue; listener with own policy pOwn, partner pPart
function accuracy(pOwn, pPart, physics, knowsOwn, n = 4000, seed = 1) {
  const rng = mulberry32(seed); let ok = 0;
  for (let i = 0; i < n; i++) {
    const cOwn = Math.floor(rng() * K), cPart = Math.floor(rng() * K);
    const z = [], own = [];
    for (let t = 0; t < T; t++) {
      const a = pick(pOwn[cOwn][t], rng), b = pick(pPart[cPart][t], rng); own.push(a);
      const pa = phasor(a), pb = phasor(b);
      const mu = physics === 'relay' ? pb : [pa[0] + pb[0], pa[1] + pb[1]];
      z.push([mu[0] + sigma * gauss(rng), mu[1] + sigma * gauss(rng)]);
    }
    let best = -1, bp = -1;
    for (let cp = 0; cp < K; cp++) {
      let post = 1;
      for (let t = 0; t < T; t++) {
        let s = 0;
        for (let b = 0; b < V; b++) {
          const pb = pPart[cp][t][b]; if (pb < 1e-6) continue; const fb = phasor(b);
          if (physics === 'relay') { s += pb * lik(z[t], fb); continue; }
          if (knowsOwn) { const fa = phasor(own[t]); s += pb * lik(z[t], [fa[0] + fb[0], fa[1] + fb[1]]); continue; }
          for (let co = 0; co < K; co++) for (let a = 0; a < V; a++) { const pa = pOwn[co][t][a] / K; if (pa < 1e-6) continue; const fa = phasor(a); s += pb * pa * lik(z[t], [fa[0] + fb[0], fa[1] + fb[1]]); }
        }
        post *= s;
      }
      if (post > bp) { bp = post; best = cp; }
    }
    if (best === cPart) ok++;
  }
  return ok / n;
}
const out = {};
for (const ch of Object.keys(d.res)) {
  if (only.length && !only.includes(ch)) continue;
  out[ch] = [];
  for (const r of d.res[ch]) {
    const py = policy(r.wvYin), pg = policy(r.wvYang);
    const row = { seed: r.seed,
      airBlindYin: accuracy(py, pg, 'air', false), airBlindYang: accuracy(pg, py, 'air', false),
      airCopyYin: accuracy(py, pg, 'air', true), airCopyYang: accuracy(pg, py, 'air', true),
      relayYin: accuracy(py, pg, 'relay', false), relayYang: accuracy(pg, py, 'relay', false),
      organYin: r.live.fedYin, organYang: r.live.fedYang };
    out[ch].push(row);
    console.log(ch, r.seed, Object.entries(row).slice(1).map(([k, v]) => k + ' ' + v.toFixed(2)).join('  '));
  }
}
const mean = a => a.reduce((x, y) => x + y, 0) / a.length;
for (const ch in out) {
  const R = out[ch], k = ['airBlind', 'airCopy', 'relay', 'organ'];
  console.log('MEAN', ch, k.map(x => x + ' ' + mean(R.flatMap(r => [r[x + 'Yin'], r[x + 'Yang']])).toFixed(3) + ' (min ' + Math.min(...R.flatMap(r => [r[x + 'Yin'], r[x + 'Yang']])).toFixed(2) + ')').join('  '));
}
