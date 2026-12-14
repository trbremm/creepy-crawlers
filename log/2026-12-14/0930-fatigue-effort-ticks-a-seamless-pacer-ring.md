## 2026-12-14 09:30 — Fatigue effort ticks: a seamless pacer ring breaks the phase lock at 1x only

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L08 (you changed decide/integrator.py) One shelf part per board join adds a tick of lag; a chain at 1 tick per join was too slow for a steering loop. **Do:** count the loop's lag budget and run fast chains in sub-ticks.
  reflex L72 (you changed decide/integrator.py) Choosing among near-equal options needs a summary that reaches every option: local inhibition kept several on (≥97% of 28,800 trials); a ring-wide mean picked a 2%-taller bump 1.00
  reflex L28 (you changed decide/integrator.py) Heads on a closed two-way ring die at ½x, and it is not a gain problem. **Do:** read the debt item before another gain sweep on ring heads. ([dial heads])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Thread "Replace handwritten parts with trained ones" (claude:b88n99), ranking item 2 (meadow drives' last hand pieces). Follows
LOG 2026-12-13 03:03 (FatigueTicks: effort FAILED because both pacer clocks are half-turn rings with even periods, 8 and 10 ticks,
so ring B's tick samples only 5 phases of the PWM wave and the effort rate locks).

**Lookup.** "seamless ring lap": nothing. L13 (one kink per cell) and L08 checked; no new cell is schooled here.

**Idea.** A relay ring closed WITHOUT a seam does not oscillate on its own, but a +1/−1 pattern written once at birth keeps
circulating. Its lap need not be an integer, so as pacer B it should sample every phase of ring A (no lock).
Code: `RingClock(..., free=True)` (birth: +1 for 3 ticks, −1 until tick n+1, then join = last); `FFREE=1` puts a free n=6 ring in
FatigueTicks as pacer B. Prediction: effort rate follows TIRE·w² within ~20% at 1x-3x, rest stays ~.13.

**Isolated ring** (/tmp script, 16 lanes, 1500 ticks, seed 500): free n=6 rises .137/tick at 1x-3x (lap 7.3, not an integer: the lock
is gone), but its swing decays to ±0.45 (half-turn rings stay ±1). ½x: the pattern dies (duty .95, 0.02 rises/tick). n=5 and n=8 alike.

**Bench** (`FFREE=1 TAG=_free python decide/integrator.py fatigue` -> decide/results/fatigue_ticks_free.json; 3 seeds x 4 densities):
- 1x (all 3 seeds): effort ticks per tick .000/.0014/.0153/.0201/.041 for w = .2/.4/.6/.8/1 vs targets .0014/.0057/.0128/.0228/.0356:
  a graded, roughly w² curve, better than the seamed pacer's .000/.0035/.0146/.0153/.0368. Rest .130 vs .133.
- 2x/3x: effort collapses (w=1: .008-.029), rest .00-.15. ½x: 0 or all-on.
- Why: the clock read-out. Ticks of the clock alone (three compare copies on x0>0 AND x2<0, 8 lanes, 700 ticks):
  seamed n=3 .126 at 1x-3x for 3 seeds (one 3x .25); free n=6 .130 at 1x but .07-.12 at 2x and .08-.15 at 3x.
  The compare part reads ±0.45 swings unreliably away from 1x.

**Reading.** ✗ for density, ~ at 1x. The phase lock was the 1x problem and a non-integer lap fixes it. But a ring with no seam has
nothing that drives it back to full swing, so it fades to a level the shelf compare part can't read. The seam that makes a clock
even is the same thing that keeps it loud. Rate coding from two clocks needs a loud clock with an odd or drifting period. Untried:
a seamed ring of n slices with a slower relay copy on one slice (period 2(n+1)+1), or noise/dither on the PWM threshold
(neurons are noisy; dither turns a locked sample into an average). Defaults unchanged (FTICKS=0, FFREE=0).
