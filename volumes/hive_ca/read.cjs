'use strict';

// A deliberately small, rule-agnostic readout for the founder's 12 samples.
// The grower decides what those samples mean; this file only fits a classifier.

function features(row, mode) {
  const x = Array.from({length: 12}, (_, i) => Number(row[i]) || 0);
  const out = [1]; // learned bias
  for (const v of x) out.push(v);
  if (mode >= 1) for (const v of x) out.push(v * v);
  if (mode >= 2) for (let i = 0; i < x.length; i++)
    for (let j = i + 1; j < x.length; j++) out.push(x[i] * x[j]);
  return out;
}

function solve(a, b) {
  const n = b.length;
  for (let k = 0; k < n; k++) {
    let p = k;
    for (let i = k + 1; i < n; i++) if (Math.abs(a[i][k]) > Math.abs(a[p][k])) p = i;
    if (Math.abs(a[p][k]) < 1e-12) return null;
    [a[k], a[p]] = [a[p], a[k]]; [b[k], b[p]] = [b[p], b[k]];
    const q = a[k][k];
    for (let j = k; j < n; j++) a[k][j] /= q;
    b[k] /= q;
    for (let i = 0; i < n; i++) if (i !== k) {
      const z = a[i][k];
      if (!z) continue;
      for (let j = k; j < n; j++) a[i][j] -= z * a[k][j];
      b[i] -= z * b[k];
    }
  }
  return b;
}

function fit(X, y, modes=[0, 1, 2]) {
  if (!Array.isArray(X) || !Array.isArray(y) || X.length !== y.length || !X.length)
    throw new Error('fit expects equally sized non-empty X and y');
  let best = null;
  // Ridge candidates make the choice deterministic and reward a wide margin.
  for (const mode of modes) for (const lambda of [1e-8, 1e-6, 1e-4, 1e-2, .1, 1]) {
    const z = X.map(r => features(r, mode)), n = z[0].length;
    const a = Array.from({length: n}, () => Array(n).fill(0));
    const b = Array(n).fill(0);
    for (let i = 0; i < z.length; i++) for (let j = 0; j < n; j++) {
      b[j] += z[i][j] * Number(y[i]);
      for (let k = 0; k < n; k++) a[j][k] += z[i][j] * z[i][k];
    }
    for (let j = 0; j < n; j++) if (j !== 0) a[j][j] += lambda;
    const w = solve(a, b);
    if (!w) continue;
    let correct = 0, margin = Infinity, loss = 0;
    for (let i = 0; i < z.length; i++) {
      let v = 0; for (let j = 0; j < n; j++) v += w[j] * z[i][j];
      const hit = (v >= .5 ? 1 : 0) === Number(y[i]);
      if (hit) correct++;
      const signed = Number(y[i]) ? v : 1 - v;
      margin = Math.min(margin, signed);
      loss += (v - Number(y[i])) ** 2;
    }
    // Exactness dominates; among exact fits prefer margin and then simplicity.
    const score = correct * 1e6 + Math.max(-1e3, Math.min(1e3, margin)) * 1e3 - loss - mode * 1e-3;
    if (!best || score > best.score) best = {weights:{mode, w}, score};
  }
  if (!best) throw new Error('readout fit was singular');
  return best;
}

function predict(weights, row) {
  const q = weights && weights.w ? weights : weights.weights;
  const z = features(row, q.mode || 0);
  let v = 0; for (let i = 0; i < z.length; i++) v += q.w[i] * z[i];
  return v >= .5 ? 1 : 0;
}

module.exports = {fit, predict};

