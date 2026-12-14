// The genome's beat organ: two rings of p and q cells with one spark each (vernier/, L142).
// Same rule as graft/core.py Rings; graft/check_js.mjs compares the two.
//
// hear(event): every token moves both sparks one cell; an event latches where the sparks
// stand (the entries) and sends them back to the head. Returns {now, lag}: lag is the period
// the organ holds (found by walking back to the first place where both rings agree with
// their entries), now is 1 when an event is due next.

export class Rings {
  constructor(p = 9, q = 11, scramble = null) {
    this.p = p; this.q = q; this.cells = p + q; this.scramble = scramble;
    this.reset();
  }

  reset() { this.a = 0; this.b = 0; this.ea = null; this.eb = null; this.seen = false; }

  hear(event) {
    const { p, q } = this;
    if (event) {
      if (this.seen) {
        this.ea = (this.a + 1) % p; this.eb = (this.b + 1) % q;
        if (this.scramble) { this.ea = this.scramble[0][this.ea]; this.eb = this.scramble[1][this.eb]; }
      }
      this.seen = true; this.a = 0; this.b = 0;
    } else {
      this.a = (this.a + 1) % p; this.b = (this.b + 1) % q;
    }
    if (this.ea === null) return { now: 0, lag: null };
    let lag = null;
    for (let k = 1; k <= p * q; k++) if (k % p === this.ea && k % q === this.eb) { lag = k; break; }
    const now = +((this.a + 1) % p === this.ea && (this.b + 1) % q === this.eb);
    return { now, lag };
  }
}

// The index port: after hearing the token at position t, tell the model to look at
// t + 1 - lag, the word one period before the one about to come.
export function lookBack(t, lag, strength = 10, layers = [8, 9, 10, 11]) {
  if (!lag || t + 1 - lag < 0) return null;
  const look = {};
  for (const l of layers) look[l] = [[t + 1 - lag, strength]];
  return look;
}
