'use strict';

// Linear, rule-agnostic readout for the nine founder traces.  The genome (and
// not this module) determines what the twelve samples mean.

function rowFeatures(row) {
  const out = [1];
  for (let i = 0; i < 12; i++) {
    const v = Number(row && row[i]);
    out.push(Number.isFinite(v) ? v : 0);
  }
  return out;
}

function solve(a, b) {
  const n = b.length;
  for (let k = 0; k < n; k++) {
    let pivot = k;
    for (let i = k + 1; i < n; i++)
      if (Math.abs(a[i][k]) > Math.abs(a[pivot][k])) pivot = i;
    if (Math.abs(a[pivot][k]) < 1e-12) return null;
    [a[k], a[pivot]] = [a[pivot], a[k]];
    [b[k], b[pivot]] = [b[pivot], b[k]];
    const d = a[k][k];
    for (let j = k; j < n; j++) a[k][j] /= d;
    b[k] /= d;
    for (let i = 0; i < n; i++) if (i !== k) {
      const q = a[i][k];
      if (!q) continue;
      for (let j = k; j < n; j++) a[i][j] -= q * a[k][j];
      b[i] -= q * b[k];
    }
  }
  return b;
}

function ridge(Z, labels, lambda) {
  const d = Z[0].length;
  const out = [];
  for (let cls = 0; cls < 3; cls++) {
    const a = Array.from({length: d}, () => Array(d).fill(0));
    const b = Array(d).fill(0);
    for (let i = 0; i < Z.length; i++) {
      const target = labels[i] === cls ? 1 : 0;
      for (let j = 0; j < d; j++) {
        b[j] += Z[i][j] * target;
        for (let k = 0; k < d; k++) a[j][k] += Z[i][j] * Z[i][k];
      }
    }
    // Keep the intercept unregularized so this remains a biased readout.
    for (let j = 1; j < d; j++) a[j][j] += lambda;
    const w = solve(a, b);
    if (!w) return null;
    out.push(w);
  }
  return out;
}

function scores(model, z) {
  return model.map(w => {
    let s = 0;
    for (let i = 0; i < z.length; i++) s += w[i] * z[i];
    return s;
  });
}

function winner(v) {
  let k = 0;
  for (let i = 1; i < v.length; i++) if (v[i] > v[k]) k = i;
  return k;
}

function fit(X, Y) {
  if (!Array.isArray(X) || !Array.isArray(Y) || X.length !== 9 || Y.length !== 9)
    throw new Error('fit expects 9 founder traces and 9 targets');
  const Z = X.map(rowFeatures);
  const labels = Y.map(row => {
    if (!Array.isArray(row) || row.length !== 3) throw new Error('targets must be 9 x 3');
    return row.map(v => {
      const n = Number(v);
      if (!Number.isInteger(n) || n < 0 || n > 2) throw new Error('target classes must be 0..2');
      return n;
    });
  });

  let best = null;
  // The outer genome search supplies its own candidate/seed budget.  Keep the
  // readout itself small and deterministic.
  for (const lambda of [1e-12, 1e-9, 1e-6, 1e-3]) {
    const model = Array.from({length: 3}, (_, col) =>
      ridge(Z, labels.map(r => r[col]), lambda));
    if (model.some(m => !m)) continue;
    let exact = 0, margin = Infinity;
    for (let i = 0; i < 9; i++) for (let col = 0; col < 3; col++) {
      const s = scores(model[col], Z[i]);
      if (winner(s) === labels[i][col]) exact++;
      const ordered = s.slice().sort((a, b) => b - a);
      margin = Math.min(margin, ordered[0] - ordered[1]);
    }
    const score = exact * 1e6 + Math.max(-1e3, Math.min(1e3, margin));
    if (!best || exact > best.exact || (exact === best.exact && margin > best.margin))
      best = {model, exact, margin, score};
  }
  if (!best) throw new Error('readout fit was singular');
  return {weights: {w: best.model}, score: best.score};
}

function predict(weights, row) {
  const q = weights && weights.w ? weights : weights && weights.weights;
  if (!q || !Array.isArray(q.w) || q.w.length !== 3) throw new Error('invalid weights');
  const z = rowFeatures(row);
  return q.w.map(model => winner(scores(model, z)));
}

module.exports = {fit, predict};
