## 2026-12-13 16:24 — Between worlds: linear universes share one difference, nonlinear ones scramble or realign

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L141 (you changed volumes/distinction_universe.py) In the XOR exchange universe, losing history is arithmetic: a ring of N keeps 2^(N-2^v) states for ever (N = odd*2^v); only rings of 4, 8, 16 forget everything, and 768/843 three-c
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Follows [16:23](1623-prediction-for-the-reversible-many-worlds.md). Owner 16:23: "I want to observe if a pattern between universes comes up." Exhaustive over all first rows; no seeds.

### Reversible ring, `s(t+1) = (1+x) s(t) XOR s(t-1)` (`python volumes/distinction_universe.py --reversible`, [output](../../volumes/results/distinction_universe_reversible.txt))

Predictions held: two consecutive rows always hold all N bits (16/16 rings, 64 steps), so no world ever merges. One row alone still dips: ring 8 holds 8, 7, 8, 5, 8, 7, 8, 1, 8 ... bits and the whole history returns after 16 steps (ring 4: 8, ring 6: 20, ring 10: 60, ring 12: 40, ring 16: 32; odd rings 7, 9, 11, 13-15 did not return within 64). Each half of a row holds about N/2 bits, and the bits only the two halves together hold (rA + rB − rAB) rise and fall: ring 8 0, 1, 0, 3, 0, 1, 0, 1; ring 14 reaches 6 and ring 16 reaches 7. What a moment or a region loses is not gone: it is in the other moment or in the correlation between regions, and for even rings it comes back.

### Patterns between worlds (`python volumes/between_worlds.py`, [output](../../volumes/results/between_worlds.txt))

For every pair of worlds that differ in one starting bit, how many different difference patterns appear across all worlds (mean per bit, rings 7 and 8, depth 0-24):

- **XOR (linear):** exactly 1 at every depth. The difference between two worlds is the same in every world and is itself a world of the same universe (the one-bit light cone, Pascal's triangle mod 2). This is superposition: between-world structure is fixed by the rule alone.
- **OR:** 1, 4, 7, 7, 18 ... up to 90-98 of 256 (ring 8). The difference depends on which world you are in, and keeps spreading: a scrambling universe.
- **AND:** rises to 8-14 and then falls back: ring 7 returns to 1 at depth 16, where every world again agrees on how one bit changes things (ring 8 drops to 4 at depth 13). The AND universe periodically re-aligns its worlds.

Reading: a shared pattern between universes is exactly linearity. Nonlinear rules make each world its own; AND shows a third case, worlds drifting apart and coming back into register. Lead-level: 2 ring sizes, 3 rules, one reversible construction (second-order). Not run: whether the realignment of AND is a recurrence of the whole universe or only of the differences.
