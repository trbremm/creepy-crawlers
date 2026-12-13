/* universe-core.js: the ring universe of volumes/distinction_universe.py, for the page and for the replay check.
   Layer 0 is a ring of n events; each later event is the exchange (XOR) of two neighbours of the layer above.
   Every event is a mask: the set of starting events whose XOR it carries. law: 'none' | 'differ' | 'novel'.
   'differ': an exchange exists only if its result can differ between histories (mask != 0).
   'novel': ... and only if no event in its causal past, within `horizon` layers, already carried that mask. */
(function (root) {
  'use strict';
  function rank(masks) {
    const basis = [];
    for (let m of masks) {
      for (const b of basis) m = Math.min(m, m ^ b);
      if (m) basis.push(m);
    }
    return basis.length;
  }
  function grow(n, law, horizon, depthCap) {
    const H = horizon == null ? Infinity : horizon;
    const layers = [Array.from({ length: n }, (_, i) => 1 << i)];   // null = no event here
    for (let d = 1; d <= depthCap; d++) {
      const up = layers[d - 1], row = new Array(n).fill(null);
      let any = false;
      for (let i = 0; i < n; i++) {
        const a = up[i], b = up[(i + 1) % n];
        if (a === null || b === null) continue;
        const m = a ^ b;
        if (law !== 'none' && m === 0) continue;
        if (law === 'novel') {   // ancestors at depth d-k are cells i..i+k of layer d-k
          let seen = false;
          for (let k = 1; k <= d && k <= H && !seen; k++) {
            const L = layers[d - k];
            for (let j = 0; j <= k && j < n; j++) { if (L[(i + j) % n] === m) { seen = true; break; } }
          }
          if (seen) continue;
        }
        row[i] = m; any = true;
      }
      if (!any) break;
      layers.push(row);
    }
    const bits = layers.map(r => rank(r.filter(m => m !== null)));
    return { layers, bits, alive: layers.length > depthCap };
  }
  const api = { rank, grow };
  if (typeof module !== 'undefined') module.exports = api; else root.Universe = api;
})(this);
