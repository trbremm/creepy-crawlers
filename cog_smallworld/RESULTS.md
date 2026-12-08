# Small-world shortcuts: why did the shuffled sheet win? (2026-12-05)

**Question:** in the orientation school, the ordered time × order sheet (V4) lost to the same sheet with shuffled wiring (V6). Is that because shuffling shortens the paths from the input cells to the read-out cell?
**Answer: mostly yes.**
- Moving the read-out next to the inputs, with no shortcuts and no shuffle, recovers most of the shuffled sheet's advantage.
- Adding long-range links does too, and even 2 of them are enough.
- Extra local links help about half as much.
- Nothing here fixes extrapolation to stronger gravity.

**Code:** `smallworld.py` (imports `../cog_orient/orient.py`), `summarize.py`, `fig_hops.py`. The predictions in `PREDICTIONS.md` were written before any run.
**Setup:** the orientation school's final recipe (RULE_INIT=1.0, lr 3e-3, 3,000 steps, batch 128), seeds 0–2. That is 19 new runs, plus a V4 seed-0 re-run, all on a cloud CPU at about 15 min each.
**Reproducibility:** the V4 seed-0 re-run matches the stored result to 3 decimals on every exam. V4 and V6 are reused from `cog_orient/results`.

## Lobes
Every new lobe is V4's sheet (18 time × 3 order cells, 2 canals, one shared rule, 20 settles) plus one extra "shortcut" neighbour slot. That gives 5,553 weights, against 4,785 for V4.
- **S0:** the shortcut slot is empty.
- **S1, S5, S20:** 2, 9 or 35 random long-range links. This is 1%, 5% or 20% of the 174 lattice links, and each seed draws its own wiring.
- **S20loc:** 35 extra links, each within 2 lattice steps.
- **NEAR:** no extra links; the read-out is moved to cell (t=4, order=1), in the middle of the inputs.

"Hops" is the mean number of steps from the 8 input cells to the read-out cell, computed before training.

## Results

Error is the mean distance (lower is better). Ranges cover 3 seeds; "mean9" is the mean over the 9 exams.

| Lobe (n) | hops (per seed) | mean9 | steady | falls | shift3 | g2.5 | speed2 | steps80 | side | up | diag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V4 ordered sheet (cog_orient) (3) | 13.5 | 0.18–0.22 | 0.05–0.09 | 0.09–0.12 | 0.07–0.10 | 0.34–0.43 | 0.13–0.16 | 0.09–0.14 | 0.32–0.34 | 0.30–0.39 | 0.20–0.23 |
| V6 shuffled sheet (cog_orient) (3) | 3.1, 3.8, 3.5 | 0.11–0.13 | 0.02 | 0.06 | 0.04 | 0.25–0.29 | 0.06–0.07 | 0.05–0.06 | 0.17–0.22 | 0.18–0.21 | 0.15–0.18 |
| S0 sheet + empty shortcut slot (3) | 13.5 ×3 | 0.18–0.21 | 0.05 | 0.09 | 0.07 | 0.35–0.49 | 0.13–0.14 | 0.10–0.12 | 0.30–0.37 | 0.28–0.38 | 0.21–0.22 |
| S1 +2 long links (1%) (3) | 6.0, 11.5, 10.8 | 0.12–0.15 | 0.03–0.05 | 0.06–0.07 | 0.04–0.06 | 0.25–0.32 | 0.07–0.10 | 0.07–0.09 | 0.17–0.28 | 0.19–0.26 | 0.13–0.17 |
| S5 +9 long links (5%) (3) | 10.5, 6.9, 9.8 | 0.12–0.15 | 0.02–0.05 | 0.06–0.07 | 0.04–0.06 | 0.27–0.36 | 0.06–0.09 | 0.06–0.11 | 0.19–0.23 | 0.20–0.26 | 0.15–0.16 |
| S20 +35 long links (20%) (3) | 3.1, 4.9, 3.0 | 0.12–0.13 | 0.02 | 0.06 | 0.04 | 0.28 | 0.06–0.07 | 0.05–0.06 | 0.20–0.23 | 0.20–0.25 | 0.17–0.18 |
| S20loc +35 local links (3) | 10.5, 11.0, 11.2 | 0.15–0.16 | 0.04–0.05 | 0.07–0.09 | 0.05–0.07 | 0.32–0.35 | 0.10–0.11 | 0.08–0.10 | 0.21–0.27 | 0.23–0.25 | 0.16–0.18 |
| NEAR read-out next to inputs (3) | 3.0 ×3 | 0.12–0.15 | 0.02 | 0.06 | 0.04 | 0.27–0.31 | 0.07–0.09 | 0.06–0.07 | 0.21–0.30 | 0.20–0.32 | 0.17–0.20 |

Share of the V4 → V6 gap closed, using 3-seed means:

| | S0 | S1 | S5 | S20 | S20loc | NEAR |
|---|---|---|---|---|---|---|
| mean9 (0.196 → 0.118) | +6% | +80% | +77% | +91% | +58% | +70% |
| falls (0.099 → 0.056) | +23% | +80% | +81% | +100% | +44% | +100% |
| g2.5 (0.387 → 0.270) | −9% | +74% | +71% | +92% | +39% | +83% |

`fig_hops.png` plots error against hops, one dot per run.

## Findings
1. **Path length to the read-out is the main cause.**
   - NEAR keeps the ordered lattice and only moves where the answer is read. It closes 70% of the gap on mean9 and all of it on falls.
   - In the ordered sheet, the oldest input needs 17 of the 20 settles just to reach the read-out, which leaves almost no time to compute.
   - The shuffled sheet's win was not about losing the geometry. The geometry put the answer too far away.
2. **A few long links are enough.**
   - Two random long links (S1) close about 80% of the gap, and 35 links (S20) about 90–100%. That is the classic small-world curve: the first few shortcuts do most of the work.
3. **But it is not only the hop count.**
   - Among the 9 long-link runs, error barely tracks mean hops (Spearman rho 0.3).
   - For example, S1 seed 2 shortens the mean only from 13.5 to 10.8 hops, yet scores 0.119, as good as the shuffled sheet.
   - The 35 local links shorten the paths about as much (10.5–11.2 hops) but close only 44–58%.
   - So long-range links help beyond shortening the input-to-read-out path. They probably also carry information around the whole sheet: from the future cells back, and between the far ends.
   - Over all 15 shortcut-slot runs, rho is 0.81, but that comes mostly from S0 against the rest.
4. **No lobe extrapolates to stronger gravity.**
   - Every lobe's gravity 2.5 error is between 0.25 and 0.49, against 0.06–0.09 on falls.
   - Shortcuts fix trainability, not the magnitude problem.

## Predictions
| | Prediction | Outcome |
|---|---|---|
| P-SW0 | S0 within 20% of V4 | **Held** (mean9 0.191 against 0.196; falls 0.089 against 0.099) |
| P-SW1 | NEAR closes ≥ half the gap | **Held** (70% mean9, 100% falls) |
| P-SW2 | S20 closes ≥ half the gap | **Held** (91%, 100%) |
| P-SW3 | Local links close < a quarter | **Failed** (58%, 44%). They also shortened the paths, so this was not a clean "same wiring, same path" control. |
| P-SW4 | rho(hops, mean9) ≥ 0.6, and S1 seed 0 beats S1 seeds 1 and 2 | **Held overall** (rho 0.81). **Failed in detail:** S1 seed 0 (0.129) beats seed 1 (0.152) but not seed 2 (0.119), and rho is only 0.3 among the long-link runs. |
| P-SW5 | Every lobe ≥ 0.20 at g2.5 | **Held** (lowest 0.25) |

## What it means for the volumes
- **Design rule:** put the read-out close to where the evidence comes in, or add a handful of long links.
  - A local lattice with its read-out far away wastes most of its settles on transport.
  - This likely matters for the arena and tentacle volumes too, wherever a single read-out cell sits at one edge.
- **Cheap next checks:**
  - NEAR plus 2 long links (do the two effects add?);
  - more settles for the ordered V4 (R=40), to separate "not enough time to compute" from "too far to travel".

---

# Part 2: learned fold (2026-12-05, afternoon)

**Idea (owner):** this looks like DNA looping or protein folding. Keep the chain local and ordered, and let a few distant cells touch. Here, training chooses which ones.
**Code:** `fold.py`. The predictions in `PREDICTIONS_fold.md` were written before any run. The figure is `fig_fold.png` (`fig_fold.py`).

**Setup:**
- **LF:** the ordered sheet plus a soft, trainable contact map. Each cell picks one non-neighbour cell to read from, and the pick sharpens to one-hot as training goes on. Each contact has a gate, with an L1 cost of 1e-3 per gate.
- **F2 and F9:** retrained from scratch with only LF's top 2 or top 9 contacts, as hard links. They have the same budget as the random S1 (2 links) and S5 (9 links).
- 3 seeds, the same recipe as before, 9 runs in all.

## Results (mean over the 9 exams, per seed; 3-seed mean in bold)
| Lobe | seed 0 | seed 1 | seed 2 | mean | hops (per seed) |
|---|---|---|---|---|---|
| S1 random 2 links | 0.129 | 0.152 | 0.119 | **0.134** | 6.0, 11.5, 10.8 |
| **F2 learned 2 links** | 0.119 | 0.119 | 0.122 | **0.120** | 3.2, 2.8, 3.0 |
| S5 random 9 links | 0.149 | 0.119 | 0.139 | **0.136** | 10.5, 6.9, 9.8 |
| **F9 learned 9 links** | 0.124 | 0.124 | 0.117 | **0.122** | 3.1, 2.5, 2.8 |
| S20 random 35 links | 0.124 | 0.121 | 0.131 | **0.125** | 3.1, 4.9, 3.0 |
| LF soft fold (before retraining) | 0.131 | 0.131 | 0.122 | **0.128** | – |
| NEAR read-out moved | 0.122 | 0.149 | 0.153 | **0.141** | 3.0 |
| V6 fully shuffled | | | | **0.118** | 3.1, 3.8, 3.5 |
| S0 / V4 ordered | | | | **0.191 / 0.196** | 13.5 |

Every exam, with ranges over 3 seeds:

| Lobe | steady | falls | shift3 | g2.5 | speed2 | steps80 | side | up | diag |
|---|---|---|---|---|---|---|---|---|---|
| LF soft fold | 0.03 | 0.06 | 0.04 | 0.23–0.28 | 0.06–0.07 | 0.05–0.06 | 0.22–0.24 | 0.23–0.24 | 0.17–0.18 |
| F2 top-2 learned | 0.02 | 0.06 | 0.04 | 0.26–0.28 | 0.06–0.07 | 0.05–0.07 | 0.19–0.21 | 0.18–0.22 | 0.16–0.17 |
| F9 top-9 learned | 0.02 | 0.06 | 0.04 | 0.26–0.28 | 0.06 | 0.05–0.06 | 0.19–0.22 | 0.20–0.22 | 0.16–0.17 |

## Findings
1. **The fold learns to close the commute, and nothing else.**
   - In all 3 seeds, all 9 top contacts run from the input block (time 0–7) to the read-out end (time 13–17).
   - The two strongest contacts feed the read-out cell itself, or its neighbours, from inputs 4–5. That is the middle of the input block, the spot I had picked by hand for NEAR.
   - No loops formed elsewhere: none inside the future block and none between order layers (`fig_fold.png`).
2. **Two learned contacts are as good as full shuffling.**
   - F2 scores 0.120, against 0.118 for the shuffled sheet.
   - That beats 2 random links (0.134) and even 35 random links (0.125).
   - Mostly, placement removes the luck: learned runs span 0.119–0.122, random ones 0.119–0.152.
   - The best random seed is as good as learned. Learning simply finds that placement every time.
3. **More contacts add nothing:** F9 (0.122) is equal to F2.
4. **The open puzzle from part 1 shrinks, but does not vanish.**
   - The learned contacts are pure "commute" links, which supports path length as the explanation.
   - Yet NEAR has the same hop count (3.0) and scores worse (0.141), and varies more by seed.
   - One untested guess: a shortcut arrives on its own labelled input slot, so the shared rule can treat "far news" differently from neighbour chatter. NEAR's inputs all arrive through the ordinary neighbour slots.
5. **Still no extrapolation to stronger gravity:** 0.23–0.28 at gravity 2.5.
6. **The gates never opened fully.**
   - Every gate stayed between 0.25 and 0.29, and some rows stayed only partly sharp.
   - So the soft model ranks contacts only weakly. The hard retraining (F2, F9) is the clean test.

## Predictions
| | Prediction | Outcome |
|---|---|---|
| P-F1 | Learned beats random at the same budget | **Held:** F2 0.120 against S1 0.134; F9 0.122 against S5 0.136 |
| P-F2 | ≥ 6 of the top 9 contacts link inputs to the far end, in ≥ 2 of 3 seeds | **Held:** 9 of 9, in 3 of 3 |
| P-F3 | Top-9 hops ≤ 5 in every seed | **Held** (2.5–3.1) |
| P-F4 | Soft LF ≤ 0.13 | **Held on the 3-seed mean** (0.128). Two seeds were at 0.131. |
| P-F5 | g2.5 ≥ 0.20 everywhere | **Held** (lowest 0.23) |

## What it means
- **A volume can learn where its few long wires go.** Here it learned the obvious thing: wire the evidence straight to where the answer is read.
- **This is a cheap recipe for any local volume:** learn a soft fold briefly, keep the top 1–2 contacts, and retrain.
- **For the crawlers:** a leg or tentacle chain could learn which distant segments should "touch", without changing its body layout.
- **Next, to explain the NEAR gap:** NEAR with its nearby inputs also delivered through the shortcut slot. Does the labelled channel matter?

---

# Part 3: topology test (2026-12-06)

The predictions for parts 3 and 4 are in `PREDICTIONS_topology.md`, written before any run.

## Sheet follow-ups (3 seeds each, same recipe)
- **NEARS1:** NEAR's moved read-out, plus the same 2 random long links as S1 (same seeds, same wiring).
- **R40:** the ordered sheet with 40 settles instead of 20.

Mean error over the 9 exams, per seed:

| Lobe | seed 0 | seed 1 | seed 2 | mean | hops |
|---|---|---|---|---|---|
| S0 ordered, 20 settles | 0.175 | 0.209 | 0.190 | 0.191 | 13.5 |
| **R40 ordered, 40 settles** | 0.192 | 0.201 | 0.231 | **0.208** | 13.5 |
| NEAR read-out moved | 0.122 | 0.149 | 0.153 | 0.141 | 3.0 |
| **NEARS1 moved read-out + 2 random long links** | 0.131 | 0.122 | 0.108 | **0.120** | 3.0, 3.0, 2.8 |
| F2 learned 2 links | 0.119 | 0.119 | 0.122 | 0.120 | ~3 |
| V6 shuffled | | | | 0.118 | 3.1–3.8 |

Findings:
1. **Long links help beyond distance.**
   - On the moved read-out, the 2 random links do not shorten the input → read-out paths (3.0 hops, against 2.75–3.0 with the links).
   - Yet they cut the error from 0.141 to 0.120. That equals the learned fold and the shuffled sheet.
   - The gap to the shuffled sheet is now closed: NEARS1 is at 97% of it.
   - So two things add up: a short commute to the read-out, plus a few long links somewhere in the sheet.
2. **More time does not help the ordered sheet. It hurts.**
   - With 40 settles, the error got slightly worse: 0.208 against 0.191.
   - Gravity 2.5 got clearly worse: 0.42–0.45 against 0.35–0.49.
   - Every R40 seed began with a long stall: loss 2.5–7 for the first 200–1,000 steps, against about 0.05 once trained.
   - The problem is not too few settles to compute. A signal relayed through 10–17 cells is hard to train, and twice as many settles is harder still.
3. **Gravity 2.5 is still unsolved,** at 0.26–0.29 for NEARS1.

Predictions:

| | Prediction | Outcome |
|---|---|---|
| P-T1 | NEARS1 ≤ 0.130 | **Held** (0.120) |
| P-T2 | R40 ≤ 0.155 | **Failed** (0.208, worse than with 20 settles) |
| P-T3 | Neither beats F2 by more than 0.005 | **Held** (NEARS1 0.120 = F2) |

# Part 4: which fly-style parts does the reach-feel-grab arm use? (`walk/tentablate.py`)

Lesions at run time, with no retraining, on the three arms after ES (`walk/runs/tglue_es_{1,2,3}.pt`). Each arm is tested on the same 100 objects (seed 31000), on 16 segments (trained) and 24 (never trained). One standard error is about 5 points.

Raw results: `walk/results/feel/glue_ablate_{1,2,3}.json`.

| Volume | held 16 seg (s1 / s2 / s3) | drop | held 24 seg (s1 / s2 / s3) | drop | touched 16 seg |
|---|---|---|---|---|---|
| intact | 60% / 61% / 54% |  | 37% / 37% / 24% |  | 92% / 100% / 93% |
| no hubs | 9% / 3% / 12% | -51 / -58 / -42 | 8% / 0% / 9% | -29 / -37 / -15 | 62% / 91% / 78% |
| no long links | 43% / 58% / 36% | -17 / -3 / -18 | 25% / 35% / 12% | -12 / -2 / -12 | 99% / 100% / 73% |
| no broadcast transmitters | 17% / 20% / 0% | -43 / -41 / -54 | 7% / 22% / 0% | -30 / -15 / -24 | 92% / 88% / 50% |
| no eigen dial (gain forced to 1) | 44% / 39% / 0% | -16 / -22 / -54 | 29% / 32% / 1% | -8 / -5 / -23 | 90% / 99% / 32% |
| all four removed | 7% / 5% / 1% | -53 / -56 / -53 | 1% / 3% / 0% | -36 / -34 / -24 | 61% / 96% / 48% |

What the eigen dial actually does (`walk/tentdialprobe.py`, `glue_dialprobe.json`): the gain on the learned "curl" direction, averaged over 5 objects per size.

| Arm | 12 seg | 16 seg | 24 seg | range within an episode (5th–95th percentile, 16 seg) |
|---|---|---|---|---|
| seed 1 | 0.82 | 0.83 | 0.84 | 0.72–0.94 |
| seed 2 | 1.14 | 1.15 | 1.10 | 1.06–1.28 |
| seed 3 | 0.53 | 0.56 | 0.59 | 0.41–0.72 |

Findings:
1. **Every fly-style part is in use, and nothing is spare.**
   - Removing all four drops the arm to 1–7% held on 16 segments.
   - Each part on its own costs from 3 to 58 points.
2. **Hubs matter most** (one per 4 segments): −42 to −58 points on 16 segments.
   - Without them, the arm often doesn't even touch the object (62–91%, against 92–100% intact).
   - The middle layer is what turns local cells into one reaching arm.
3. **Broadcast transmitters are close behind:** −41 to −54.
   - Without them the arm still touches, but rarely holds. That fits their role as the arm-wide "switch from reach to wrap" signal.
4. **The long links are used, but unevenly:** −17, −3 and −18 points.
   - Their gate opened from 0.05 at the start to 0.28–0.35.
   - Two of three arms lean on these 4 links for a sixth of their success.
5. **The eigen dial is not a size knob.** It became a fixed, per-arm gain on the curl direction.
   - The gain is 0.83, 1.15 and 0.56 for the three arms, and barely changes between 12, 16 and 24 segments (≤ 0.05).
   - It moves more within an episode, driven by the transmitters (about ±0.15).
   - Forcing it back to 1 costs −16, −22 and −54 points. The more an arm had moved its gain away from 1, the more it loses: seed 3, at 0.56, collapses to 0%.
   - Removing it costs less on 24 segments than on 16. That is the opposite of a size knob.
6. **On 24 segments** every lesion costs a similar or smaller number of points, but from a lower base (24–37% intact).

Predictions:

| | Prediction | Outcome |
|---|---|---|
| P-A1 | Transmitters cost ≥ 15 points on 16 segments, 2 of 3 (and matter most) | **Held** on the threshold (−41 to −54, 3 of 3). **Wrong** on "most": hubs cost more in 2 of 3. |
| P-A2 | Hubs cost ≥ 10, 2 of 3 | **Held** (3 of 3) |
| P-A3 | Long links cost ≤ 5, 2 of 3 | **Failed** (1 of 3; −17 and −18 in the others) |
| P-A4 | Dial costs ≤ 5 on 16, and more on 24 than on 16 | **Failed** on both |
| P-A5 | All four removed: < 20% on 16, 3 of 3 | **Held** (7 / 5 / 1%) |

Caveat: a lesion shows what the trained arm relies on, not what each part would be worth had the arm been trained without it. That would take retraining (copying with 8 DAgger rounds, then ES) for each condition, roughly 1–2 hours per seed per condition.

## Together
- **The sheet and the arm point the same way:** a few long-range links and a layer of pooling (hubs and broadcast) carry a local volume.
  - In the sheet, a short commute and a few long links each help, and they add up.
  - In the arm, the hubs and the broadcast carry the most weight, and the long links matter in 2 of 3 arms.
- **The eigen dial needs a redesign** if it is meant to scale with size. As built, the volume used it as a constant gain.
  - One option: feed it only segment count and length, so it has to be a size knob.
  - Another: train on more arm sizes, so a constant gain stops being enough.
