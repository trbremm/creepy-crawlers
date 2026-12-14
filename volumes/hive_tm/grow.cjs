'use strict';

const { random } = require('../genome_foragers.cjs');
const { develop, signal, fields, vary } = require('../genome_colonies.cjs');

// The two cue strengths form a small factorial code. State and symbol each
// alter one cue, so none of the nine labels requires a rule-specific feature.
function stimulus(state, symbol) {
  return {
    points: fields,
    amp: [0.35 + 0.55 * state, 0.35 + 0.55 * symbol],
  };
}

function sense(net, state, symbol, cut = {}) {
  return signal(net, [1, 1], stimulus(state, symbol), cut);
}

// Ten independent evolutionary restarts, each with a fresh seed genome;
// every candidate consumes exactly one of the 300 evaluations.
function search(seed, score) {
  const rng = random(seed);
  const restartCount = 10;
  const evaluationsPerRestart = 30;
  let best = null;
  let bestScore = -Infinity;

  for (let restart = 0; restart < restartCount; restart++) {
    let parents = [];
    for (let k = 0; k < evaluationsPerRestart; k++) {
      const parent = parents.length
        ? parents[Math.floor(rng() * Math.min(5, parents.length))].g
        : null;
      const g = k < 5 ? vary(rng) : vary(rng, parent);
      const net = develop(g);
      const X = Array.from({ length: 9 }, (_, i) =>
        sense(net, Math.floor(i / 3), i % 3));
      const value = Number(score(X));
      parents.push({ g, value });
      parents.sort((a, b) => b.value - a.value);
      if (parents.length > 5) parents.pop();
      if (Number.isFinite(value) && value > bestScore) {
        bestScore = value;
        best = g;
      }
    }
  }
  return best;
}

module.exports = { sense, search };
