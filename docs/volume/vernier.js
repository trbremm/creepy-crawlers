// The vernier world (vernier/world.py), step for step. Works in the page and in node.
// Ring A: p points at i*q, ring B: q points at j*p + s on a circle of p*q fine units. One link: where two points coincide.
(function (root) {
  function contacts(p, q, scramble) {
    const n = p * q, ia = new Array(n), jb = new Array(n);
    for (let s = 0; s < n; s++) for (let i = 0; i < p; i++) for (let j = 0; j < q; j++)
      if ((((i * q - j * p - s) % n) + n) % n === 0) { ia[s] = i; jb[s] = j; }
    if (scramble) {            // control: the same pairs, handed out in a shuffled order
      const perm = scramble.slice(), a2 = perm.map(x => ia[x]), b2 = perm.map(x => jb[x]);
      return { ia: a2, jb: b2 };
    }
    return { ia, jb };
  }
  function make(p, q, k, o = {}) {
    const n = p * q;
    return { p, q, n, k, s: o.s || 0, A: o.A ? o.A.slice() : new Array(p).fill(0), B: o.B ? o.B.slice() : new Array(q).fill(0),
      world: o.world || 1, mover: o.mover || 'events', cm: contacts(p, q, o.scramble), t: 0 };
  }
  // one tick: packets advance, the link is read from the slip, the event (if any) slips the rings
  function step(w) {
    w.A.unshift(w.A.pop()); w.B.unshift(w.B.pop());
    const i = w.cm.ia[w.s], j = w.cm.jb[w.s], a = w.A[i], b = w.B[j];
    let ev = 0, push = 0;
    if (w.world === 1) { ev = a && b ? 1 : 0; push = ev; }
    else if (a !== b) { ev = 1; w.A[i] = b; w.B[j] = a; push = a - b; }
    const k = w.mover === 'events' ? w.k * push : w.mover === 'clock' ? w.k : 0;
    const at = { i, j, s: w.s };
    w.s = (((w.s + k) % w.n) + w.n) % w.n; w.t++;
    return { ev, at };
  }
  function inv(a, n) { a = ((a % n) + n) % n; for (let x = 1; x < n; x++) if ((a * x) % n === 1) return x; return 0; }
  const beatOf = (p, q, k) => ((k * inv(q - p, p * q)) % (p * q)) || p * q;          // world 1: ticks between events
  const kickFor = (p, q, d) => (d * (q - p)) % (p * q);
  const rideKick = (p, q, world) => world === 1 ? q - p : (((-(p + q)) % (p * q)) + p * q) % (p * q);
  const api = { contacts, make, step, beatOf, kickFor, rideKick };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Vernier = api;
})(typeof window !== 'undefined' ? window : globalThis);
