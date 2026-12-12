## 2026-12-12 21:34 — Handwritten parts ranked; first target the rest latch comparators


Thread "Replace handwritten parts with trained ones" (owner 12-12 21:29: "maybe we can focus on replacing handwritten parts?"). Role: RESEARCHER for the repo-wide replacement queue, except the biped's support scaffold (its own thread). Agent label `claude:b88n99`.

### What is handwritten and still in use (checked on main 91ce638)

`python -c "from volumes import shelves; shelves.inventory()"`: 28 shelf parts list hand inputs, all the same three: `hunger`, `fatigue`, `held` (gate_flee ×12, gate_rest ×12, select ×4, decision line). Outside the parts folder one hand rule is declared (BOLT scripted mood). BACKLOG.md's queue holds five entries (rhythm fly cadence reader and retinal pulse; pillbug terrain preview, travel wants, gait choice). ROADMAP 5c lists grasshopper sway, antenna commit, sequencers and the field port (accepted, left alone).

Ranked by how many consumers depend on it and how replaceable it looks:

| # | Hand rule | Consumers | What already exists | Replaceability |
|---|---|---|---|---|
| 1 | Rest latch **set/reset comparators** (`fatigue > .75` → set, `< .15` → reset; decide/choose.py `Latch`, `BitLatch`) | meadow boards: hand selector, trained gates, choice dial (the decide toy's default); the `held` input of all 28 parts | the memory ring bit `bit_ring_b4_s2` already holds the state with no loss (memory thread, PR 72); only the two comparators are hand | high: a stateless window function on the field port, on top of a frozen bit |
| 2 | Hunger and fatigue drives | same 28 parts | two-way chain counters (decide/integrator.py, `DRIVES=chain`) within 2.5–4% at 1x–3x, 3/3 seeds; only the rate→spike makers are hand | high once 1 is done: flip the 28 parts' hand inputs to counted drives, test the whole board |
| 3 | Antenna commit, spider gap pick (pick one of several near-equal options) | antennae bug, spider | CHOOSE ring failed 0/4, gap rings 0/8 (12-09); chooser ring with inhibitory points holds 0.83–0.91 | low; the comparator + bit pair from 1 gives a bistable to try |
| 4 | Rhythm fly cadence reader and retinal pulse detection | rhythm fly | six frozen submissions as references, fixtures in fly/rhythm_handoff/ | medium; BACKLOG has retirement tests |
| 5 | Pillbug terrain preview, travel wants, gait choice | pillbug | ideal cue results; wants depend on terrain range first | medium-low; ordered dependency in BACKLOG |
| 6 | Grasshopper sway, spider and grasshopper sequencers, BOLT scripted mood | one creature each | learned BOLT mood (tensor) exists | later |

### First target: the rest latch comparators

**Skill and port.** A *window cell*: field slice in = (level, 0); out slice arrow x = write command c: +1 while level > .75, −1 while level < .15, 0 between, one tick late (the port lag). It must follow its current input (stateless, finding 9). It feeds the frozen ring bit `bit_ring_b4_s2` (writes need ≥2 ticks at |c| ≥ .4, flicker ≤ .15 ignored), so the bar is set by what the bit needs: |c| ≥ .4 with the right sign outside the window, |c| ≤ .15 inside it, judged where the level is more than .03 from a threshold. The 3-tick power-on reset (c = −1 at birth) stays as a named scaffold (birth state, not a decision).

**School.** decide/latch_school.py: one 16-point part (school.Part), layout [F, P], density-averaged links (DenseStrip norm), density drawn from 0.5, 0.75, 1, 2, 3 per batch after 300 steps at 1x, jitter 0.05, port noise. Inputs: half recorded meadow fatigue (training worlds 100–291, three drivers, as the selector school), half synthetic lines (ramps, plateaus, steps, late jumps). Seeds 1, 2, 3, 3,000 steps. Test on fresh recorded fatigue (worlds 9000–9063) and fresh synthetic lines at ½x, 1x, 2x, 3x, two draws each: zone accuracy, and the held state of cell + frozen bit against the hand latch.

**Live test.** decide/evaluate.py on the same 256 fresh worlds (9000–9255), boards `hand` and `dial` (toy default), 1x/2x/3x, three arms: hand latch, bit + hand comparators, bit + trained window cell, plus a control with `held` = 0 to show the latch matters. Eye/hold seeds follow EYESEED 1–3.

**Predictions.** The window is a dip-and-plateau function of one input; cells learned similar shapes (selector gates). I expect 3/3 seeds to pass zone accuracy ≥ .98 at 1x–3x and the latch to agree with the hand latch ≥ .97 of ticks. ½x: the bit itself fails at ½x, so I expect the full latch to fail there whatever the cell does; the cell alone may hold ½x around .9. In the meadow I expect the trained-cell arm within noise (±0.3 points) of bit + hand comparators, and the `held` = 0 control to lose points on the rest side (more exhausted seconds). **What would change my mind:** if `held` = 0 costs nothing, the latch is not doing work in this world and replacing it proves little; I would then pick target 2 or build a world that pays for the latch before claiming anything.

### Control: does the latch do work? (21:45)

`LATCH=hand|bit|none ARMS=hand,dial MS=1 WORLDS=256 python decide/evaluate.py` (eye/hold seed 1, worlds 9000–9255, the same worlds in every arm). `choose.py` gained `LATCH=cell:<part>` (ring bit written by a trained window cell, class `WindowLatch`) and `LATCH=none` (held = 0, the control).

| board | latch | points | exhausted s | starved |
|---|---|---|---|---|
| hand | hand latch | 7.77 | 15.0 | .219 |
| hand | bit + hand comparators | 7.70 | 13.0 | .242 |
| hand | none (held = 0) | 6.56 | 47.7 | .320 |
| dial | hand latch | 6.66 | 7.5 | .332 |
| dial | bit + hand comparators | 7.54 | 5.6 | .262 |
| dial | none | 5.25 | 40.5 | .422 |

The latch matters: without it the bug spends three times as long exhausted and loses 1.2 (hand) to 1.4–2.3 (dial) points. Odd: the dial does 0.9 points better with the bit than with the exact hand latch on these worlds. The bit is one tick later and needs two ticks to take a write; I have not looked into why that helps the dial.

Harness check: the bit driven by the hand comparators agrees with the hand latch on .981–.986 of ticks at 0.5x–3x on synthetic lines (3 ticks' grace), so the `latch` bar of .97 sits just under its ceiling. Contrary to the memory thread's note, the bit held at ½x here.

### Window school, recipe 1: failed 0/3 (21:55)

`SEED=1|2|3 python decide/latch_school.py` (one part slice, field = (fatigue, 0), 3,000 steps, ~3 min each, run in parallel).

| seed | zone 1x rec / syn | latch 1x rec / syn | vs bit 1x rec / syn | 2x–3x |
|---|---|---|---|---|
| 1 | .50 / .67 | .80 / .85 | .79 / .84 | same |
| 2 | .60 / .73 | .83 / .88 | .83 / .87 | same |
| 3 | .64 / .75 | .88 / .89 | .87 / .88 | same |

Bars were zone .98 and latch .97, so no seed passes. Loss plateaus at .06–.11. The steady transfer curve is nearly a straight line, c ≈ 2 (level − .5), with no flat middle, in all three seeds (seed 1: −.92 at 0, +.01 at .45, +1.01 at 1). A straight line writes the bit nearly everywhere: it sets above about .7 and resets below about .3, and nothing is left in the middle for the bit to hold. Density is not the problem, since every density gives the same curve. The cell never makes a step. The field drive is level × cos θ on points with tanh units that never saturate over the input range [0, 1], so the linear fit is the easy minimum.

Next, two arms changed one at a time, 3 seeds each, in parallel: **GIN=4** (the field carries 4 × level, a wiring gain like the meadow's eye gain GEYE = 9) and **NP=2** (two slices of the same part in a row, lag 2: does depth from a repeated local rule make the step, the way gains compound along the FOLLOW chain?).

### Window school, recipes 2 and 3: failed 0/6 (22:08)

`GIN=4 TAG=_g4 SEED=1|2|3` and `NP=2 TAG=_p2 SEED=1|2|3 python decide/latch_school.py`.

| arm | seed | zone 1x rec / syn | latch 1x rec / syn |
|---|---|---|---|
| GIN=4 | 1 | .74 / .82 | .92 / .91 |
| GIN=4 | 2 | .69 / .79 | .88 / .90 |
| GIN=4 | 3 | .84 / .88 | .94 / .92 |
| NP=2 | 1 | .68 / .79 | .89 / .89 |
| NP=2 | 2 | .62 / .73 | .85 / .86 |
| NP=2 | 3 | .57 / .71 | .86 / .85 |

The second slice did not help. The input gain did: the curve became an S with a softer middle. For GIN=4 seed 3 at 1x: −1.05 at 0, −.53 at .15, ≈0 at .45, +.49 at .75, +1.08 at 1. It is still nearly odd about the middle, with slopes too gentle at both kinks for the bit's dead zone. Every seed moved toward a single smooth S, never a flat-middled staircase.

**Reading.** A single cell drifts to one kink (an odd S about its centre). The window has two kinks. Instead of pushing one cell into a shape it resists, split the job into the shape it makes: a **comparator** s = sign(a − b) has one kink. Two copies of the same frozen comparator then give the latch's writes exactly: c = (s(level, .75) + s(level, .15)) / 2 is +1 above .75, −1 below .15 and 0 between. The two arrows add in the bit's write field, and the thresholds become wiring constants on the second field. "Is a above b?" is also a general shelf skill that other consumers need: the pillbug's gait hold, and comparing gaps for the spider.

Next: `library/compare_school.py` (cell [F, P, F], fields (GIN·a, 0) and (GIN·b, 0)), GIN=4 seeds 1–3, plus GIN=10 seed 1 as a gain probe. `choose.py` gets `LATCH=cmp:<part>` (class `CompareLatch`).

### Compare school: the latch from two copies of one comparator (22:20)

`GIN=4 SEED=1|2|3 python library/compare_school.py` (3,000 steps, ~3 min each) plus `GIN=10 SEED=1` as a one-seed gain probe. Scores are in `library/results/compare_g4_s<k>.json`. `latch` compares with the hand latch (3 ticks' grace; ceiling .981–.986 for the bit with hand comparators). `vs_bit` compares with the bit driven by the hand comparators, on the same tick.

| seed | sign 1x | latch rec 1x / 2x / 3x | latch syn 1x / 2x / 3x | vs_bit syn 1x | ½x latch rec / syn |
|---|---|---|---|---|---|
| 1 | .965 | .992 / .984 / .933 | .968 / .967 / .953 | .978 | .954 / .960 |
| 2 | .951 | .977 / .991 / .958 | .967 / .965 / .957 | .974 | .911 / .870 |
| 3 | .961 | .987 / .997 / .957 | .968 / .967 / .958 | .978 | .942 / .949 |
| GIN=10, seed 1 | .980 | .998 / .996 / .965 | .973 / .971 / .962 | .983 | .971 / .964 (sign .49) |

The split works where the window did not. On recorded fatigue at 1x–2x the composed latch agrees with the hand latch on .977–.997 of ticks, and on synthetic lines .965–.968, just under the .98 ceiling the bit reaches with the hand comparators. **Against my pre-set bar (latch ≥ .97 at 1x–3x) it fails narrowly in all three seeds.** Synthetic lines miss by .002–.005 at 1x–2x, and 3x is weaker (.93–.96 recorded). I keep the bar as written and count this as **0/3 on the isolated bar**. The live test below is the stronger evidence. Gain 10 is sharper at 1x–3x but loses its sign at ½x (.49), so I kept gain 4.

### Meadow test (22:55)

`SEED=1|2|3 python decide/latch_eval.py` (defaults: boards hand and dial; latches hand, bit, `cmp:compare_g4_avg_s<k>`, none; densities ½x, 1x, 2x, 3x; worlds 9000–9255, the same in every arm). Raw: `decide/results/latch_eval_s<k>.json`. d = paired per-world difference in points against the bit with hand comparators, the arm being replaced. Means over the 3 seeds:

| board | m | hand latch | bit + hand comparators | bit + **trained comparators** | no latch |
|---|---|---|---|---|---|
| hand | ½x | 4.86 | 3.00 | 5.42 | 3.92 |
| hand | 1x | 8.59 | 8.33 | 8.33 | 7.58 |
| hand | 2x | 8.17 | 8.37 | 8.51 | 7.35 |
| hand | 3x | 7.97 | 7.74 | 8.34 | 7.18 |
| dial | ½x | 4.95 | 3.90 | 5.40 | 4.26 |
| dial | 1x | 7.80 | 8.28 | 7.61 | 6.83 |
| dial | 2x | 8.26 | 8.44 | 8.18 | 7.41 |
| dial | 3x | 7.55 | 7.96 | 8.13 | 6.96 |

Pooled over 1x–3x × 3 seeds (9 paired cells, 256 worlds each), difference against the bit with hand comparators:

| board | hand latch | trained comparators | no latch |
|---|---|---|---|
| hand selector | +0.10 ± 0.16 | **+0.25 ± 0.15** | −0.78 ± 0.16 |
| choice dial (toy default) | −0.36 ± 0.17 | **−0.25 ± 0.17** | −1.16 ± 0.17 |

Exhausted seconds at 1x–3x: trained 3.2–8.3, hand comparators 4.1–8.1, no latch 20–32.

**Reading.** In the live body the trained comparators are indistinguishable from the hand comparators: within ±0.25 points, about 1.5 standard errors, with opposite signs on the two boards. The hand latch itself differs from the bit by as much. The control shows the latch is doing work: without it the bug loses 0.8–1.2 points and is exhausted 4–6 times longer, 5–7 standard errors. So the hand set/reset rule can be retired at 1x–3x on this evidence. What is left in the latch by hand is the 3-tick power-on reset (the birth state) and the two thresholds .75 and .15, now constants on the comparator's second field, as the eye's gain is.

**At ½x** the bit with the hand comparators collapses on seed 2 (hand board −2.34 points, 91% starved), and the trained comparators do not (+4.80). The mean is 3.00 vs 5.42 (hand board) and 3.90 vs 5.40 (dial). I have not looked into why. One guess is that the hard ±1 writes drive the thinned bit into a state it cannot leave, where the comparator's softer ±.9 does not. The whole board is weak at ½x anyway (eyes, hold), so I make no ½x claim.

**Against the predictions.** Wrong about the first design: I expected one window cell to pass 3/3, and it failed 0/9. Right that the live board would tie (within ±0.3 points). Right that the no-latch control would lose on the rest side. Wrong that ½x would fail with the bit: the bit held at ½x in the isolated test, and the board's ½x loss comes from elsewhere.

**Evidence level.** Isolated part (sign, composed latch) on fixed inputs, plus a live body where resting changes the next fatigue, 3 part seeds × 3 densities × 256 fresh worlds × 2 boards. The 28 decision parts still record `held` as a hand scaffold in their metadata. I have left that unchanged until the lead is verified.

**Toy.** `docs/decide/` gets a third Memory button, "trained comparators" (latch `cmp`). JS matches Python within 1.6e-4 over 300 ticks for seeds 1–3 (`node decide/toy_test.js`, worst over all references). The default stays "trained ring bit" until the pool verifies the lead, because the replacement ties rather than wins.

**Lead** submitted to the verification pool (below). **Next target:** the hunger and fatigue drives (rank 2). The 28 parts' other hand inputs would then come from counted drives.
