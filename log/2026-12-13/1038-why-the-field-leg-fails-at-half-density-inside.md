## 2026-12-13 10:38 — Why the field leg fails at half density inside the bug: trace design and predictions

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L26 The field leg's ½x loss sits inside the leg's own slices, not its connections, and starts anywhere below 1x (¾x = ½x). **Do:** fix the part's interior, not the port. ([density curve], [debt item])
  lesson L25 16-point parts lose their unique points at ½x; even port rings plus field parts hold it. **Do:** prefer a field part (`library/fieldpart.py`) when a 16-point part fails ½x. ([field parts])
  reflex L22 (you changed library/legtrace.py) DAgger rounds never helped the leg schools; growing generations from a parent field part did. **Do:** keep round 0 and grow from the best parent (`INIT=`). ([leg schools])
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 12-13 10:33: "We need to understand why" the best field leg (`leg_field_half2_s3`) fails at ½x. Split with the density thread: they take the leg on its own (placement, jitter, reach, linear modes), this entry traces the leg **inside the bug**. Lookup: L26 (loss is inside the leg's part slices, ¾x = ½x), L27, L22 checked; reused `library/bug_density.py` (DBrain, `SPECS=toy SWAP=legs MODS=legs`) unchanged.

**Tool.** `library/legtrace.py` (new): the same day as `bug/bug.py day()` but records every tick and leg the fields the leg hears and its two outputs, then summarises food, distance, heading rate, output bias/spread, lock (best-lag correlation of swing output with the wave it hears), swing amplitude, **duty** (fraction of time lifted, h > 0.5) and left-minus-right swing. `CLOUDS=` crosses fixed cloud seeds with worlds.

**First trace (bugs A and C, worlds 500000–500009, only legs off 1x; reproduces the density thread's food exactly: A 11.6 vs 5.3, C 11.0 vs 5.9).** At 1x every world has duty 0.29–0.52, swing amplitude 0.5–1.1 rad, lock 0.82–0.91. At ½x the bad worlds are each broken in a *different* way: w500005 duty 0.88 and amplitude 0.16 (legs held up, bug moves 0.4), w500008 duty 0.08 (legs never lift, swing bias +0.27), w500000/500002 left-right swing difference −0.11 (bug A; 1x ≤ 0.05). The wave lock stays 0.78–0.99, so the legs still hear and follow the clock.

**Prediction for the cross test** (6 clouds × 6 worlds, bug A, ½x): the gait regime (duty, amplitude, l-r) follows the **cloud**, not the world: rows of the cloud × world table differ far more than columns. What would change my mind: duty varies as much within a cloud across worlds as between clouds (then the leg is bistable and the world tips it).

## Results (same day)

All runs: `SPECS=toy SWAP=legs MODS=legs LEGPART=leg_field_half2_s3`, only the legs off 1x, `library/legtrace.py`. Raw: `library/results/legtrace/*.json`, stdout in `library/results/legtrace/stdout/`.

**1. The cloud decides, not the world (prediction held).** 6 clouds × 6 worlds, bug A, ½x, jitter 0.05 (36 days). Food: spread of the cloud means 4.1, mean spread within a cloud across worlds 1.0. Cloud means 0.0, 1.5, 2.5, 4.2, 7.2, **12.2** (the last as good as 1x, 11.6). Duty (time lifted) 0.05 / 0.12 / 0.32 / 0.34 / 0.48 / 0.82 by cloud, within-cloud spread 0.05. So a ½x cloud does not make a weaker leg: it makes a *different* leg, fixed for the whole day, and most of them are bad.

**2. Where the 8 points land is enough (no jitter needed).** Jitter 0, every field part's ring turned by the same fixed angle (`ROT`; 8 even points repeat every π/4, so 8 turns cover every sample), 3 worlds each, bug A:

| turn (×π/32) | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 1x |
|---|---|---|---|---|---|---|---|---|---|
| food | 7.3 | 6.7 | **4.0** | 11.0 | 12.0 | **14.0** | 7.7 | 5.0 | 10.7 |
| speed (head m/s) | 1.26 | 1.00 | 0.75 | 1.36 | 1.67 | 2.01 | 1.44 | 1.01 | 1.57 |
| steer gain | 0.50 | 0.42 | 0.52 | 0.68 | 0.88 | 1.00 | 0.70 | 0.74 | 0.65 |
| left−right swing | −.015 | −.029 | +.002 | +.001 | +.003 | +.006 | −.070 | −.057 | −.033 |

Same sweep at 1x (16 points, turns over π/8): food 11.0–12.0 at every turn. At ¾x (12 points, turns over π/6): 10.0–13.0 at 6 turns, 5.7 and 7.3 at the other 2. Random turns with jitter 0 at ½x: 6.8 (with jitter 5.3). At ¾x the jitter matters more (jitter 0: mean 10.2 over turns; jittered clouds: 6.2, density thread).

**3. Fresh worlds, second bug (selected on A worlds 500000–2, tested elsewhere).** Worlds 500010–500019, ½x, jitter 0: turn 5 eats **14.0 (A) and 14.9 (C)**, above the same bugs at 1x (11.6 / 11.0 on 500000+); turn 2 eats 5.5 (A) and 5.8 (C).

**What fails in the body.** The bad samples break different gait properties: slower walking (speed 0.75 vs 2.0 head m/s; speed tracks food across the 8 turns), a weaker turn for a given steer (gain 0.42–0.52 vs 0.88–1.0), a steady left/right swing difference that curves the path (turns 6–7, −0.06/−0.07); with jitter on top also legs that hardly lift (duty 0.05) or stay up (0.82, swing range 0.16 rad, the bug stands still). The legs keep following the wave in every case (lock 0.78–0.99).

**Why, in one line.** At 1x and above the leg is a property of its field: any sample of 16+ points behaves alike. Below 1x it becomes a property of the particular sample: 8 points read a lopsided field (radius 0.09–0.91 around the ring, H = 3) too coarsely, so which 8 places they take sets the leg's speed, turn and balance. The school draws a new random sample each batch, so it learned a leg whose *average* over samples is good; at ½x that average hides samples from 4 to 15 food. Not a missing capability: one ½x sample of this very leg beats 1x on fresh worlds and two bugs.

**Not tested here** (the density thread's isolated-leg side): which feature of the field the phase interacts with (radius dip, base, inter-slice offsets), and the open-loop output spread per turn. **Ideas this suggests for the school** (not done): score each batch on its worst turn of the 8-point ring (minimax over sample phase) rather than a random one; or smooth the field (lower H, less lopsided radius) so 8 points sample it alike. Pinning one good turn would fix the toy at ½x but is not density: a fresh cloud is the test.

Rests on: 1 leg checkpoint (seed 3), bugs A and C, 3 worlds per turn (selection) and 10 fresh worlds per bug for the best and worst turn, 36 cloud × world days.
