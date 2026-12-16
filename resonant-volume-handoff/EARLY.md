# Before the plastic port

Selected original lines from the local snapshot. Coordinates are one-based and inclusive. Full-file SHA-256 precedes each extract.

## log/2026-12-07.md · 399–414

`94e30f757686ae0d3f1c3da6d4eb1f776d0ad77d8dfabe16efc8011c3c6fd3b3`

~~~text
## 2026-12-07 04:53 — A seam built into the loop selects the arithmetic: seamed loops learn the inverted carry exactly and carry it to 128 bits; the plain loop cannot (12 runs)

**Run.** `SEAM=<none|seam_half|seam_mirror|open> SEED=<1|2|3> python twistadd.py` (task `inv`, axis term on, 4,000 steps at 8 bits, about 30 minutes each). Results `ribbon/results/twistadd_inv_<seam>_s<seed>.json`, logs beside them.

Exact sums on the inverted end-around carry (200 test sums per length), at 8 / 16 / 32 / 64 / 128 bits:

| geometry | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| plain loop | .01 .03 .01 .01 .00 | .04 .03 .02 .01 .00 | .07 .03 .01 .01 .00 |
| loop with a half-turn seam | 1.00 ×5 | 1.00 ×5 | 1.00 ×5 |
| loop with a mirror seam | 1.00 ×5 | 1.00 ×5 | 1.00 ×5 |
| open cylinder | .40 .37 .40 .36 .39 | .34 .30 .36 .34 .37 | .32 .34 .30 .23 .24 |

- The plain loop, trained on the inverted carry, ends up doing mostly the PLAIN wrap instead (89 / 59 / 52% of its 8-bit answers equal the 2ⁿ − 1 sum): it cannot turn the carry over anywhere, so it falls back on the arithmetic its shape allows. Bits right 76–77%.
- Seamed loops: answers resting (same 20 steps later) in 100% of sums at 128 bits.
- TA1 (plain loop ≤ 50% at 8 bits, 3 of 3): held (1–7%). TA2 (seamed loops ≥ 95% at 8 bits in ≥ 2 of 3 each, ≥ 90% at 128): held, 6 of 6 at 100% at every length. TA3 (open cylinder ≤ 50%): held (23–40%).
~~~

## log/2026-12-07.md · 1492–1507

`94e30f757686ae0d3f1c3da6d4eb1f776d0ad77d8dfabe16efc8011c3c6fd3b3`

~~~text
## 2026-12-07 21:57 — Mirror-paired motif: every volume learns dual rail (the twist is now a clean NOT in the code), and one seed is the best twist tree yet; but 2 of 3 seeds cannot say "off" two levels up. Not exact in every seed

**Run.** `PAIR=1 PHASE=1 UNIQ=1 [DIR=0.25] GEO=hyp SEED=<1|2|3> python ribbon/tree/twisttree.py`, 6 in parallel, 29–31 minutes each with testing.
- Results: `ribbon/tree/results/twist_hyp_a0.7_s<s>_phase1[_dir0.25]_uniq1_pair.json`; logs `ribbon/tree/logs/twist_hyp_<s>_phase1[_dir]_uniq_pair.txt`.
- Analyses (scripts in `ribbon/tree/analysis/`: `paircheck.py` is the 21:24 geometry check, `pair_plain.py`, `pair_combo.py`): `results/twist_pair_plain_errors.json`, `results/twist_pair_combos.json`.

**Every node right, depths 3 / 4 / 5 / 6 / 7** (200 random trees per depth, same test trees as every earlier arm):

| arm | s1 | s2 | s3 |
|---|---|---|---|
| C pair + phase + worst start | .79 .515 .175 .065 0 | .96 .77 .46 .21 .02 | .76 .46 .17 .01 0 |
| D = C + direction g .25 | .735 .465 .185 .005 0 | **.995 .97 .86 .755 .535** | .815 .52 .245 .03 0 |
| B (21:16, no pairing) | .99 .94 .81 .65 .36 | .86 .675 .43 .13 .015 | .84 .61 .315 .115 0 |

- From the worst start, depth 3: C .755 / .965 / .73, D .72 / .99 / .815 (depth 7: D s2 .10, B s1 .215).
- Plain trees (no twist at all), depths 3–7: D s2 1.00 at every depth; C s3, D s1, D s3 **exactly .880 .770 .625 .330 .170** (all three the same); C s1 1.00 .80 .635 .335 .17; C s2 1.00 .90 .805 .75 .63. (B: ≥ .995 at depth 3.)
~~~

## SCHOOLS.md · 71–81

`a9b37fda1339a66a6a94cba47860055ab5711f30c779a45fef7b748a24de9dd1`

~~~text
## How to abstract a problem with a homomorphism

A useful abstraction begins with a question about change. If a body signal rises, a ring advances or two parts join, what must the next part still be able to predict? A **homomorphism** is a map that preserves the operations you name. This lets you study them in a simpler system and recognize when an existing part already performs them.

1. **Name the states, operations and observation.** For a hunger counter, the operations might be “one increment”, “one decrement” and “wait”. The decision part reads the resulting level. For a prey reaction, ask separately whether its consumer needs urge strength, prey bearing, or both.
2. **Write the map and try it both ways.** Let `h` map a concrete state to its abstract state. For each concrete operation `u`, name its abstract counterpart `U`. The test is `h(u(s)) = U(h(s))` for every allowed state `s`. In words, take a real step and then summarize it. Starting from the same state, summarize first and take the corresponding abstract step. Both routes should give the same answer. The required observation must also be recoverable from the abstract state.
3. **Try to break the map.** Choose two different states that the map calls identical. Give them the same event. If their next abstract states or required observations differ, you have found the missing distinction. Refine the state, narrow the claim to reachable configurations, or give the consumer another port. Test reversals, boundaries and event sequences. For a learned part, declare the allowed error and lag and measure how error accumulates.

**Worked example — a relay chain as a bounded counter.** In an ideal four-slice chain, let a filled prefix encode the level: `1100` means 2. An up-tick shifts a 1 in from the left, giving `1110`. Counting first gives 2, then incrementing gives 3. A down-tick shifts a 0 in from the right. At `0000` a down-tick leaves the count at 0, and at `1111` an up-tick leaves it at 4. These updates preserve the filled-prefix form, so counting filled slices preserves all three operations on those states.

The restriction matters. Both `1100` and `0011` contain two ones. The same up-tick gives `1110` and `1001`, with counts 3 and 2. If the physical chain can develop gaps, the count alone cannot predict its next value. The ideal mapping is exact on filled prefixes. The trained two-way relay approximated counting within 2.5–4% across three training seeds at 1×–3× density and failed at ½×. Use those measured limits when reusing it. [Two-way relay implementation](library/twoway.py)
~~~

