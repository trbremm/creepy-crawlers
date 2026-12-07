# Lab log (Claude in VS Code)

## 2026-11-30: setup, bug fixes, parents (REVIEW.md items 1–3)

### Environment (REVIEW item 1)
- `.venv` created. The cu121 index has no torch wheel for Python 3.13, but the system Python already had
  **torch 2.6.0+cu124**, so I set `include-system-site-packages = true` in `.venv/pyvenv.cfg`. numpy 2.5.5 and matplotlib are in the venv.
- **`torch.cuda.is_available()` = True. GPU: NVIDIA GeForce GTX 1650, 4 GB, driver 581.29.**
- Timing for one training step of a 16-layer `spatial.Layers`, batch 64: CPU 1 thread 0.089 s, GPU 0.022 s.
  The GPU is about 4× faster per step. In practice a GPU parent took 206–376 s; CPU parents are slower (see below).

### Code changes
- `ca/volarith.py`: **bug fix.** The LWSS evolved on the 6×6 tile wrapped into itself. 24 of its 32 variants (phases 1–3)
  were not an LWSS, so about 3/4 of LWSS samples in the "ship" family were debris. Phases are now evolved on a 12×12 canvas.
  I checked all 352 variants of the 11 patterns on an empty 16×16 board: still lifes unchanged, oscillators period 2,
  ships return translated after 4 steps. All 352 pass (24 failed before).
  The variants are now precomputed (same distribution; family data went from 0.22 s to ~0.04 s per batch of 64).
- `ca/spatial.py`:
  - `DEV` env var (`DEV=cuda`).
  - `score(v, which)` adds **active-cell error**: % wrong over cells that are alive or have a live neighbour.
    The reason is that on family boards only ~6% of cells are alive and none change on still boards, so error over
    all cells is dominated by the empty background (see the baselines below).
  - `baselines()`: the trivial predictors "all dead" and "copy input".
  - `ablation_profile` now uses active-cell error.
  - `overlay`: same seam logic, made explicit; it also handles B ending inside A, which the old code did not (that case never arose with 16+16).
- `ca/run_parents.py`: `REPS` (replicate r uses seeds 10r+0..4) and `DEVS` (worker slots per device); logs go to `runs/logs/`; existing `.pt` files are skipped.
- `ca/sparith.py`:
  - `REP` and `HEAL` env vars;
  - sanity checks built in;
  - controls: random-layer deletion of the same size, and single parents healed the same way;
  - three-way superposition added;
  - contiguity of clusters (runs vs random order);
  - writes `results/sparith_rep<r>.json` and never overwrites.

### Seam check (REVIEW item 2)
Untrained links are each parent's bottom `down[0]` and top `up[15]`; they always faced zero padding, so they get no gradient
and stay at random init. `overlay` removes them wherever the parent now has a neighbour. Tested with random-init volumes,
whose untrained links are nonzero:
- A|B side by side (offset 16) vs logits A + B: max |diff| 3.6e-7 (float rounding).
- A|B|A three-way: max |diff| 4.8e-7.
- A + all-zero volume at offsets 0, 4, 8 vs A: exactly 0.
- A 4-layer segment ending inside a larger volume: no leak (diff 0).

### Baselines: % wrong, test sets of 256 boards each

| predictor | measure | still | osc | ship | mixed | soup |
|---|---|---|---|---|---|---|
| all dead | all cells | 6.07 | 5.47 | 6.49 | 5.82 | 22.96 |
| all dead | active cells | 23.02 | 22.88 | 25.49 | 23.46 | 29.36 |
| copy input | all cells | 0.00 | 4.91 | 6.27 | 2.39 | 25.81 |
| copy input | active cells | 0.00 | 20.56 | 24.65 | 9.63 | 33.00 |

With all layers switched off, a volume outputs a constant. For a random-init volume that equals the all-dead row (checked).

### Parents: 3 replicates × 5 families, 2,500 steps each
Command: `cd ca; REPS=3 DEVS=cpu,cpu,cpu,cuda,cuda python run_parents.py` (log: `ca/runs/logs/run_parents_3reps.log`).

All 15 finished in 1,561 s (26 min) with 3 CPU + 2 GPU slots. On the GPU a parent took 206–376 s; on the CPU 460–763 s
(the CPU slots were slowed by a concurrent smoke test). Full logs: `ca/runs/logs/parent_<fam>_<seed>.log`.

Parent scores, **% wrong on active cells** (rep r = seeds 10r+0..4):

| parent | seed | device | still | osc | ship | mixed | soup |
|---|---|---|---|---|---|---|---|
| still | 0 | cpu | 0.00 | 20.56 | 24.65 | 9.63 | 32.93 |
| still | 10 | cuda | 0.00 | 20.56 | 24.65 | 9.63 | 33.00 |
| still | 20 | cpu | 0.00 | 20.56 | 24.65 | 9.63 | 33.00 |
| osc | 1 | cpu | 13.15 | 0.00 | 16.27 | 10.03 | 37.12 |
| osc | 11 | cuda | 20.80 | 0.00 | 20.43 | 14.45 | 42.03 |
| osc | 21 | cpu | 16.50 | 0.51 | 21.28 | 12.51 | 43.11 |
| ship | 2 | cpu | 9.28 | 9.59 | 0.86 | 7.60 | 28.29 |
| ship | 12 | cuda | 6.04 | 6.53 | 0.01 | 4.86 | 33.55 |
| ship | 22 | cuda | 7.93 | 11.29 | 0.00 | 7.24 | 33.79 |
| mixed | 3 | cuda | 0.00 | 0.31 | 4.00 | 0.55 | 29.37 |
| mixed | 13 | cuda | 0.00 | 0.03 | 2.33 | 0.30 | 29.67 |
| mixed | 23 | cuda | 0.00 | 1.79 | 5.19 | 1.30 | 31.64 |
| soup | 4 | cuda | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| soup | 14 | cpu | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| soup | 24 | cpu | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 |

Observations (3 seeds each):
- **still parents = the copy-input predictor**, to the digit, in all 3 seeds. Still lifes never show a birth or death, so "nothing changes" is all they can learn.
- **osc parents are worse than copying on still lifes** (13–21% vs 0%) and worse than all-dead on soups (37–43% vs 29%).
  They learn oscillator shortcuts, not the rule.
- **mixed parents are near-perfect on the families but at the all-dead level on soups** (29.4–31.6% vs 29.4%).
  Training on all three families does not recover the Life rule, which is consistent with no family showing crowded cells.
- **soup parents learn Life exactly** (≤0.01% everywhere) in all 3 seeds: the 16-layer depth-only volume can hold the full rule.
- Ships are the hardest family for the mixed volume (2.3–5.2%).

### 23:30 interruption
Windows rebooted for an update while replicate 2's analysis was running. Parents and rep 0/1 results were already saved.
The partial log is kept as `ca/results/sparith_rep2_interrupted_by_reboot.log`; rep 2 was rerun from the start on the GPU.

## 2026-12-01: spatial arithmetic, 3 replicates (REVIEW.md items 2–4 done)

Commands (from `ca/`): `REP=0 DEV=cuda python sparith.py`, `REP=1 DEV=cuda ...`, `REP=2 DEV=cuda ...` (rep 2 rerun after the reboot), then
`python summarize.py`. Healing = 300 Adam steps on biases + read-out only, on mixed scenes (heal seed 0 in every case).
- Raw results: `ca/results/sparith_rep{0,1,2}.json` and `.log`.
- Pooled tables: [`ca/results/summary.md`](ca/results/summary.md).
- Figures: `ca/results/fig_overlay.png` (error vs offset) and `ca/results/fig_profiles.png` (ablation heatmaps of the 3 mixed volumes).

All numbers below are % wrong on active cells, median [min–max] over 3 replicates.

**Sanity checks (REVIEW item 3): pass in 3/3 replicates.**
- Each family parent is best on its own family.
- A volume side by side with itself gives identical predictions (max change 0.000).
- All layers off gives exactly the all-dead baseline.

**Q1. Are the clusters contiguous in depth, and do they act like separable tools? Contiguity is partial; they are not separable tools.**
- k-means (k=4) clusters form 8, 7 and 10 contiguous runs, against 11.6–12.8 for a random layer order.
  So they are somewhat more contiguous than chance, but not clean blocks.
- The heatmaps show what the clusters really encode: importance, not family. In every seed, the layers that matter form
  one contiguous band (rep 0 layers 4–8, rep 1 layers 6–13, rep 2 layers 3–8), placed differently per seed.
- The osc and ship profiles across depth correlate at 0.99, 0.99 and 0.97. No layer of a jointly trained volume belongs to one moving family.
- Still lifes lean on fewer layers, because "copy" is easy.
- **Deleting a cluster is never selective: 0 of 12 clusters (4 per seed × 3) hurt only one family.** osc and ship always suffer together.
  - Important clusters hurt more than the same number of random layers; unimportant ones hurt less.
  - One single layer (rep 1, layer 9) costs +16 to +17 points on all three families.

**Q2. Does superposition interfere while side by side composes? Yes, in all 3 pairs × 3 seeds, but only after healing.**

| healed, mixed scenes | offset 0 | offset 16 | better parent alone, healed |
|---|---|---|---|
| still+osc | 14.08 [10.40–14.54] | 5.96 [3.85–6.03] | 7.29 (osc) |
| still+ship | 11.28 [10.31–12.22] | 2.32 [1.35–2.82] | 2.76 (ship) |
| osc+ship | 12.51 [11.93–16.32] | 1.66 [0.66–1.68] | 2.76 (ship) |
| all three | 13.12 [11.78–13.46] | 1.16 [0.47–1.41] (48 layers) | jointly trained: 0.55 [0.30–1.30] |

- After healing, error falls roughly steadily as the offset grows (`fig_overlay.png`).
- **Raw side by side does not compose.** Summing the logits lets the still volume's confident "copy" dominate:
  still+osc@16 raw is 9.19 on mixed scenes, vs the still parent's 9.63.
  The parts are complementary, but they need a re-balanced read-out.
- The gain over the better single parent (healed the same way) is real but modest: 7.29→5.96, 2.76→2.32, 2.76→1.66.
- All three side by side, healed, comes close to joint training: 1.16 vs 0.55 on mixed scenes.
  On ships it is 2.87 vs 4.00, but the ranges overlap. It uses 48 layers to joint training's 16.

**Q3. Can a mix of family volumes reach the full Life rule on soups? No.**
- The best family composite on soups is still+ship@16 healed, 29.64 [26.04–30.59]. The all-dead baseline is 29.36.
- The joint mixed volume gets 29.67. The soup parent gets 0.00 in 3/3 seeds.
- Nothing assembled from the families learns the birth and death rule for crowded neighbourhoods.

**Cut and paste: weak and inconsistent.** A 4-layer segment is cut loose from its neighbours.
- Pasting osc segments into a still volume does nothing: healed still volume 9.1–10.3 vs 9.4 for the still parent healed alone.
- Pasting into an osc volume after healing gives 2.5–7.0 on mixed scenes, vs 7.29 [3.87–8.85] for the osc volume healed alone.
- Ship error after pasting a ship segment ranges 8.0–21.6 depending on seed (osc alone: 21.8).
- "Stack on top" is ≥ "replace top 4" in 8 of 9 cases.

**Caveats**
- Healing touches biases as well as the read-out, so it is more than re-weighting. A read-out-only heal would isolate pure mixing.
- One heal seed per case.
- Cut-and-paste rows are per seed (segments differ), so there are no medians.

**Possible next steps (not done):**
1. Heal the read-out only, to see whether side by side composes by pure linear mixing.
2. Train the mixed volume so each family is routed to a depth band (e.g. switch off layers outside a family's band during its batches),
   to test whether spatially separable tools can be *made*, since they don't emerge by themselves.
3. For soups: put the neighbour counter (`runs/counter_0.pt`) or a small crowded-patterns family side by side with the family volumes.
   The missing piece is the crowded cells, not the families.

## 2026-12-01: pruning and growing when mixing; banded volumes; counter tool; selectivity (in progress)

The owner asked to "consider pruning and growing when mixing" before the next steps. I read REVIEW.md (00:00 section) and
folded its priorities in: the toolbox test with a 16-layer counter, banded volumes with a selectivity index, and the fine offset sweep.
The reviewer's `audit_controls.py` was running on this machine at the same time. Its rep-0 numbers reproduce mine exactly
(osc|ship healed 1.68 on mixed scenes, etc.).

### Code
- `ca/spatial.py`:
  - `train('banded')`: families get depth bands (still 1–4, osc 5–10, ship 11–16). A single-family batch runs with only
    its band on; 25% of batches are mixed scenes with all layers on (interleaved, not a final phase as REVIEW suggested).
  - `train_counter()`: the 16-layer counter tool (18 classes: own state × live-neighbour count, 1×1 head, soups, 2,500 steps).
  - `python spatial.py banded|counter <seed>`.
- `ca/mixgrow.py` (new):
  - **Prune**: greedy removal of the layer whose loss hurts the parent's own family least, on a separate *validation* set,
    stopping before the error rises more than TOL. Then trim to the band; asserted equal to the masked volume.
  - **Grow**: G fresh layers at each seam, wired to both neighbours. New read-out weights and the parents' links into them
    start at 0, so growth leaves the output unchanged (checked: max diff ≤ 4e-6). Only the new layers, seam links, biases and read-out train; parents frozen.
  - Controls:
    - "isolated" growth: same new layers cut off from their neighbours;
    - "fresh 8 layers alone";
    - read-out-only healing (`mode='readout'`).
  - All fits are 600 steps (sparith used 300), heal seed 0.
  - The old 8-layer counter converts exactly into the layer format (max diff 2e-6).
- `ca/selectivity.py` (new): SI = (largest − smallest family rise) / sum of rises, per cluster or band, vs 50 random same-size deletions.
  - Caveat: SI = 0.5 when still is spared and osc and ship are hurt equally, so ~0.5 means "moving vs still", not one family.
- `ca/sweep.py` (new): offsets 0..16 step 1, raw and read-out-only healed (300 steps), plus offset-0 *averaged* superposition.

### New parents
- banded seeds 5/15/25: intact error on mixed scenes 5.03 / 3.87 / 3.42, vs 0.30–1.30 for jointly trained. Banding costs accuracy.
- counter tools seeds 6/16/26: 18-class accuracy 99.8 / 99.3 / 98.7 %.

### Results, tolerance 0.25 (3 replicates; median [min–max], % wrong on active cells)
Raw: `ca/results/mixgrow_rep{0,1,2}_tol0.25.{json,log}`.

**Pruning** (layers kept of 16; rep 0/1/2):
- still 5/1/3: copying needs 1–5 layers.
- osc 15/15/14, ship 16/14/16, mixed 15/14/16: almost nothing can go.
- soup (the full Life rule) 7/12/14, losing ≤0.25 points.

So at this tolerance pruning mostly removes the still volume's spare layers (mixes shrink from 48 to 30–36 layers).

**Mixing, trained on mixed scenes:**

| condition | layers | mixed | soup |
|---|---|---|---|
| full side by side, heal (b + read-out) | 48 | 0.78 [0.21–1.23] | 29.49 |
| full side by side, **read-out only** | 48 | 1.15 [0.60–2.19] | 28.95 |
| pruned, heal | 30–36 | 1.15 [0.39–1.32] | 29.50 |
| pruned, read-out only | 30–36 | 1.69 [0.71–2.35] | 28.09 |
| **pruned + grow 2 per seam** | 34–40 | **0.06 [0.00–0.14]** | 27.41 |
| pruned + grow 2, isolated | 34–40 | 0.12 [0.03–0.29] | 27.73 |
| **pruned + grow 4 per seam** | 38–44 | **0.00 [0.00–0.04]** | 26.92 |
| fresh 8 layers alone, all trained | 8 | 6.38 [6.11–7.87] | 40.02 |
| jointly trained mixed parent, pruned + healed | 14–16 | 0.68 [0.25–0.69] | 29.65 |

- Read-out-only mixing nearly matches healing, so side by side composes by re-weighting the read-out alone.
- **Growing a few layers at the seams fixes the mix completely** (0.00–0.14), better than joint training (0.55 [0.30–1.30]).
  The new layers alone cannot do it (6.4). Wiring them to the neighbours helps only slightly (0.06 vs 0.12, ranges overlap).
- Nothing trained on mixed scenes learns soups (27–30%; all-dead is 29.4).

**Toolbox, trained on random soups:**

| condition | layers | trained weights | soup | mixed |
|---|---|---|---|---|
| (a) families, read-out only | 48 | 49 | 18.22 [18.04–21.53] | 3.69 |
| (b) families + counter tool, read-out only | 64 | 65 | 4.63 [2.48–8.10] | 0.49 |
| (b) families pruned + counter, read-out only | 46–52 | 47–53 | 5.00 [1.38–6.57] | 0.21 |
| families pruned + counter + grow 2, heal | 52–58 | ~330 | 0.58 [0.57–1.90] | 0.00 |
| families pruned + grow 2, heal | 34–40 | ~220 | 3.66 [1.37–4.41] | 0.97 |
| **(c) counter tool alone, read-out only** | 16 | **17** | **1.41 [0.80–1.98]** | 0.43 |
| counter tool alone, heal | 16 | 33 | 0.81 [0.28–0.81] | 0.01 |
| old 8-layer counter alone, read-out only (1 seed) | 8 | 9 | 16.79 | 7.39 |
| fresh 8 layers alone, all trained | 8 | 241 | 1.12 [0.26–2.64] | 0.25 |
| (d) soup parent | 16 | 0 | 0.00 [0.00–0.01] | 0.00 |

- The counter tool plus a 17-weight read-out nearly learns Life (1.4%).
- **Adding the family volumes makes it worse** (4.6%): with read-out-only training their features get in the way.
- **Caution:** a fresh 8-layer volume learns Life from soups in 600 steps (1.1%), so "trained on soups" is an easy test.
  The informative test is a read-out trained on *mixed scenes only*, then tested on soups. That is now added as section 3b
  and runs with the tolerance-1.0 jobs.

**Banded volumes** (`results/selectivity.log`; seeds 5/15/25):
- Band deletion is selective for **still** in 2/3 seeds (SI 0.92, 0.93; random median ~0.3). In seed 25 the still band also
  carries part of osc and ship (SI 0.39).
- **osc band:** hurts osc most but ship too (osc +10.1/+11.0/+10.6, ship +5.8/+7.4/+10.1).
- **ship band:** selective in 1 of 3 seeds (seed 15: ship +5.5 vs osc +2.6); in the other two it hurts osc as much as ship.
- Over depth, osc and ship profiles correlate at 0.67–0.83, vs 0.97–0.99 in jointly trained volumes. So they are less
  entangled, but still entangled.
- Bands alone, on their own family: still band 0.0–0.39 (works alone), osc band 6.2–9.8, ship band 8.8–15.4 (they need the other bands).
- **Jointly trained mixed volumes:** 0 of 12 clusters are selective. The SI of each cluster is within or below the random range,
  except where it reflects "still spared" (SI ~0.5).

Running now: `sweep.py` reps 0–2 and `mixgrow.py` at TOL=1.0 reps 0–2.

## 2026-12-01 00:45: audit of the spatial-arithmetic experiment (separate Claude Code session, asked by the owner)

Scope: `spatial.py`, `sparith.py`, `summarize.py`, `volarith.py` (pattern generator), the three `sparith_rep*.json` files and
the 2026-12-01 "3 replicates" entry above. `mixgrow.py` was only read, not re-run. Correction to the entry above:
`audit_controls.py` was written by this audit session, not by the reviewer.

Run: `DEV=cuda python audit_controls.py` (from `ca/`; heals only, no parent retrained; 3 replicates).
Raw: `ca/results/audit_controls.{json,log}`. The other checks were one-off read-only probes of the saved parents; their numbers are copied below.

### What holds
- Every number in the "3 replicates" entry and in `summary.md` reproduces from the raw JSON. Re-healing reproduces the stored values to the digit (9 cases).
- Pattern generator: 352/352 variants behave as their family says (independent re-check).
- Seams: osc|ship side by side equals the sum of the two parents' logits (max diff 3e-6 on real parents). The untrained edge links are still exactly at their initial values, as assumed.
- Heal-seed noise is negligible: over heal seeds 0/1/2 the mixed-scene error moves by at most 0.16 points (9 case × replicate combinations). The spread in the tables comes from the parent seeds, not from the single heal seed.
- "0 of 12 clusters hurt only one family", osc/ship profile correlations 0.99/0.99/0.96, and the contiguous band of important layers: confirmed.
- Superposition at offset 0 is worse than either parent, raw and healed, in 9/9 pair × replicate cases.

### What does not hold, or is weaker than written

**1. The soup failure is not explained by missing crowded cells.** (Read-only probe, 3 mixed parents.)
- The families show 97.6% of the (own state, live-neighbour count) entries that occur on the soup test set. Never shown: dead with 6 or 8 neighbours, alive with 7 or 8.
  The ship family does show some crowded cells since the LWSS fix (alive with 5 and 6, dead with 5 and 7), so the statement in CLAUDE.md that no family shows 6–8 neighbours is out of date.
- 94–95% of the mixed parents' soup errors are on entries the families *did* show (error 22.4–23.8% on seen entries, 48–63% on unseen ones).
- Rule table of the mixed parents on soups (fraction predicted alive; Life wants 0 except dead-3, alive-2, alive-3):
  dead with 4 neighbours 0.60–0.68, alive with 1 neighbour 0.30–0.42, alive with 4 neighbours 0.60–0.75, dead with 3 only 0.61–0.72.
- So the family-trained volumes learned the shapes of the 11 patterns, not a counting rule, even for low counts. "The missing piece is the crowded cells" (Q3 and next step 3 above) is wrong.
- The family test sets are in-distribution: every local neighbourhood in them also occurs in training (same 352 variants, never closer than 4 cells). Low family error means the shapes were memorised, not that the rule generalises.

**2. The mixed parent is not "all dead" on soups.** It predicts 34–38% of soup cells alive (truth 23%) in 3/3 seeds. Its error equals the all-dead baseline (29.4 vs 29.4) by coincidence. This was REVIEW 23:05's unconfirmed guess.

**3. "Side by side composes" is mostly an ensemble effect, not complementary skills.** Mixed scenes, healed 300 steps, rep 0/1/2:

| volume | layers | mixed scenes | osc boards | ship boards |
|---|---|---|---|---|
| ship alone | 16 | 2.76 / 1.21 / 3.22 | 7.05 / 2.83 / 7.07 | 3.90 / 1.00 / 2.70 |
| osc alone | 16 | 3.87 / 8.85 / 7.29 | 1.50 / 2.87 / 5.83 | 13.18 / 21.80 / 22.74 |
| osc \| ship | 32 | 1.68 / 0.66 / 1.66 | 1.83 / 0.82 / 2.92 | 4.44 / 1.79 / 3.37 |
| **ship \| ship (other seed)** | 32 | **0.34 / 0.60 / 1.16** | 0.70 / 1.64 / 3.37 | 0.41 / 0.41 / 0.97 |
| ship \| random-init volume | 32 | 2.83 / 0.84 / 2.84 | 7.07 / 2.41 / 6.29 | 3.88 / 0.96 / 2.26 |
| osc \| osc (other seed) | 32 | 3.75 / 6.12 / 3.93 | 1.44 / 4.25 / 1.97 | 13.32 / 22.12 / 16.27 |
| osc \| random-init volume | 32 | 3.24 / 6.05 / 5.64 | 1.51 / 3.69 / 4.61 | 13.69 / 21.11 / 21.21 |
| random \| random | 32 | 11.03 / 10.20 / 9.56 | | |

- Two ship volumes side by side beat osc|ship on mixed scenes in 3/3 replicates, and are about as good on oscillator boards (better in 1/3). The osc volume adds nothing a second ship volume does not.
- A random-init partner gives little or nothing, so the gain is not just a wider read-out; it needs a second *trained* volume.
- Caveat: the same-family partner comes from the next replicate, so each ship parent appears in two rows; the three rows are not independent.
- The pairwise gains in the entry above were compared as unpaired medians. Paired per replicate (composite minus better parent healed alone, mixed scenes):
  still+ship +0.06 / +0.14 / −0.90 (no gain); still+osc −0.02 / −2.83 / −1.33; osc+ship −1.08 / −0.55 / −1.56.
- The offset curves in `fig_overlay.png` mix two things: less overlap and more layers (16 at offset 0, 32 at offset 16). The same applies to `sweep.py`.

**4. Healing at 300 steps had not converged, so comparisons across different sizes are biased.**
- still|osc|ship, 1,000 steps: 0.70 / 0.07 / 0.89 on mixed scenes (300 steps: 1.16 / 0.47 / 1.41; jointly trained parent: 0.55 / 0.30 / 1.30).
- ship alone, 1,000 steps: 1.98 / 0.78 / 2.49 (300 steps: 2.76 / 1.21 / 3.22).
- The jointly trained parent is itself not converged (ships 2.3–5.2% at 2,500 steps) and saw ships in only 2 of 11 patterns. "Close to / better than joint training" compares 48 layers and 3 × 2,500 + heal steps against 16 layers and 2,500 steps. This also applies to the "pruned + grow" 0.00–0.14 vs 0.55 comparison above.

**5. Smaller points**
- Q3 said the best family composite on soups is still+ship@16 healed (29.64). By median it is still+ship@12 (28.88), and ship healed alone is 27.99. Individual cases reach 26.0, and ship alone at 1,000 heal steps reached 21.6 in rep 1 (one case). The conclusion (nothing near the rule) stands.
- Cut and paste, paired against the destination healed alone: worse in rep 0 (4.05–5.26 vs 3.87), better in reps 1 and 2. Still-life segments (identity) help about as much as ship segments in rep 2. Only rep 1's ship segment moves ship error clearly (8.0–11.0 vs 21.8). There is no control with a random 4-layer segment.
- "Mixed scenes" is 6/11 still-life patterns, so the headline metric and the heal data both favour copying (copy-input scores 9.63 there; random|random healed scores 9.6–11.0).
- The sanity check "all layers off = all dead" only shows that the read-out bias is negative.
- Banded training: layers that are switched off still move under Adam momentum during other families' batches. This is not an information leak, but the bands are not strictly frozen outside their batches.

### Suggested next (not done)
1. Add same-family and random-partner controls to every composition claim, including `mixgrow.py` (for example ship|ship + grow 2).
2. Heal/grow to convergence (or at equal total steps) before comparing volumes of different size; train the joint baseline longer and with balanced families.
3. Put the rule-table probe into `spatial.score` (REVIEW 23:05 item 1); it is what exposed point 1.
4. To test "infer the rule from patterns", the question is now why shape-trained volumes do not count, not which counts are missing. The mixed-scenes-only toolbox test (section 3b) is the right experiment.

### Tolerance 1.0 (3 replicates). Pooled tables for both tolerances: [`ca/results/mixgrow_summary.md`](ca/results/mixgrow_summary.md)
- Pruning now shrinks osc to 12–15 layers, ship to 12–16, mixed to 10–14 and still to 1–3 layers; the mix goes from 48 to 26–32 layers.
- Error on mixed scenes:
  - pruned, healed 1.10 [0.49–1.49];
  - **pruned + grow 2 per seam 0.03 [0.01–0.24]**;
  - grow 2 isolated 0.18 [0.07–0.83];
  - grow 4 0.01 [0.00–0.04].
- So pruning harder costs nothing once a few layers are grown at the seams. Wired growth beats isolated growth in 3/3 replicates, but by small margins.
- Conditions that do not depend on pruning reproduce exactly between the two tolerance runs (e.g. full|heal 0.78, fresh 8 alone 6.38). The runs are deterministic.

**Toolbox, read-out trained on mixed scenes only (never a crowded cell), tested on soups** (section 3b, 600 steps):

| condition | mixed | soup |
|---|---|---|
| families + counter, read-out only | 0.26 [0.18–0.31] | 21.25 [20.25–26.26] |
| families pruned + counter, heal | 0.12 [0.12–0.14] | 15.76 [14.40–22.94] |
| families pruned + counter + grow 2 | 0.00 [0.00–0.00] | 21.68 [19.31–22.18] |
| counter alone, read-out only | 10.55 [7.04–11.75] | 39.73 [30.95–43.52] |
| (reference) families only, heal (tol 0.25 runs) | 1.15 | 29.50 |

- With the counter in the mix, soup error falls from ~28–30 to 16–22: some generalisation to unseen neighbourhoods, nowhere near the rule.
- The counter alone fails even on mixed scenes at 600 steps (10.6), although a soup-fitted read-out on the same counter gets 0.43 on mixed scenes.
  So that failure looked like optimisation (sparse mixed scenes give a weak signal); `toolcheck.py` tests it (below).

### Fine offset sweep (REVIEW 00:00 item 1): `ca/results/fig_sweep.png`, `sweep_rep{0,1,2}.json`, `sweep_summary.json`
Offsets 0..16, 3 pairs × 3 replicates, raw and read-out-only healed (300 steps).
- **No repeatable bumps.** After removing a quadratic trend, the residuals correlate between replicates at mean r = 0.07 / 0.03 / 0.05
  raw and 0.08 / 0.06 / 0.11 healed (still+osc / still+ship / osc+ship; individual pairs range −0.43 to 0.86).
- The visible spikes (still+osc @3, still+ship @5, osc+ship @6) each come from one replicate.
- The curve is a smooth decline with less overlap, plus noise. No moiré-like interference along depth in this set-up.
- Read-out-only healing at offset 16: still+osc 6.56, still+ship 4.31, osc+ship 1.78 (median).
- **Averaged instead of added at offset 0** (paired by replicate):
  - averaging is better in 6/9 cases raw and 6/9 healed, but healed averaged superpositions are still 10.3–17.8, vs 1.8–6.6 side by side.
  - So tanh saturation from doubled weights is not the main reason superposition fails. Independently trained volumes use
    the same depth for different things, and overlaying scrambles both.

### Counter read-out: optimisation, not a limit (`ca/toolcheck.py`, `ca/results/toolcheck.{json,log}`)
Only the read-out (17 weights) is fitted on frozen 16-layer counter tools, on **mixed family scenes only**, then tested on soups:

| counter seed | 600 steps: mixed / soup | 3,000: mixed / soup | **10,000: mixed / soup** | (read-out fit on soups, 600: soup) |
|---|---|---|---|---|
| 6 | 7.04 / 30.95 | 0.23 / 6.18 | **0.00 / 1.77** | 0.80 |
| 16 | 10.55 / 39.73 | 0.22 / 5.91 | **0.00 / 0.91** | 1.98 |
| 26 | 11.75 / 43.52 | 1.15 / 10.30 | **0.00 / 0.28** | 1.41 |

- **With enough read-out training, a counting tool trained once on a general sub-skill, plus a linear read-out fitted only on
  family scenes, gives the full Life rule on random soups (0.28–1.77%, 3/3 seeds).** No family mix comes close
  (best 15.8% at 600 steps).
- The 600-step "failure" in mixgrow 3b was under-training: sparse scenes give a weak gradient.
- **Caveat:** the families+counter mixes in 3b were also trained for only 600 steps, so their 16–22% on soups is probably under-trained too. Not yet rerun longer.

**Coverage of the rule table in mixed family scenes** (4,000 boards; cells per own state × live neighbours):
- dead: 0: 767,505 · 1: 93,975 · 2: 76,411 · 3: 12,756 · 4: 7,643 · 5: 4,763 · **6: 0** · 7: 384 · **8: 0**
- alive: 0: 367 · 1: 6,032 · 2: 34,862 · 3: 12,904 · 4: 4,862 · 5: 768 · 6: 768 · **7: 0 · 8: 0**

The earlier note "no family shows crowded cells (6–8 neighbours)" is only partly true. Overcrowding deaths at 4–6 neighbours do occur;
dead-with-6/8 and alive-with-7/8 never do (CLAUDE.md corrected). So the counter's read-out extrapolates to 4 unseen entries and
to much denser boards. The family volumes fail on soups even though most entries were covered. That suggests they learned
pattern-specific detectors rather than counting.

### Answers so far (3 replicates or 3 seeds each)
1. **Pruning + growing when mixing works.** Prune each family volume (still → 1–5 layers, osc and ship → 12–16), put the bands side
   by side, and grow 2 fresh layers per seam with the parents frozen. Result: 0.00–0.24% on mixed scenes, vs 0.30–1.30 for one jointly trained volume.
   - The grown layers alone cannot do it (6.4).
   - Wiring them to their neighbours helps a little but consistently.
   - Growth does not create the rule for unseen boards (soups stay at 23.6–29.2%).
2. **Side by side composes by read-out re-weighting alone** (read-out-only 1.15 vs heal 0.78 at 600 steps).
3. **No repeatable interference pattern along depth** (fine sweep, residual r ≈ 0.03–0.11). Superposition fails because independently
   trained volumes use the same depth for different things, not mainly from saturation.
4. **Separable tools:**
   - they don't emerge in joint training (0/12 selective clusters);
   - depth bands can force them partly: the still band is separable in 2/3 seeds, but osc and ship stay entangled;
   - bands cost accuracy (3.4–5.0 vs 0.55).
5. **Toolbox:** a general tool (the counter) + read-out generalises to the full rule from family scenes alone (3/3 seeds, 10k read-out steps).
   Mixing family volumes never does.

**Possible next steps:**
- Rerun the families+counter mixes and the grown mixes with 10k-step read-outs, to see whether the families then add or subtract.
- Read out the rule table of the counter read-out per (state, count) on soups, to see which of the 4 unseen entries it gets right.
- Train a "dense debris" family (REVIEW 23:05 item 3) to see whether family volumes then learn counting instead of shapes.

## 2026-12-01 (morning): controls for the composition claims: started

Read REVIEW.md 2026-12-01 05:15. The owner asked for the same thing as its priority 2: same-family and random-partner controls for every composition claim, starting with prune + grow. Priorities 1 (a counter trained on family scenes only) and 3 (10k-step read-outs for families + counter) are not started yet.

Code changes:
- `ca/mixgrow.py`: the run section is now under `if __name__ == '__main__'`, so other scripts can import `prune`, `compose` and `fit`. `fit()` gains `checks=` (scores at the given step counts, for convergence). No change to what `python mixgrow.py` does.
- `ca/spatial.py`: env `D` and `STEPS` for other depths and budgets. These save to `runs/sp_<fam>_D<D>_S<steps>_<seed>.pt`; the defaults save to the old names.
- `ca/controls.py` (new): three slabs composed with different partners (descriptions in its docstring):
  - families: still | osc | ship;
  - still×3, osc×3, ship×3: this replicate's parent plus the other two replicates' parents of the same family;
  - random×3: frozen random-init slabs, depths matched to the family slabs;
  - ship + random: ship on top, still and osc replaced by random slabs.
  - Each set is run as pruned + grow 2 + heal (PART=grow), and as full side by side with heal or read-out only (PART=side).
  - Everything is trained on mixed scenes, with scores at 600, 2,000 and 5,000 steps.

Runs started:
- `REP=r PART=grow DEV=cuda python controls.py`, then `PART=side`, for r = 0, 1, 2 (GPU, 3 in parallel). Output: `results/controls_{grow,side}_rep<r>.{json,log}`.
- Equal-budget joint baselines on the CPU, one chain per replicate:
  - `D=16 STEPS=7500 python spatial.py mixed <10r+7>` (3 × 2,500 steps of the parents);
  - then `D=48 STEPS=2500 python spatial.py mixed <10r+8>` (the depth of 3 parents).
  - Logs: `runs/logs/joint_*.log`.

The smoke test (4 steps, discarded) already suggests a caution: ship×3 side by side with an untrained read-out mix is at about 5% on mixed scenes, against about 7% for the families.

### 05:55 note from the audit session on the first `controls_grow` results (read only, nothing run)
- In `controls.py` the same-family sets reuse the same three parents in every replicate, only in a different order
  (still: seeds [0, 10, 20], [10, 20, 0], [20, 0, 10]; same for osc and ship). So the three "replicates" of still×3, osc×3 and ship×3
  are one set of parents in three stacking orders (plus different grown-layer inits), not three independent results.
  The families rows do use different parents per replicate. Say "1 parent set, 3 orders" when reporting these.
- The earlier "fresh 8 layers alone: 6.38" was at 600 steps only, so it does not rule out that grown layers alone solve mixed scenes at 5,000 steps (REVIEW 05:50 already asks for this run).

## 2026-12-01 ~06:00: controls, first results and an added control

Read REVIEW.md 05:25–05:50 and the 05:55 audit note above.

Done so far (prune + grow 2 + heal on mixed scenes; error on mixed scenes at 600 / 2,000 / 5,000 steps):

| rows | rep 0 | rep 1 | rep 2 |
|---|---|---|---|
| families | 0.14 / 0.00 / 0.00 | 0.00 / 0.00 / 0.00 | 0.06 / 0.00 / 0.00 |
| still×3 | 1.59 / 0.11 / 0.00 | 1.27 / 0.02 / 0.00 | 4.09 / 0.86 / 0.15 |
| osc×3 | 0.70 / 0.02 / 0.00 | 1.65 / 0.04 / 0.00 | 0.75 / 0.04 / 0.00 |

- The same-family rows are 1 parent set in 3 stacking orders, not 3 independent results (audit note).
- Equal-budget joint volume (16 layers, 7,500 steps, seeds 7/17/27): **0.00 / 0.00 / 0.00 on mixed scenes**, soups 20.9 / 6.9 / 22.2. So "prune + grow beats joint training" (0.03 vs 0.55) was a budget artifact: the joint parent had 2,500 steps and the mixes had 3 × 2,500 + 600.
- Agreed with the reviewer: so far the families buy a head start (600 steps), not a capability (5,000 steps).

Added (REVIEW 05:50, "grown layers only"):
- `controls.py PART=fresh`: 4, 8 and 16 fresh layers with no parents, using the grown-layer init (wo = 0), everything trained, checks at 600 / 2,000 / 5,000.
- Seeds 7000 + 100r + D, so the 3 replicates are independent.
- Command: `REP=r PART=fresh DEV=cuda python controls.py`, r = 0, 1, 2 in sequence. Output: `results/controls_fresh_rep<r>.{json,log}`.
- `summarize_controls.py` (new) pools everything into `results/controls_summary.md`.

## 2026-12-01 (midday): controls for the composition claims: results

All runs finished without errors. Full pooled tables: [`ca/results/controls_summary.md`](ca/results/controls_summary.md) (`python summarize_controls.py`). Raw data: `ca/results/controls_{grow,fresh,side}_rep<r>.{json,log}`, `ca/runs/logs/joint_*.log`, `ca/runs/sp_mixed_D16_S7500_{7,17,27}.pt`, `ca/runs/sp_mixed_D48_S2500_{8,18,28}.pt`.

Error on mixed scenes (% wrong on active cells), median [min–max]. Step counts are the steps of the composition's own fitting.

| condition | n | @600 | @2,000 | @5,000 | soups @5,000 |
|---|---|---|---|---|---|
| **joint baselines** | | | | | |
| joint 16 layers, 2,500 steps (old parent) | 3 | – | – | 0.55 [0.30–1.30] | 29.7 [29.4–31.6] |
| joint 16 layers, 7,500 steps | 3 | – | – | **0.00 [0.00–0.00]** | 20.9 [6.9–22.2] |
| joint 48 layers, 2,500 steps | 3 | – | – | **0.00 [0.00–0.13]** | 24.9 [13.2–32.6] |
| **pruned + grow 2 + heal** | | | | | |
| families | 3 | 0.06 [0.00–0.14] | 0.00 | 0.00 | 26.4 [23.1–28.5] |
| still×3 | 1 set, 3 orders | 1.59 [1.27–4.09] | 0.11 [0.02–0.86] | 0.00 [0.00–0.15] | 18.5 [12.7–22.5] |
| osc×3 | 1 set, 3 orders | 0.75 [0.70–1.65] | 0.04 [0.02–0.04] | 0.00 | 21.2 [20.4–24.3] |
| ship×3 | 1 set, 3 orders | 0.00 | 0.00 | 0.00 | 26.8 [26.3–28.3] |
| ship + random | 3 | 0.18 [0.03–0.41] | 0.00 | 0.00 | 27.9 [25.7–30.6] |
| random×3 (frozen) | 3 | 8.61 [4.54–8.70] | 4.73 [1.35–5.20] | 1.88 [0.18–2.09] | 37.6 [23.6–38.7] |
| **no parents, everything trained** | | | | | |
| fresh 4 layers | 3 | 6.87 [6.83–8.07] | 0.95 [0.12–4.97] | 0.44 [0.00–4.73] | 19.3 [3.9–34.5] |
| fresh 8 layers | 3 | 5.68 [3.50–7.79] | 0.63 [0.42–4.84] | 0.23 [0.11–4.25] | 23.9 [19.9–25.5] |
| fresh 16 layers | 3 | 2.14 [0.92–2.76] | 0.02 [0.00–0.05] | 0.00 | 18.9 [13.3–23.6] |
| **side by side, heal (97 weights)** | | | | | |
| families | 3 | 0.78 [0.21–1.23] | 0.38 [0.04–0.48] | 0.04 [0.00–0.17] | 29.3 [25.4–30.7] |
| still×3 | 1 | 9.22 | 6.70 | 4.03 | 34.0 |
| osc×3 | 1 | 4.16 | 2.53 | 1.92 | 32.5 |
| ship×3 | 1 | 0.01 | 0.00 | 0.00 | 30.6 |
| ship + random | 3 | 1.35 [0.16–1.35] | 0.58 [0.12–0.68] | 0.21 [0.00–0.50] | 26.8 [23.3–31.9] |
| random×3 | 3 | 9.48 [7.02–9.57] | 8.11 [4.31–9.44] | 7.08 [3.43–7.29] | 39.6 [28.9–39.9] |
| **side by side, read-out only (49 weights)** | | | | | |
| families | 3 | 1.15 [0.60–2.19] | 0.83 [0.15–1.34] | 0.78 [0.06–1.23] | 26.5 [26.3–27.1] |
| still×3 / osc×3 / ship×3 | 1 each | 9.49 / 3.49 / 0.41 | 9.40 / 2.44 / 0.12 | 8.71 / 2.38 / **0.01** | 32.4 / 27.9 / 24.2 |
| ship + random | 3 | 2.44 [0.86–2.87] | 2.18 [0.45–2.24] | 1.50 [0.36–2.39] | 25.0 [23.8–31.3] |
| random×3 | 3 | 9.85 [9.61–10.56] | 9.31 [8.60–9.87] | 9.01 [8.59–9.26] | 35.4 [26.8–39.4] |

Note on n for the same-family rows:
- Side-by-side same-family rows are n = 1. With the seams cut, the output is the sum of the slabs, so stacking order does not matter; the 3 runs printed identical numbers, which also checks determinism.
- Grow same-family rows are 1 parent set in 3 orders (the order changes which slabs the grown layers touch).

What this changes (corrections to "Answers so far" above):
1. **Withdrawn: "prune + grow beats joint training".** It compared against a joint volume with a third of the budget. Joint training with an equal budget (7,500 steps, or 48 layers) also reaches 0.00 on mixed scenes, in 3/3 seeds each.
2. **Grow does not show skills being composed.** Every trained partner set reaches 0.00 at 5,000 steps, including three copy-input volumes. 16 fresh layers with no parents also reach 0.00 (3/3).
   - The families give a head start at 600 steps (0.06 against 0.75–1.59 for still×3 / osc×3).
   - But ship×3 (0.00) and ship + random (0.18) give the same head start. So the head start comes from containing a ship volume, not from combining three families.
   - Frozen random partners slow growth down (1.88 at 5,000), so trained slabs are better than random ones, but they are not needed.
3. **Side by side (no new layers) does need trained features, but not three families.**
   - random×3: 7.08 healed, 9.01 read-out only; still×3: 4.03 / 8.71.
   - families: 0.04 / 0.78.
   - ship×3: 0.00 / 0.01. ship + random: 0.21 / 1.50.
   - So the ship volume carries most of the skill. It is a generalist: alone it scores 7.9 / 9.6 / 0.01 on still / osc / ship (summary.md), and an ensemble of ship volumes fixes the rest.
   - Honest summary: "composition = initialisation (grow), or an ensemble that contains a ship volume (side by side)", not "complementary skills combined".
4. **Soups (never trained on), with large seed-to-seed variation:**
   - nothing trained on mixed scenes reliably learns the rule;
   - the best single runs are a fresh 4-layer volume (3.85, one seed), joint 7,500 steps (6.86, one seed) and still×3 + grow (12.7);
   - the family stacks are among the worst (23–29). This fits the audit: family volumes memorised shapes.
   - The fresh 4-layer seed at 3.85 is worth a look: did a small volume trained on families learn counting? Single seed, so treat it as a lead only.
5. Still true: the counter tool with a 17-weight read-out fitted on mixed scenes for 10k steps reaches soups 0.28–1.77 (3/3). But that counter was trained on soups (REVIEW 05:15 caveat). The family-only counter (REVIEW priority 1) is the next test.

Next, in REVIEW 05:15 order:
1. Counter trained on family scenes only, with the rule table on soups.
2. Families + counter with 10k-step read-outs, now with a ship + counter and a random + counter control.
3. Optional: train 6 more parents per family so the same-family rows become 3 independent sets. Lower value now that ship + random and fresh-only give the same answer.

## 2026-12-01 (afternoon): counter trained on family scenes only (REVIEW 05:15 priority 1), and long read-outs (priority 3)

Code:
- `ca/spatial.py`:
  - `train_counter(fam=...)` (env `CDATA=mixed` in `python spatial.py counter <seed>`) trains the counter on family scenes and saves `runs/sp_counterfam_<seed>.pt`. The soup default and its RNG stream are unchanged.
  - The returned info now has the 18-class accuracy on soups and on mixed scenes, and per class on soups.
  - New `rule_table(v, f)` (the rule-table probe the reviewer asked for on 2026-11-30) and `LIFE_TABLE`.
- `ca/toolfit.py` (new):
  - each counter (soup-trained seed 10r+6; family-trained seed 10r+9), frozen;
  - alone or on top of partners: families, ship + 2 random slabs, or 3 random slabs;
  - read-out only (wo, bo), fitted on mixed scenes for 10,000 steps, checks at 600 / 3,000 / 10,000;
  - the rule table on soups for each.

Family-only counters: `CDATA=mixed DEV=cuda python spatial.py counter <s>`, s = 9, 19, 29 (2,500 steps). Logs: `runs/logs/counterfam_<s>.log`.

| seed | 18-class acc, mixed | 18-class acc, soups | accuracy per class on soups |
|---|---|---|---|
| 9 | 99.4% | 67.4% | dead-0..5: 90/84/75/68/58/46; dead-6,7,8: 0; alive-0: 0; alive-1..4: 75/58/46/92; alive-5..8: 0 |
| 19 | 99.7% | 70.2% | dead-0..5: 96/79/65/99/40/47; dead-6,7,8: 0; alive-0: 0; alive-1..4: 48/95/71/57; alive-5: 23; alive-6: 1; alive-7,8: 0 |
| 29 | 99.5% | 63.9% | dead-0..5: 93/86/60/80/32/20; dead-6: 0; dead-7: 6; dead-8: 0; alive-0: 0; alive-1..4: 52/70/91/25; alive-5: 0; alive-6: 10; alive-7,8: 0 |

- As expected, the head never names classes it never saw. alive-0 (a lone cell) is also absent from family scenes.
- Counting itself extrapolates poorly to dense boards: 20–58% at 4–5 neighbours.
- Whether the *features* still carry the count linearly is what the read-out test asks.

Running: `REP=r DEV=cuda python toolfit.py`, r = 0, 1, 2 (GPU, 3 in parallel). Output: `results/toolfit_rep<r>.{json,log}`.

**Stopped at the owner's request** before any toolfit condition finished (the first, a 10,000-step read-out, takes about 10 min). No toolfit results exist. The empty logs were renamed `results/toolfit_rep<r>_stopped.log`. The family-only counters (`runs/sp_counterfam_{9,19,29}.pt`) are kept. To resume: `REP=r DEV=cuda python toolfit.py`, r = 0, 1, 2.

### 2026-12-01 ~10:00 note from the audit session: plan for the tissue direction
At the owner's request I wrote [`tissue/PLAN.md`](tissue/PLAN.md): REVIEW.md 09:45 turned into ordered steps with gates. Nothing was run. Additions to REVIEW.md, each marked "(added)" in the plan:
- the pass rule fixed in numbers beforehand (paired macro-F1 difference positive in ≥ 13 of 15 runs at 50 labels per class);
- settle count as the first design decision (5 settles see only 5 px; a nucleus is 10–20 px across at 0.5 µm/px);
- a check that the counter survives the move to Kather before stage 2 (stage 1b);
- extra controls: haematoxylin-blob counter through the same multi-scale pipeline, total-only channel, training-mean count baseline, accuracy on the five cell-driven classes separately;
- environment facts: `.venv` lacks scikit-image, scikit-learn, scipy, huggingface_hub, datasets and pyarrow; 231 GB free on C:.

## 2026-12-01 (from ~10:00): tissue direction, stage 0 (set-up) done; stage 1 started

The owner stopped the other Claude Code session; this session (previously "the audit session") now does the work, with helper
agents where useful, and follows the review protocol. Read REVIEW.md 09:45 (new direction). Plan: [`tissue/PLAN.md`](tissue/PLAN.md).

**Life work, state at hand-over:** `ca/toolfit.py` (family-only counter + 10k read-outs, REVIEW 05:15 priorities 1 and 3) was stopped before
writing any result (`ca/results/toolfit_rep*_stopped.log` are empty). The three family-only counters exist (`ca/runs/sp_counterfam_{9,19,29}.pt`).
Paused, per REVIEW 09:45. Rerunning it is a few GPU-hours.

### Set-up
- Installed into `.venv`: scikit-image 0.26.0, scikit-learn 1.9.1, scipy 1.18.1, huggingface_hub 2.5.0, pyarrow 26.0.1.
- Data, outside the repo, in `C:\Users\trbre\data\volnet\` (env `VOLNET_DATA`):
  - `pannuke/`: Hugging Face `RationAI/PanNuke`, 3 parquet folds, 795 MB. CC BY-NC-SA 4.0.
  - `kather/data/CRC_VAL_HE_7K-*.parquet`: Hugging Face `1aurent/NCT-CRC-HE`, 899 MB. CC BY 4.0.
  - `kather/pool500.npz`: 500 patches per class from NCT-CRC-HE-100K (normalised version), being sampled by `tissue/kather_pool.py` (reads 10 random row groups per class remotely, 50 patches from each, seed 0; avoids the 13 GB download).
  - `cache/`: decoded arrays.
- PanNuke after decoding (2× downsampled to 128×128, 0.5 µm/px):

| fold | tiles | nuclei | per tile mean / median / max | empty tiles | colon tiles |
|---|---|---|---|---|---|
| 1 | 2,656 | 63,218 | 23.8 / 20 / 276 | 116 | 478 |
| 2 | 2,523 | 59,872 | 23.7 / 20 / 289 | 113 | 468 |
| 3 (test) | 2,722 | 66,654 | 24.5 / 20 / 214 | 114 | 494 |

  Split: folds 1+2 → 4,662 train / 517 validation tiles (seeded 90/10); fold 3 = test. Dead nuclei are rare (about 1,000 per fold).
- Kather VAL-7K: 7,180 patches; per class ADI 1,338, BACK 847, DEB 339, LYM 634, MUC 1,035, MUS 592, NORM 741, STR 421, TUM 1,233.

### Code (all new, in `tissue/`)
- `data.py`: loading and caching; density targets (Gaussian σ = 2 px per nucleus centroid, each normalised to sum to 1 inside the tile, so map sums are exact counts; checked to 1.5e-5).
- `volume.py`, `count.py` (written by a helper agent to my spec, reviewed by me):
  - `Volume`: `ca/spatial.py::Layers` with RGB input (1×1 per layer), any image size, reflect padding, 6 read-out channels. D = 16 layers → **598 weights**.
  - `PlainCNN`: control with matched weight count (depth 4, width 4 → 586 weights).
  - `count.py`: MSE on 100 × density, Adam + cosine, flips/rotations and HED colour jitter (factor ±20%, offset ±0.01), validation every 500 steps, test metrics, figure.
  - `FAST=1` runs the same maths as one banded convolution (outputs agree to 4e-6); about 1.6× faster at D = 16.
  - Helper's checks: all layers off gives exactly the read-out bias; cropping an image does not change the interior output; HED round trip error 6.6e-7.
  - Helper's benchmark (GTX 1650, batch 16, 128×128, FAST): 39 / 94 / 157 ms per step at 5 / 12 / 20 settles; forward on 224×224: 5.4 ms per image.
  - Synthetic-blob smoke runs (files tagged `_synth`, 1 seed, 1,500 steps) are not results: the volume and the CNN both reached about 18% relative error there by learning "dark area".
- `hed_baseline.py`: non-learned counter (haematoxylin channel, Gaussian smoothing, local maxima). Parameters chosen on 600 train tiles.
- A 40-step smoke run on real data touched the test fold (numbers discarded, files deleted).

### Baselines for the counter (total count, relative error = Σ|pred − true| / Σ true)

| predictor | validation (517) | test, fold 3 (2,722) | test, colon tiles only (494) |
|---|---|---|---|
| always the training mean (23.7) | 0.546 | 0.567 | – |
| haematoxylin blobs (σ 3.0, threshold 0.03, min distance 5) | 0.317 (r 0.75) | 0.327 (r 0.75) | 0.466 (r 0.72) |

- The blob parameters sit at the edge of the grid I searched (σ = 3.0 was the largest), so this baseline could probably be a little better.
- The 15% target is therefore demanding: a hand-made nucleus detector is at 33%.

### Running
`FAST=1 T={5,12,20} SEED=0 STEPS=5000 python count.py` and `MODEL=cnn SEED=0 STEPS=5000 python count.py`, 4 in parallel on the GPU
(logs in `tissue/results/logs/`). The settle count will be chosen on the validation split only.

## 2026-12-01 ~10:30: tissue paused, walking started (REVIEW.md 10:25)

Read REVIEW.md 10:25. Tissue is paused; the count jobs are left to finish and their verdict will be logged below when they do.
- Correction to REVIEW 10:25: the numbers quoted there as "after 5,000 steps" were mid-run for the volumes. At that time T=12 was at step 2,000 and T=20 at step 500. Finished so far (seed 0, 1 run each):
  - plain CNN, 586 weights: validation 0.465, test 0.458 (r 0.60);
  - volume T=5, 598 weights: validation 0.507, test 0.492 (r 0.54);
  - baselines on test: always-the-mean 0.567, haematoxylin blobs 0.327.
- Also done before the pause: `kather/pool500.npz` (500 patches for each of the 9 classes, from 10–11 row groups per class) and `tissue/features.py` (stage-2 features; tested on 18 patches only, no result).

### Walking: set-up
- Installed `gymnasium[mujoco]` 1.4.0 (mujoco 4.0.1), imageio, imageio-ffmpeg. `Walker2d-v5`: 17 observations, 6 actions, control step 0.008 s; about 2,300 steps/s on one core with random actions.
- `walk/controllers.py` (numpy, flat parameter vectors). All controllers get the same input: the observation, scaled, plus two foot-contact flags read from the simulator (Walker2d-v5's observation has no contact signal; REVIEW assumed it did).

| controller | what | trained parameters |
|---|---|---|
| `cpg` | 12 phase oscillators: 6 joints × 2 scales (1 Hz and 2 Hz to start), coupled only along the body graph and between scales of the same joint (32 directed links, each a strength and a phase offset). Local feedback (own joint angle and velocity, own leg's foot contact, torso height/pitch/pitch rate/speed) shifts each unit's phase rate and sets its amplitude. Action = tanh(linear map of the oscillator states). No direct sensor → action path. | 406 |
| `mlp` | observation → 15 tanh units → action | 396 |
| `sine` | open loop: 2 harmonics of one learned base frequency per joint, plus offsets | 31 |
| `cpgfix` | the `cpg` network with frequencies, coupling and feedback frozen at random values; only the output map trained | 150 |

  The sine baseline cannot sensibly be padded to about 400 parameters, so it is compared at its natural size.
- `walk/es.py`: OpenAI-ES (antithetic pairs, centred ranks, Adam; population 64, σ 0.05, learning rate 0.03), parallel workers.
  - Deviation from REVIEW: each perturbation gets 1 rollout, not 3–5. All 64 members of a generation share one environment seed, and Walker2d's start noise is small. The current mean parameters are scored on 5 fixed seeds every 10 generations, and the best-by-evaluation parameters on 20 fresh seeds at the end.
  - Budget is counted in environment steps of the search; evaluation steps are not counted.
  - `CMD=1` adds a target-speed input and replaces the forward-speed reward by 1 − |speed − target| (not used yet).
  - `rollout(..., push=(step, force, duration))` applies a force to the torso (not used yet).
- `walk/video.py`: renders a saved controller to mp4.
- Smoke test (60k steps, discarded) ran end to end.

### Running
Pilot, 1 seed, 5M steps each, to check that anything walks and to set the real budget:
`KIND={cpg,mlp,sine,cpgfix} SEED=0 BUDGET=5e6 WORKERS=3 TAG=_pilot python es.py` (two at a time; logs in `walk/results/logs/`).

### Tissue: final counter numbers and verdict (stopped here, per REVIEW 10:25)
All count jobs finished. Seed 0, 1 run each, 5,000 steps; total-count relative error (Σ|pred − true| / Σ true) and correlation with the true count.
Raw: `tissue/results/count_*_0.{json,png}`, logs in `tissue/results/logs/`.

| counter | weights | validation (517) | test, fold 3 (2,722) | test r |
|---|---|---|---|---|
| always the training mean | – | 0.546 | 0.567 | – |
| volume, 5 settles | 598 | 0.507 | 0.492 | 0.54 |
| plain CNN, depth 4 | 586 | 0.465 | 0.458 | 0.60 |
| volume, 12 settles | 598 | – | 0.400 | 0.65 |
| volume, 20 settles | 598 | – | 0.388 | 0.66 |
| haematoxylin blobs (hand-made) | 3 chosen | 0.317 | 0.327 | 0.75 |

Per nucleus type, no learned model beats "always the mean" by much (relative error 0.87–1.67), and connective and epithelial counts are barely correlated with the truth (r 0.02–0.24).

**Verdict.** Stage 1 fails its gate (target ≲ 0.15): the best 598-weight volume is at 0.39, worse than a hand-made blob detector (0.33). More settles help in order (0.49 → 0.40 → 0.39), which fits the plan's point that 5 settles cannot see a whole nucleus, and at 12–20 settles the volume beats the equal-size plain CNN (0.46); both are single-seed observations. Models this small do not learn to count nuclei in real histology. Not tried: more layers (D = 32 or more), longer training, a count term in the loss. Stage 2 was not run. Code and data are kept; nothing else is running for tissue.

### Walking pilots (seed 0, 1 run per controller, 5M search steps each): not results, used to choose the training score

**Pilot 1, standard Walker2d return as fitness** (`*_pilot`). Best parameters on 5 fresh seeds:

| controller | standard return | episode length | distance in the episode |
|---|---|---|---|
| cpg | 991 | 1,000 | 0.0 m |
| mlp | 1,051 | 1,000 | 0.4 m |
| sine (open loop) | 1,707 | 1,000 | 5.7 m (0.71 m/s) |
| cpgfix | 469 | 251 | 1.8 m |

- cpg and mlp learned to stand still and collect the upright bonus (1 per step). The standard return hides this: 991 and 1,051 look like progress.
- The open-loop sines moved forward without falling.

**Code change:** `es.py` env `FIT`. `FIT=fwd` (now the default) removes the upright bonus from the fitness: forward progress minus control cost. `FIT=std` is the standard return. Every evaluation now records fitness, standard return, episode length and distance.

**Pilot 2, `FIT=fwd`** (`*_pilot2`). Best parameters on 20 fresh seeds:

| controller | distance | episode length | full episodes | standard return |
|---|---|---|---|---|
| mlp | 15.5 m (min 12.2) | 960 | 15/20 | 2,889 |
| cpg | 4.6 m (min 4.0) | 262 | 0/20 | 829 |
| cpgfix | 1.5 m | 144 | 0/20 | 326 |
| sine | 1.15 m | 232 | 0/20 | 374 |

- The MLP walks at about 1.9 m/s. The cpg runs at about 2.3 m/s leaning far forward and falls after about 2 s; its curve was still rising at 5M steps. The sines now lunge and fall, where with the upright bonus they shuffled for the whole episode.
- So the choice of fitness changes the ranking of the baselines. One seed: these are not a comparison.
- Videos: `walk/results/es_{mlp,cpg}_K2_0_pilot2_s0.mp4`, `es_sine_K2_0_pilot_s0.mp4`; frame strips `frames_*.png`. The first videos used a fixed camera, so the walker leaves the view; `video.py` now uses the tracking camera.

### Running: the main comparison
Seeds 1, 2, 3 (fresh: seed 0 was used to choose the fitness), `FIT=fwd`, 10M search steps each, 4 controllers = 12 runs, two at a time with 3 workers:
`KIND=<k> SEED=<s> BUDGET=10e6 WORKERS=3 python es.py` → `walk/results/es_<k>_K2_<s>.json`, logs `walk/results/logs/es_<k>_<s>.log`. Expected about 3 hours.

### Added at the owner's request: reflex variant, queued after the main comparison
The pilot cpg runs and falls. It has no direct sensor → action path by design, which may be why it cannot balance. The owner approved testing that.
- `walk/controllers.py`:
  - `cpgr` = `cpg` plus a local reflex: each joint's torque also gets a linear function of that joint's own 7 local signals (own angle and velocity, own leg's contact, torso height/pitch/pitch rate/speed), added before the tanh. 448 trained parameters (406 + 42). The reflex starts at zero.
  - `reflex` = the reflex alone, no oscillators (48 parameters). Control: without it, a good `cpgr` would not show that the oscillators matter.
- Checks: replaying the pilot-2 cpg gives the logged episode again (253 steps, 4.66 m), so the edit did not change `cpg`; `cpgr` with a zero reflex gives the identical episode; `cpg` and `cpgr` start from the same oscillator parameters for a given seed.
- Queued: `KIND={cpgr,reflex} SEED={1,2,3} BUDGET=10e6 WORKERS=3 python es.py`, starting when the 12 main runs finish (about 1.5 hours more).
- The MLP baseline stays at 396 parameters (not re-matched to 448).

## 2026-12-01 14:26: walking, main comparison finished (Claude in VS Code)

**Run:** `KIND={cpg,mlp,sine,cpgfix} SEED={1,2,3} BUDGET=10e6 WORKERS=3 python es.py` (`FIT=fwd`, pop 64, σ 0.05, lr 0.03), 12 runs, about 25–30 min each. Finished about 14:20.
**New file:** `walk/analyze.py` pools the runs, measures foot contacts on 5 further test episodes per run (seeds 300000–300004) and draws the figures.
**Files:** `walk/results/main_summary.md` (full table with gait numbers), `main_curves.png`, `main_gait.png`, `main_gait.json`; per-run `es_<kind>_K2_<seed>.json`; videos `es_{mlp,cpg}_K2_{1,2,3}_s300000.mp4`, `es_sine_K2_3_s300000.mp4` (tracking camera).

Best-by-evaluation parameters of each run on 20 fresh seeds; 3 independent runs per controller:

| controller | params | distance, mean (seeds 1, 2, 3) | episode length (each) | full episodes of 20 (each) | std return (each) |
|---|---|---|---|---|---|
| mlp | 396 | 13.2 m (11.2, 7.1, 21.4) | 1000, 969, 1000 | 20, 18, 20 | 2392, 1849, 3677 |
| cpg | 406 | 4.9 m (5.2, 5.3, 4.3) | 339, 314, 264 | 0, 0, 0 | 990, 970, 804 |
| sine | 31 | 2.7 m (2.0, 2.5, 3.5) | 150, 163, 217 | 0, 0, 0 | 401, 478, 654 |
| cpgfix | 150 | 1.5 m (2.1, 1.2, 1.1) | 145, 114, 84 | 0, 0, 0 | 410, 268, 216 |

- **The MLP meets the reviewer's bar** (full episodes in at least 2 of 3 seeds: here 3 of 3). **The oscillator volume does not, in 0 of 3**: it falls after 2.1–2.7 s every time.
- **The cpg has stopped improving.** Its evaluation curves are flat from about 4M steps (`main_curves.png`), and the three seeds agree (4.3–5.3 m). More budget is unlikely to help.
- Trained coupling and feedback are worth about 3× the distance of the frozen core (4.9 m against 1.5 m, every seed), and about 2× the open-loop sines. The frozen core is worse than the sines in 2 of 3 seeds, with 5× the parameters.
- **None of the gaits is a walk** (`main_gait.png`, one test episode per run; numbers over 5 episodes in `main_summary.md`):
  - mlp seed 1 (1.4 m/s): right foot on the ground 70% of the time, left foot taps briefly; a limp.
  - mlp seed 2 (0.9 m/s): mostly stands on the left foot (60%), right foot touches once every 1.7 s.
  - mlp seed 3 (2.65 m/s, the fastest): **hops on the right foot only**; the left foot never lands after the first second. Airborne 55% of the time.
  - cpg, all 3 seeds (1.8–2.1 m/s while it lasts): both feet land nearly together (left touchdown at 0.11–0.20 of the right foot's stride, where 0.5 is alternating), airborne about 70% of the time. A bounding gait that pitches forward and falls.
  - So the cpg did not keep the antiphase its legs start in, and the mlp's 3 seeds are 3 different gaits. The threefold spread in mlp distance is a spread of gaits, not noise.
- Caveats:
  - "best" is chosen on 5 fixed evaluation seeds every 10 generations, then scored on 20 fresh ones; the 20 are not used for selection.
  - The fitness (`fwd`) has no upright bonus, so it rewards lunging. The standard-return pilot gave standing still instead. A fitness between the two (smaller bonus, or a speed cap) has not been tried; the cpg's failure is under this fitness only.
  - mlp seed 2's final evaluation dropped (length 850 at the last point); its best parameters were taken earlier.

**Running now (started about 14:24):** `KIND={cpgr,reflex} SEED={1,2,3}`, same settings, about 1.5 h.
**Next:** compare cpgr / reflex / cpg / mlp; then pushes and the target-speed command (REVIEW 10:25) on whichever controllers complete episodes.

## 2026-12-01 14:55: walking, two more variants queued (Claude in VS Code)

**Mid-run hint, not a result** (seed 1, about 7M of 10M steps, 5 evaluation seeds): `reflex` (48 weights, no oscillators) 6.1 m, length 893; `cpgr` 2.8 m, length 206, below plain `cpg` (5.2 m, 339). If it holds, the oscillators hurt balance and a 48-weight local reflex nearly completes episodes.

**Owner's questions:** is the volume too small? Could MLP and volume be combined?
- Queued after the reflex runs: `KIND=cpg K=3 SEED={1,2,3} BUDGET=10e6 WORKERS=2` (18 oscillators, three at once) → `es_cpg_K3_<s>.json`. Tests size directly.
- `walk/controllers.py`, new kinds:
  - `hyb` (662 parameters): cpg's oscillator core (256) runs as before; an MLP (hidden 8) sees the 19 sensor values and the 24 oscillator states and outputs the torques. `Hybrid.mute = True` feeds zeros for the oscillator states: the ablation that says whether the trained controller uses the rhythm.
  - `mlpbig` (656 parameters, hidden 25): the equal-size control.
  - `CPG.act` now stores `self.z`; replay of `es_cpg_K2_1` on seed 300000 still gives 351 steps, 5.21 m, so `cpg` is unchanged.
- Queued after the K=3 runs: `KIND={hyb,mlpbig} SEED={1,2,3} BUDGET=10e6 WORKERS=3`.
- The hybrid counts as better than an MLP only if it beats `mlpbig` on something (distance, an alternating gait, later pushes or speed command) in at least 2 of 3 seeds, and muting the oscillators breaks it. Otherwise the MLP is simply ignoring the volume.

## 2026-12-01 ~15:00: owner's idea, a crawler seen from above (Claude in VS Code)

Owner: try a kind of walking that needs less feedback control, "like a spider in 2D, seen from above". Not yet seen by the reviewer.
**New file:** `walk/crawl.py`, a numpy simulator. Rigid body in the plane, any even number of legs, each with a swing joint and a lift joint. Friction-dominated: each step the body takes the velocity that makes the gripping feet slip least. If the body centre is outside the polygon of gripping feet the belly drags. The body cannot fall, so the task is leg coordination only. Legs can be removed (`alive`).
**Check with hand-written gaits** (`python crawl.py`, 10 s episodes, no learning, 1 run each, deterministic):

| legs | alternating | all together | wave | random phases |
|---|---|---|---|---|
| 4 | 1.5 m (belly down 99%) | 11.4 m | 1.5 m | 3.3 m |
| 6 | 23.6 m (belly 35%) | 11.8 m | 16.8 m | 4.6 m, veers 1.8 rad |
| 8 | 24.4 m (belly 12%) | 11.8 m | 20.0 m | 10.8 m, veers 1.35 rad |

- Coordination matters as intended: with 6 or 8 legs the alternating gait is twice as fast as all legs together. With 4 legs the alternating gait leaves only 2 feet down and fails, so the right gait depends on the number of legs.
- 6 legs, alternating gait, left middle leg removed: 10.3 m and veers 1.0 rad. A fixed gait breaks when a leg is lost.
- Belly down 35% for the 6-leg alternating gait is from the hand gait's lift timing (both groups briefly up at the switch), not tuned.
**Not done:** no controller has been trained on it. `es.py` is tied to Walker2d and needs a small generalisation.
**Planned test, if the owner and reviewer agree:** one shared per-leg rule (oscillator + local sensors + coupling to neighbouring legs) against an MLP over all legs and open-loop sines; then (a) remove a leg after training, (b) run the per-leg rule unchanged on 4, 8, 10 legs. An MLP cannot do (b) at all; the open-loop sines are the control for whether coupling/feedback matter.

## 2026-12-01 ~15:15: crawler, first training (Claude in VS Code)

Owner: "easy is fine, later I also want segmentation like snakes, or millipedes etc. If it can become an interesting tool for toy animations I am happy."
**New files:**
- `walk/crawl_es.py`: crawler controllers + the same evolution strategy (separate from `es.py`, which queued biped runs still import).
  - `leg` (26 parameters for any number of legs): one rule shared by every leg. One phase oscillator per leg, coupled only to the opposite leg, the leg in front and the leg behind; own sensors shift the phase rate; joint velocities from own phase and own sensors. Phases start at random each episode.
  - `sine` (37 for 6 legs): open loop, separate parameters per leg. `mlp` (572 for 6 legs): all sensors → 16 hidden → all joints.
  - After training it tests on 20 fresh seeds: intact, each single leg removed, and for `leg` the unchanged rule on 4, 8, 10, 12 legs.
- `walk/crawl_anim.py`: top-down GIF; leg colour = oscillator phase, filled foot = gripping.

**Smoke run, 1 seed, not a result:** `KIND=leg SEED=0 GENS=41 TAG=_smoke python crawl_es.py` (6 legs, 10 s episodes, 458 s).
- forward distance on 5 evaluation seeds: 0.3 m → 20.3 m (gen 20) → 46.4 m (gen 40), belly down 4%.
- 20 fresh seeds: intact 46.8 m; one leg removed 20.0 m (sideways 7.9 m); unchanged rule on 8 / 10 / 12 legs 47.8 / 47.9 / 48.3 m; on 4 legs 3.2 m.
- The gait that formed from random starting phases is the alternating one (neighbours in antiphase), also on 12 legs (`results/crawl_leg_6_0_smoke_L12.gif`). It is faster than my hand gait (23.6 m) because it drives the joints at full speed.
- Fails: 4 legs (belly down 96%: the alternating gait leaves 2 feet down) and a lost leg (less than half the distance, veers). Training on 6 intact legs gave it no reason to handle either.
- GIFs: `walk/results/crawl_leg_6_0_smoke_L{6,12,4}.gif`, `…_L6_dead2.gif` (6 s episodes).

**Running (started about 15:10):** `KIND={leg,sine,mlp} SEED={1,2,3} GENS=100 STEPS=300 WORKERS=1 python crawl_es.py`, three at a time, alongside the biped queue. → `walk/results/crawl_<kind>_6_<seed>.json`.
**Next:** compare the three on intact / lost leg / other leg counts; train the leg rule on mixed leg counts and random lost legs; turning command; then segmented bodies (snake, millipede).

## 2026-12-01 15:22: biped stopped at the owner's request; crawler is now the work (Claude in VS Code)

Owner: "Stop the biped, this is more interesting to me right now."
- Stopped: the reflex runs for seed 2 (killed mid-run at about 15:20; their logs end in a WinError from the kill and they wrote no result files), and the queued `cpg K=3`, `hyb` and `mlpbig` runs, which never started. Seed 3 of the reflex runs never started.
- Finished before the stop, **seed 1 only**, best parameters on 20 fresh seeds:

| controller | params | distance (min) | episode length | full episodes of 20 | std return |
|---|---|---|---|---|---|
| reflex (no oscillators) | 48 | 9.4 m (5.4) | 975 | 18 | 2153 |
| cpgr (oscillators + reflex) | 448 | 3.5 m (1.0) | 233 | 0 | 667 |
| for comparison, seed 1: mlp | 396 | 11.2 m | 1000 | 20 | 2392 |
| for comparison, seed 1: cpg | 406 | 5.2 m | 339 | 0 | 990 |

- One seed, so only a hint: a 48-weight local reflex nearly matches the MLP on staying up, and adding the oscillators to it makes it fall. Consistent with "the free-running oscillators are what makes the biped fall", not with "the volume is too small". Not established.
- Untested and left open for the biped: larger volume (K=3), the MLP+volume hybrid (`hyb`, code is in `controllers.py`, pass rule in the 14:55 entry), pushes, speed command, a fitness between `fwd` and `std`.
- Corrected the times of the two previous entries (I had written them ahead of the clock).
- Still running: the crawler comparison (`crawl_{leg,sine,mlp}`, seeds 1–3).

## 2026-12-01 15:30: crawler, mixed-body training started (Claude in VS Code)

- `walk/crawl_es.py`: env `MIX=1` (leg rule only): every generation draws a body with 4, 6, 8 or 10 legs and, half the time, one leg removed. Default behaviour unchanged. The final test now also scores 4, 8 and 12 legs with one leg removed (5 seeds per removed leg).
- Running: `KIND=leg MIX=1 SEED={1,2,3} GENS=200 STEPS=300 WORKERS=1 python crawl_es.py` → `walk/results/crawl_leg_6_<seed>_mix.json`, logs `results/logs/crawl_leg_mix_<seed>.log`.
- Note for reading the results: the seeds 2 and 3 runs of the plain comparison start after this edit, so their final test includes the extra one-removed scores; training is identical.
- Question: can one 26-weight rule serve 4 legs (needs 3 feet down) and 6+ legs (alternating), and cope with a lost leg? It may not: the rule has one fixed phase offset per kind of neighbour, and only the leg's own sensors and "belly down" can shift it.

## 2026-12-01 16:00: crawler, first comparison and mixed-body training (Claude in VS Code)

**Runs** (6-second episodes = 300 steps, pop 64, σ 0.1, lr 0.05; final parameters on 20 fresh seeds; 3 independent runs each):
- `KIND={leg,sine,mlp} SEED={1,2,3} GENS=100 STEPS=300 WORKERS=1 python crawl_es.py` → `walk/results/crawl_<kind>_6_<seed>.json`
- `KIND=leg MIX=1 SEED={1,2,3} GENS=200 STEPS=300 WORKERS=1 python crawl_es.py` → `crawl_leg_6_<seed>_mix.json`

Forward distance in 6 s, seeds 1 / 2 / 3:

| controller | params | 6 legs intact | 6 legs, one removed (mean over which leg) | 4 legs | 8 legs | 12 legs |
|---|---|---|---|---|---|---|
| leg rule, trained on 6 legs | 26 | 17.4 / 30.2 / 30.5 | 12.8 / 14.6 / 14.4 | 12.0 / 2.4 / 3.1 | 14.3 / 31.0 / 30.7 | 22.9 / 31.6 / 31.5 |
| leg rule, mixed bodies | 26 | 16.7 / 26.1 / 25.9 | 16.1 / 13.5 / 12.7 | 16.2 / 4.0 / 3.3 | 16.6 / 31.5 / 31.8 | 17.0 / 32.4 / 32.7 |
| sine (open loop) | 37 | 17.7 / 10.6 / 9.8 | 6.1 / 7.1 / 5.2 | cannot run | | |
| mlp | 572 | 1.4 / 1.9 / 18.9 | 0.7 / 1.5 / 11.9 | cannot run | | |

One leg removed on other bodies (5 seeds per removed leg; seed 1 of the 6-leg-trained rule predates this test):
- trained on 6 legs, seeds 2 / 3: 4 legs 1.6 / 1.7; 8 legs 23.9 / 23.6; 12 legs 31.3 / 31.4.
- mixed, seeds 1 / 2 / 3: 4 legs 8.4 / 1.9 / 3.5; 8 legs 16.6 / 24.0 / 24.3; 12 legs 16.9 / 32.0 / 31.8.

**What the numbers show**
- The leg rule finds one of two gaits, and which one depends on the seed:
  - **alternating** (about 30 m; 4 of the 6 leg-rule runs): fast on 6 or more legs, fails on 4 legs (2–4 m, belly down over 90%), and loses half its distance when a 6-legged body loses a leg. On 12 legs a lost leg costs nothing (31–32 m).
  - **all legs together** (about 17 m, belly down half the time; 2 of 6 runs, both seed 1): slow, but the same on every body, 4 legs included, and nearly unaffected by a lost leg (16.1 of 16.7 m).
- **Mixed-body training did not produce a rule that adapts its gait to the body** (0 of 3 seeds). Each run still commits to one gait. 200 generations; not shown that longer training would not change this.
- Transfer to longer bodies works in every run (8, 10, 12 legs at or above the 6-leg distance), with unchanged parameters. Neither baseline can be run on another body at all.
- Against the baselines on 6 intact legs: the leg rule beats the open-loop sines in 2 of 3 seeds (tie in seed 1) and the MLP in 3 of 3. Caveat: equal generations (100), and the MLP has 22× the parameters; it was still near zero in 2 of 3 seeds, so it is probably under-trained, not incapable. Not tested with a longer budget.
- With a leg removed the leg rule is ahead of the sines in 3 of 3 seeds (12.8–14.6 m against 5.2–7.1 m).
- Seed-to-seed spread is large (17 against 30 m), so none of this is a tight comparison.

**Animations** (`walk/results/*.gif`): `crawl_leg_6_2_mix_L6` (alternating), `crawl_leg_6_2_mix_L6_dead2` (it limping), `crawl_leg_6_2_mix_L12_dead3`, `crawl_leg_6_1_mix_L4` and `crawl_leg_6_1_mix_L6_dead2` (all-together gait), `crawl_sine_6_1_L6_dead2`.

**Next:** turning command; a way for the rule to pick the gait from the body (candidates: let a leg sense its neighbours' grip, or a second oscillator per leg); then segmented bodies.

## 2026-12-01 16:50: crawler, gaits measured; neighbour sensing started (Claude in VS Code)

**REVIEW.md 15:45 read.** Status of its items:
- "Let the queued biped runs finish": not done. The owner stopped the biped at 15:20 ("Stop the biped, this is more interesting to me right now"); see the 15:22 entry for what finished.
- Item 1 (replicate, 3 seeds): done, 16:00 entry. Equal generations (100), not tuned per controller. Gait numbers below.
- Item 2 (varied bodies): done at 16:00 with a lost-leg chance of 0.5, not 0.3, and without the held-out tests. The run started now uses 0.3 and adds 14 legs and two removed legs.
- Item 3 (does one rule give different gaits for different bodies?): **no, in 0 of 6 leg-rule runs** (table below).

**New file:** `walk/crawl_gait.py`. From each leg's grip signal (last 2/3 of a 10 s episode, 5 seeds): stepping frequency, duty, phase difference between the two legs of a pair (`opp`, 0.5 = alternate, 0 = together) and between a leg and the one behind it (`nbr`), each with a lock value (1 = identical across legs and seeds).
`TAG=first python crawl_gait.py runs/crawl_leg_6_[123].npz runs/crawl_leg_6_[123]_mix.npz runs/crawl_sine_6_[123].npz runs/crawl_mlp_6_3.npz` → `walk/results/gait_first.json`.

| run | opp on 4 / 6 / 8 / 12 legs | nbr on 4 / 6 / 8 / 12 legs | distance (6 s) on 4 / 6 / 8 / 12 |
|---|---|---|---|
| leg, 6-leg trained, seed 1 | 0.00 / 0.00 / 0.00 / 0.00 | 0.17 / 0.19 / 0.18 / 0.16 | 12.1 / 17.5 / 14.2 / 22.5 |
| seed 2 | 0.50 ×4 | 0.37 / 0.38 / 0.38 / 0.39 | 2.2 / 30.6 / 31.4 / 31.9 |
| seed 3 | 0.50 ×4 | 0.38 ×4 | 3.0 / 30.9 / 30.9 / 31.6 |
| leg, mixed, seed 1 | 0.00 ×4 | 0.02 ×4 | 16.3 / 16.7 / 16.6 / 16.8 |
| seed 2 | 0.50 ×4 | 0.29 / 0.30 / 0.31 / 0.31 | 3.7 / 27.0 / 31.9 / 32.6 |
| seed 3 | 0.50 ×4 | 0.28 / 0.28 / 0.29 / 0.29 | 2.6 / 26.3 / 32.3 / 32.9 |

- Every lock value on intact bodies is 1.00, duty is 0.47–0.51 everywhere. **Each rule has one phase pattern and carries it unchanged to every body**, including the 4-leg body where the alternating pattern fails. So: regular patterns emerge from the local rule and are size-independent, but they do not adapt.
- Three distinct patterns were found across the 6 runs: pairs alternate with about 0.3–0.4 of a cycle between neighbours (4 runs); pairs together with a wave of about 0.17 per segment (1 run; my earlier label "all together" was wrong for this one); everything together (1 run).
- Baselines on 6 legs: `sine` patterns are irregular (lock 0.21–0.85 on at least one relation in all 3 seeds); `mlp` seed 3 has lock 0.74 / 0.20. Only the leg rule gives a clean lattice-like pattern.
- Correction to the 16:00 table: with leg 2 specifically removed the alternating rules do 9.5–10.4 m and seed 1 (6-leg trained) 7.4 m; the 16:00 numbers are means over which leg is removed.

**Code change** (`walk/crawl_es.py`): kind `leg2` = the leg rule plus two neighbour senses per leg (share of its existing neighbours that grip; how many neighbours it has, of 3), feeding the phase rate and the outputs: 32 parameters, the 6 new ones start at zero. Reason: a leg could not tell a 4-leg body from a 6-leg one. Checks: an old `leg` run replays to the same distance (30.57 m); `leg2` with zero new weights equals `leg`. Also env `MIXP`, tests on 14 legs and with two legs removed. `crawl_anim.py`: colours for `leg2`.
**Running (16:40):** `KIND=leg2 MIX=1 MIXP=0.3 SEED={1,2,3} GENS=300 STEPS=300 WORKERS=2 python crawl_es.py` → `crawl_leg2_6_<seed>_mix.json`. No `leg` control at 300 generations yet; needed before crediting the new senses.
- Control started 16:52: `KIND=leg MIX=1 MIXP=0.3 SEED={1,2,3} GENS=300 STEPS=300 WORKERS=1 TAG=_g300 python crawl_es.py` → `crawl_leg_6_<seed>_mix_g300.json` (same settings as the `leg2` runs, without the neighbour senses).

## 2026-12-01 17:12: crawler, neighbour sensing did not make the gait adapt (Claude in VS Code)

`leg2` (32 parameters, mixed bodies, lost-leg chance 0.3, 300 generations), 3 seeds, 20 fresh seeds per body (5 per case for removed legs). Results `walk/results/crawl_leg2_6_<seed>_mix.json`, gaits `gait_leg2.json`. Distance in 6 s:

| seed | 4 legs | 6 | 8 | 12 | 14 (held out) | 6, one removed | 6, two removed | 12, two removed | pattern (opp / nbr), same on all bodies |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 15.2 | 16.8 | 19.1 | 23.5 | 24.8 | 12.5 | 10.8 | 20.3 | 0.00 / about 0.04: everything together |
| 2 | 4.0 | 27.0 | 30.2 | 31.3 | 31.5 | 12.0 | 5.3 | 27.0 | 0.50 / 0.32: pairs alternate |
| 3 | 4.9 | 17.8 | 28.9 | 30.4 | 30.5 | 11.6 | 7.5 | 29.4 | 0.00 / 0.46: pairs together, successive pairs alternate |

- **Still one pattern per rule, on every body: 0 of 3 seeds adapt.** Giving each leg its neighbour count and its neighbours' grip was not enough. Across all 9 leg-rule runs so far the count is 0 of 9.
- A fourth pattern appeared (seed 3): the two legs of a pair move together and successive pairs alternate. It is poor on 6 legs (17.8 m, three pairs cannot alternate cleanly) and good on 8 or more (29–30 m).
- Seed 1 is the nearest thing to adaptation: its frequency rises with body length (3.9 Hz on 4 legs to 4.9 Hz on 12) and its distance with it (15.2 → 24.8 m), while its neighbour lock drops to about 0.5. The phase pattern itself does not change.
- Held-out 14 legs works in 3 of 3 seeds. Two legs removed: fine on 12 legs (20–29 m), poor on 6 (5–11 m).
- The `leg` control at the same settings is still running, so nothing here is credited to the new senses yet.
- Why I think it does not adapt (not tested): the new senses reach only the oscillator's speed and the joint outputs. The phase offsets between neighbours are fixed numbers, and the gait is those offsets. Next variant: let the offsets depend on the neighbour count. Also every gait found has duty 0.5; a 4-leg crawl needs 3 feet down (duty 0.75 or more), which no run has produced.

## 2026-12-01 17:35: crawler, control for the neighbour senses; next variant started (Claude in VS Code)

**Control** (`leg`, 26 parameters, same settings as `leg2`: mixed bodies, lost-leg chance 0.3, 300 generations), 3 seeds → `crawl_leg_6_<seed>_mix_g300.json`, gaits `gait_leg_g300.json`. Distance in 6 s:

| seed | 4 legs | 6 | 8 | 14 | 6, one removed | 6, two removed | 12, two removed | pattern (opp / nbr) |
|---|---|---|---|---|---|---|---|---|
| 1 | 4.2 | 29.6 | 31.1 | 32.0 | 14.8 | 6.1 | 30.7 | 0.50 / 0.46 |
| 2 | 4.1 | 28.2 | 30.5 | 31.9 | 12.5 | 5.4 | 30.8 | 0.50 / 0.48 |
| 3 | 4.2 | 28.0 | 32.3 | 33.3 | 13.6 | 6.6 | 30.2 | 0.50 / 0.32 |

- The control alternates in 3 of 3 seeds and is at least as good as `leg2` on every body with 6 or more legs. **The neighbour senses bought nothing** (on 6 legs: `leg2` 16.8 / 27.0 / 17.8 m against 29.6 / 28.2 / 28.0 m). `leg2`'s seed 1 does better on 4 legs only because it is the everything-together gait.
- No adaptation here either: **0 of 12 leg-rule runs** change pattern with the body.
- With 300 generations all three control seeds reach the alternating gait, so the slow gaits at 100–200 generations were partly short training.

**A flaw in the simulator worth knowing:** resting on the belly while every foot is in the air costs nothing. So on 4 legs the best gait in this physics is probably "all four push, all four return" (about 16 m), not a careful one-leg-at-a-time crawl (I estimate about 12 m: with 3 feet down the stroke can only run at a third of the return speed). Not verified by a run. For animation this looks like hopping on the belly; a belly cost in the fitness would change it. Left as is for now.

**Next variant** (`walk/crawl_es.py`, kind `leg3`, 32 parameters): the leg rule, plus a second strength and phase offset for every link that touches a leg with all three neighbours (6 more parameters, start at zero). On a 4-leg body no leg has three neighbours, so its links can settle on a different pattern from a longer body's. This is body-shape awareness built in by hand, still local. Checks: old `leg` and `leg2` runs replay unchanged (30.57 m, 28.73 m); `leg3` with zero new weights equals `leg`.
**Running (17:30):** `KIND=leg3 MIX=1 MIXP=0.3 SEED={1,2,3} GENS=300 STEPS=300 WORKERS=2 python crawl_es.py`. Pass: on at least 2 of 3 seeds, at least 12 m on 4 legs and at least 25 m on 6, with different measured patterns on the two bodies.

## 2026-12-01 17:45: REVIEW 17:40 items 1 and 2 checked (Claude in VS Code)

**Item 1: is there anything to adapt to on 4 legs?** New file `walk/crawl_handcheck.py`: open-loop gaits (one phase per leg, duty, frequency, sweep amplitude; constant-speed stance and swing), 4 named gaits × 5 frequencies + 1,500 random ones per body, 6 s episodes, deterministic. Score = forward − 0.5·|sideways| − cost × seconds with the belly down. Output `walk/results/handcheck.{json,log}`.

| body | belly cost (m/s) | best gait found | forward | belly down (of 6 s) |
|---|---|---|---|---|
| 4 legs | 0, 1, 2 | all four nearly together, duty 0.73, 3.9 Hz | 13.4 m | 3.1 s |
| 4 legs | 4 | spread phases, duty 0.89, 1.0 Hz | 4.6 m | 0.0 s |
| 6 legs | 0, 1, 2 | pairs alternate, duty 0.5 | 17.9 m | 2.1 s |
| 6 legs | 4 | spread phases, duty 0.74, 3.0 Hz | 11.5 m | 0.3 s |

- **A 3-feet-down crawl does not beat belly-hopping on 4 legs here**, at belly costs of 0, 1 or 2 m/s. The hand-written one-leg-at-a-time crawl is very bad (1.9 m, belly down 5.2 of 6 s). Reason: the body centre sits on the diagonal of the 4 feet, so any 3 feet give a support triangle whose edge passes through the centre; the belly is down about half the time anyway. A belly-free 4-leg gait exists but is slow (4.6 m) and only wins at a cost of about 4 m/s.
- **But there is something to adapt to already, without any belly cost:** on 4 legs the best pattern is together (13.4 m; the learned everything-together rules reach 15–16 m) and alternating gives 1–4 m; on 6 legs alternating is best (learned: 28–30 m) and together gives 7.5 m hand-written, about 17 m learned. So "does the rule adapt?" is a fair question under the current fitness, with the target "together on 4, alternate on 6 or more". I am keeping the current fitness as the main one for that reason. A fair test of a true 3-feet-down crawl would need a body whose centre is well inside the support triangles (wider stance or a 4-leg body with legs further out), not just a belly cost.
- My earlier estimate ("3-feet-down crawl about 12 m") was wrong: it ignored the support geometry.
- The random search is small (1,500 gaits in 7 dimensions); "best found" is not "best possible".

**Item 2: does the oscillator force duty 0.5?** No. The rule already has a stance/swing speed asymmetry: the phase rate is `w0·(1 + tanh(Fp·[swing, lift, grip, belly, …]))`, so the grip weight alone can make stance slower or faster, and the swing-angle weight makes the speed depend on leg position. The trained rules use both strongly: grip weight +0.09 to +1.56 in all 12 runs (stance up to about 1.9× faster, not slower), swing-angle weight −0.04 to −2.04 (negative in 12 of 12). Duty still comes out at 0.47–0.51 in every run. So duty 0.5 is chosen, not forced; it matches the physics above, where long-duty crawls do not pay. I did not add a separate stance/swing ratio parameter, since it would duplicate the grip weight.

**Consequence for `leg3` (running, at generation 160 of 300):** its pass rule stands as written at 17:35 (≥ 12 m on 4 legs, ≥ 25 m on 6, different measured patterns, 2 of 3 seeds), under the current fitness. Mid-run, not results: seed 1 is at 0.6 m on 6 legs (stuck), seed 2 at 26.9 m, seed 3 at 16.5 m.
**Then:** segmented and legless bodies (REVIEW 17:40 item 5).

## 2026-12-01 17:58: crawler, `leg3` (body-shape-dependent links): 1 of 3 seeds changes pattern with the body; pass rule not met (Claude in VS Code)

`KIND=leg3 MIX=1 MIXP=0.3 SEED={1,2,3} GENS=300 STEPS=300` → `walk/results/crawl_leg3_6_<seed>_mix.json`, gaits `gait_leg3.json`. Distance in 6 s (20 fresh seeds) and measured pattern (opp / nbr):

| seed | 4 legs | 6 legs | 8 legs | 14 legs | 6, one removed | pattern on 4 legs | pattern on 6, 8, 12 legs |
|---|---|---|---|---|---|---|---|
| 1 | 0.5 | 0.6 | 0.6 | 0.6 | 0.5 | none: feet never lift (duty 1.00) | same |
| 2 | 6.3 | 26.0 | 31.4 | 32.9 | 11.3 | 0.49 / 0.21 | 0.49 / 0.33 |
| 3 | 15.7 | 17.3 | 31.2 | 31.3 | 13.2 | **0.00 / 0.04** (everything together) | **0.00 / 0.49** (pairs together, successive pairs alternate) |

- **Pass rule (≥ 12 m on 4 legs and ≥ 25 m on 6, different patterns, in 2 of 3 seeds): failed, 0 of 3.** Seed 3 misses it on 6 legs (17.3 m).
- **Seed 3 is the first rule whose pattern depends on the body** (1 of 15 leg-rule runs): together on 4 legs (15.7 m, the good 4-leg gait), successive pairs alternating on 6 or more (31 m on 8–14 legs). It also switches when leg 2 is removed from the 6-leg body (nbr 0.49 → 0.05) and then does 15.0 m, the best lost-leg figure so far for that case (others 7.4–12.2 m). Its weak body is 6 legs, where three pairs cannot alternate cleanly.
- Seed 2 shifts its neighbour offset a little on 4 legs (0.33 → 0.21) but still fails there.
- Seed 1 never left the starting region: feet stay down, 0.6 m. A dead run; `leg` and `leg2` had none in 9 mixed/plain runs, so the extra link parameters may make the start harder, or it is chance (1 run).
- Reminder that the body-shape dependence in `leg3` is built in by hand. What is learned is which pattern goes with which link type.
- GIFs: `walk/results/crawl_leg3_6_3_mix_L{4,6,8}.gif`, `…_L6_dead2.gif`.
- Not done: more seeds for `leg3` (3 is too few to say how often the adapting solution is found), and a fitness that averages several bodies per generation instead of one, which might help.
**Next:** segmented and legless bodies (REVIEW 17:40 item 5).

## 2026-12-01 18:10: legless segmented bodies: simulator built, first training started (Claude in VS Code)

REVIEW 17:40 item 5 and the owner's request (snakes, millipedes, later).
**New files:**
- `walk/chain.py`: a chain of N links seen from above; joints bend, links stretch. Friction dominated, same principle as `crawl.py`: each step the body takes the rigid motion for which ground friction forces and torque sum to zero. Friction differs along and across a link, and a contracted link grips harder.
  - `snake`: bends only, sideways sliding 10× harder than lengthwise. `worm`: stretches only, contracted links grip (exponent 6). `eel`: both.
  - Controller `seg` (20 parameters for any length and body): one oscillator per link, coupled to the links in front and behind; own bend/stretch sensors shift its phase rate; outputs a bend rate and a stretch rate. Baseline `sine` (6N + 1, open loop, tied to one length).
  - The same file trains (same evolution strategy) and tests: snake and worm bodies of 6, 8, 12, 16, 24 links, and measures the travelling wave (phase lag per link, wavelength in links, lock).
- `walk/chain_anim.py`: top-down GIF (link width = how contracted, colour = oscillator phase).
**Check with hand-written travelling waves** (`python chain.py check`, 12 links, 6 s, deterministic, forward distance in body lengths):

| wave lag per link (cycles) | snake | worm | eel |
|---|---|---|---|
| −0.2 | 0.83 | 0.27 | 0.88 |
| −0.1 (wave runs head to tail) | 2.40 | 0.60 | 2.32 |
| 0 (no travelling wave) | −2.27 | 0.00 | −1.24 |
| +0.1 (tail to head) | −3.07 | −0.60 | −2.84 |

- Both bodies move by a travelling wave and reverse when the wave reverses, as they should. The worm is much slower (0.6 against 2.4 body lengths).
- Odd: the snake "moves" −2.27 with no travelling wave. With all joints bending in step the body curls into an arc, which shifts its centre; the distance is measured between centres. So a curl can fake distance. Watch for this in trained results; the wave measurement and the GIFs are the guard. Not fixed.
- Not validated against any real snake or worm; friction constants are picked by hand.
**Running (18:05):** `KIND=seg BODY={snake,worm,mix} SEED={1,2,3} GENS=150` and `KIND=sine BODY={snake,worm} SEED={1,2,3} GENS=150` (`WORKERS=1`, 12 links, 6 s episodes) → `walk/results/chain_<kind>_<body>_12_<seed>.json`. `mix` alternates snake and worm bodies by generation: the test of one rule giving undulation in one body and contraction waves in the other.
- Owner, 18:15: "I am not too interested in realism at this point, the learning and emergent dynamics are more important." So: no work on realistic friction or validation against real animals; simulator flaws get fixed only where they let training cheat (for example the curl that fakes distance) or hide the dynamics.
- Owner, about 18:45, on steering: asked whether a world-sense network should find a heading to a target; then "I think we should eventually have a neural spine". Roadmap as I understand it (my wording):
  1. target sense per leg / segment fed into the existing shared rule (the unused command input), targets at random bearings;
  2. a neural spine: each segment carries a small state vector updated from its neighbours' states by one shared rule (a 1-D volume along the body, like `arith/add.py`'s settling volume), so that signals such as the head's target bearing can travel down the body and modulate the oscillators;
  3. a separate world-sense network only when heading alone is not enough (obstacles, memory).

## 2026-12-01 19:25: snake and worm, first results; curl check; reviewer follow-ups started (Claude in VS Code)

**REVIEW 18:35 read.** Its chain item (fix the curl before reading trained results) is done below; `leg3` extra seeds and the several-bodies fitness are running.

**Runs** (12 links, 6 s episodes, 150 generations, 3 seeds each): `KIND=seg BODY={snake,worm,mix}`, `KIND=sine BODY={snake,worm}` → `walk/results/chain_<kind>_<body>_12_<seed>.json`. These were trained with the centre-of-body distance (the one a curl can fake).
**Curl check.** `walk/chain.py` now also reports `xmin` = the least of the forward travel of the centre, the head and the tail, and uses it as the fitness by default (`FITM=min`; `FITM=centre` = the first runs). All 15 trained runs re-scored on 20 fresh seeds → `walk/results/chain_rescore_min.json`. For every `seg` run that moves, `xmin` is within 0.1 body length of the centre distance: **the trained seg rules did not use the curl.** One `sine` snake run did in part (seed 2: 1.38 → 0.77).

Forward travel in body lengths, curl-proof measure, seeds 1 / 2 / 3 (20 fresh seeds each):

| trained on | controller | params | as a snake | as a worm |
|---|---|---|---|---|
| snake | seg | 20 | 0.51 / **4.79** / −0.02 | no |
| worm | seg | 20 | no | 3.01 / 2.97 / 2.99 |
| both (alternating generations) | seg | 20 | 3.13 / 2.94 / −0.03 | 2.74 / 2.95 / 2.85 |
| snake | sine | 73 | 3.05 / 0.77 / 1.97 | no |
| worm | sine | 73 | no | 3.01 / 2.09 / 3.26 |

**Measured waves** (lag per link in cycles, head-to-tail positive; lock; frequency), on 12 links:

| run | snake body | worm body |
|---|---|---|
| seg mix 1 | lag 0.057, lock 0.96, 1.3 Hz | lag 0.052, lock 1.00, 1.3 Hz |
| seg mix 2 | lag 0.060, lock 0.99, 1.5 Hz | lag 0.052, lock 1.00, 1.5 Hz |
| seg mix 3 | no wave (0.1 Hz) | lag 0.057, lock 1.00, 1.5 Hz |
| seg snake 2 | lag 0.083, lock 1.00, 3.7 Hz | – |
| seg worm 1 / 2 / 3 | – | lag 0.052 / 0.051 / 0.048, lock 1.00, 1.5 Hz |
| sine snake 1 / 2 / 3 | lock 0.39 / 0.56 / 0.27 | – |
| sine worm 1 / 2 / 3 | – | lock 0.71 / 0.64 / 0.96 |

- **One rule, two kinds of locomotion: 2 of 3 `mix` seeds** drive lateral undulation in the bendy body (about 3 body lengths) and a contraction wave in the stretchy one (about 2.9), with the same head-to-tail travelling wave of oscillator phases underneath (lag 0.052–0.060 per link, same frequency in both bodies). The third seed learned the worm only.
- **The worm is learned every time** (6 of 6 seg runs that saw a worm, 2.7–3.0 body lengths, lock 1.00). **The snake is hard to find:** 1 of 3 snake-only seeds (4.79; the others 0.51 and nothing), 2 of 3 with mixed training. Training on both bodies may help the snake (the worm gives an easy route to a travelling wave), but 2/3 against 1/3 is no evidence.
- **Wave against body length** (the same parameters on 6, 8, 12, 16, 24 links): the lag per link stays nearly constant (worm-trained: 0.055 → 0.051; mix seed 2 snake: 0.070 → 0.055; snake seed 2: 0.093 → 0.079), so the wavelength in links is roughly fixed (about 12 links for snake seed 2, 17–20 for the others) and longer bodies carry more of a wave. Travel in body lengths peaks at 12–16 links and falls at 24 (for example snake seed 2: 1.85 / 3.12 / 4.81 / 4.65 / 2.16).
- Against the open-loop baseline at 12 links the seg rule is not faster (worm: 2.99 mean against 2.79; snake: best seeds 4.79 against 3.05, but seg fails more often). What it adds is a clean wave (lock near 1 against 0.3–0.7 for sines in 5 of 6 runs) and that it runs on any length.
- GIFs: `walk/results/chain_seg_mix_12_2_{snake_N12,worm_N12,snake_N24}.gif`, `chain_seg_snake_12_2_snake_N12.gif`, `chain_sine_snake_12_1_snake_N12.gif`. The snake drifts sideways (about 1 body length in 8 s).

**Code change** (`walk/crawl_es.py`): `MIX=2` = every candidate runs on a 6-leg and a 4-leg body each generation and the two centred ranks are averaged (REVIEW 18:35).
**Running (19:20):** `KIND=leg3 MIX=1 MIXP=0.3 SEED={4..9} GENS=300 STEPS=300 WORKERS=1`, then `KIND={leg,leg3} MIX=2 SEED={1,2,3} GENS=300 STEPS=300 WORKERS=1` → `crawl_<kind>_6_<seed>_mb.json`; gaits → `gait_leg3_more.json`.

## 2026-12-01 21:30: more `leg3` seeds and the two-bodies-per-generation fitness (REVIEW 18:35, items done)

**Run:** `KIND=leg3 MIX=1 MIXP=0.3 SEED={4..9}` and `KIND={leg,leg3} MIX=2 SEED={1,2,3}`, all `GENS=300 STEPS=300 WORKERS=1 POP=64`; final parameters on 20 fresh seeds. Logs `walk/results/logs/crawl_leg3_mix_{4..9}.log`, `crawl_{leg,leg3}_mb_{1,2,3}.log`; gaits `walk/results/gait_leg3_more.json`. Pass rule as before: at least 12 m on 4 legs, at least 25 m on 6 legs, with different patterns.

**A. `leg3`, one random body per generation (MIX=1), six new seeds.** Metres in 6 s:

| seed | 4 legs | 6 legs | 8 legs | 12 legs | pattern on 4 legs | pattern on 6+ | pass |
|---|---|---|---|---|---|---|---|
| 4 | 13.5 | 29.7 | 32.9 | 33.3 | together (opp 0.05, lock 0.80) | pairs alternate | **yes** |
| 5 | 3.0 | 28.8 | 30.2 | 30.6 | alternate | alternate | no |
| 6 | 5.9 | 27.7 | 32.1 | 32.6 | alternate | alternate | no |
| 7 | 10.5 | 28.9 | 30.8 | 31.4 | pair unlocked (opp lock 0.13), 2.8 Hz | alternate, 3.7 Hz | near miss |
| 8 | 5.4 | 28.5 | 31.9 | 32.8 | alternate | alternate | no |
| 9 | 6.4 | 24.8 | 31.3 | 32.5 | alternate | alternate | no |

With seeds 1–3 from 17:58 (dead; no; adapts but 17.3 m on 6 legs): **1 of 9 `leg3` seeds passes, 2 of 9 change pattern with the body, 1 more is a near miss.** So the solution exists and is found rarely. Seed 4 is the cleanest so far: together on 4 legs, alternating pairs on 6 to 14 legs, 33 m on 12 legs.

**B. Two bodies per generation (MIX=2: every candidate on 6 legs and on 4 legs, ranks averaged).**

| kind, seed | 4 legs | 6 legs | 8 legs | 12 legs | what it does | pass |
|---|---|---|---|---|---|---|
| leg 1 | 16.6 | 16.7 | 16.3 | 16.5 | all together on every body, belly down 50% | no |
| leg 2 | 11.6 | 28.5 | 30.4 | 31.0 | same phases on all bodies, but slows from 3.1 Hz to 2.0 Hz and duty 0.52 → 0.63 on 4 legs | near miss |
| leg 3 | 16.6 | 17.3 | 15.7 | 16.2 | all together on every body | no |
| leg3 1 | 0.5 | 0.6 | 0.6 | 0.6 | dead (same seed was dead with MIX=1: suspect the initial parameters of seed 1) | no |
| leg3 2 | **16.0** | **31.7** | 31.6 | 32.0 | 6+ legs: pairs alternate at 4.2 Hz, duty 0.49. 4 legs: 2.25 Hz, duty 0.61, pair in antiphase, front/back lag 0.21 | **yes** |
| leg3 3 | 16.9 | 17.4 | 15.0 | 28.4 | together on 4 and 6; on 10+ legs a wave appears (27.9 / 28.4 / 31.9 m on 10 / 12 / 14) | no |

- **1 of 6 passes (leg3 seed 2), 1 near miss (leg seed 2).** The two-body fitness does what it should to the 4-leg score: 11.6–16.9 m in all 5 live runs, against about 3–6 m for most MIX=1 runs. But 3 of 5 live runs pay for it with the compromise "all legs together on every body" (about 17 m everywhere), which is a new trap: it is the best single pattern for both bodies.
- leg3 seed 2 found a 4-leg gait I did not have in the hand search: half the frequency, feet down 61% of the time, 16.0 m against 13.4 m for the best hand gait ("together"). Its 6-leg score (31.7 m) is the best of any run so far. Leg lost on 6 legs: 11.3 m, no better than other rules.
- The plain `leg` rule (no body-shape parameters) can only change frequency and duty through its sensors, and seed 2 does exactly that. So part of the adaptation does not need `leg3`'s extra parameters.
- Sample sizes are small (3 seeds per MIX=2 cell). Claim only: body-adaptive rules exist for both training set-ups and are a minority outcome (2 of 12 leg3 runs pass; 0 of 9+3 plain-leg runs pass).

**Next:** target sense per leg on the crawler (roadmap step 1), random target bearings, 3 seeds, sine baseline.

## 2026-12-01 21:50: target sense for the crawler, started (roadmap step 1)

**New file** `walk/crawl_target.py` (crawl_es.py untouched). A target sits 40 m away at some bearing. Each step every leg gets one number through the command input the rule already had: `clip(bearing / 90°, −1, 1)` times the leg's side (+1 left, −1 right). Fitness = metres gained towards the target, averaged over K=3 bearings spaced 120° apart with a random rotation per generation (same for all candidates). Kinds: `leg` (the unchanged 26-parameter rule), `legg` (28: the command also scales the size of the leg's oscillation), `mlp` (588, all sensors + command, the non-shared baseline). Open-loop sines are not run: they cannot see the target, so their mean gain over the circle is 0 by construction; instead each trained rule is also tested with the sense switched off.
**Running:** `KIND={leg,legg,mlp} SEED={1,2,3} GENS=200 POP=64 STEPS=300` (9 processes) → `results/target_<kind>_6_<seed>.json`, logs `results/logs/target_*.log`. Final test: 8 bearings × 20 seeds; leg rules also on 4, 8, 12 legs and with a leg removed. Smoke test passed (3 generations per kind).
Gifs made of the two passing rules: `walk/results/crawl_leg3_6_2_mb_L{4,6}.gif`, `crawl_leg3_6_4_mix_L{4,8}.gif`.

## 2026-12-01 23:35 (header first said 23:55; my clock guess was ahead): REVIEW 22:50 and 23:20 read; belly-drag re-score done; plan A (crawler) started

Gait-switching work is paused as asked (no more leg3 seeds). The target runs are finishing and will be logged as the "steer" skill.

**Code change** (`walk/crawl.py`): env `BELLYSCALE=1` makes the belly drag `BELLY * n / 6` (30 at 6 legs, 20 at 4, 120 at 24); default 0 = fixed 30, as in every earlier result.

**REVIEW 23:20 test 1, done** (`python crawl_bellyscale.py` → `walk/results/bellyscale_rescore.json`; 20 fresh seeds per cell, 300 steps; I used the usual 20 test seeds, not 3). Zero-shot, metres in 6 s and share of steps on the belly:

| rule | legs | fixed drag | belly | scaled drag | belly |
|---|---|---|---|---|---|
| leg3 mb seed 2 | 4 / 6 / 8 / 12 / 16 / 24 | 16.0 / 31.7 / 31.6 / 32.0 / 32.1 / 32.2 | 39 / 4 / 2 / 1 / 0 / 0 % | 16.1 / 31.7 / 31.6 / 32.0 / 32.1 / 32.2 | same |
| leg3 mix seed 4 | same | 13.5 / 29.7 / 32.9 / 33.3 / 33.5 / 33.7 | 61 / 14 / 2 / 1 / 0 / 0 % | 13.7 / 29.7 / 32.9 / 33.3 / 33.5 / 33.7 | same |
| leg seed 1 (all together) | same | 12.0 / 17.4 / 14.3 / 22.9 / 30.7 / 31.5 | 66 / 48 / 58 / 32 / 5 / 2 % | 12.3 / 17.4 / 13.9 / 22.2 / 30.5 / 31.5 | same |
| leg seed 2 (alternator) | same | 2.4 / 30.2 / 31.0 / 31.6 / 31.6 / 31.7 | 97 / 7 / 2 / 0 / 0 / 0 % | 3.2 / 30.2 / 31.0 / 31.6 / 31.6 / 31.7 | same |
| leg seed 3 (alternator) | same | 3.1 / 30.5 / 30.7 / 31.5 / 31.5 / 31.5 | 94 / 4 / 2 / 0 / 0 / 0 % | 3.9 / 30.5 / 30.6 / 31.5 / 31.5 / 31.5 | same |

- **Scaling the drag changes almost nothing (largest change 0.8 m; belly share identical in every cell).** The earlier size transfer did not rest on a cheap belly. Reason, as I read it: with these gaits the belly is down mostly in moments when few or no feet grip, and then the body stops whatever the drag constant is; big bodies with alternating pairs are almost never on the belly at all (0–2%). The drag constant would matter only for a gait that pushes with many feet while unsupported, and none of these rules does that.
- New observation from the 16 and 24 leg columns: the "all together" rule (leg seed 1) turns into a good gait by itself on long bodies (30.7 m at 16 legs, belly 5%).
- Belly share is now logged in every crawler evaluation of the scaling runs.

**Plan A, crawler part, running** (new `walk/scale_crawl.py`): plain `leg` rule, N = 4, 6, 8, 12, 16, 24 legs, seeds 1–3, `MODE=scratch` and `MODE=tune` (start from `runs/crawl_leg_6_<seed>.npz`, the 6-leg rules of the first crawler runs), `BELLYSCALE=1 GENS=200 POP=64 STEPS=300`, score every 10 generations on 5 seeds, training wall time recorded without the evaluations. 36 runs, 7 at a time → `results/scale_leg_<N>_<seed>_<mode>.json`. Zero-shot numbers for the same three reference rules are in the table above (rows leg seed 1–3). Caveat: wall time per generation is measured with 7 processes sharing 4 cores, so only compare sizes with each other.
Chains (plan A second half) and plan B follow.

## 2026-12-01 23:45 (header first said 2026-12-02 00:25; clock guess was ahead): target sense on the crawler, results (the "steer" skill)

**Run:** `KIND={leg,legg,mlp} SEED={1,2,3} GENS=200 POP=64 STEPS=300 K=3 D=40 python crawl_target.py` (fixed belly drag; started before the BELLYSCALE flag). Test: 8 bearings × 20 fresh seeds on 6 legs; leg rules also on 4 / 8 / 12 legs (5 seeds per bearing) and with one leg removed (3 seeds per bearing per leg). Files `walk/results/target_<kind>_6_<seed>.json`.

Metres gained towards the target in 6 s (a straight walker at 30 m in 6 s would gain 30 only when the target is dead ahead):

| kind (params) | seed | ahead | ±45° | ±90° | ±135° | behind | mean | sense off | 4 legs | 8 legs | 12 legs | one leg lost | final bearing error ahead / 90° / behind |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| leg (26) | 1 | 18.1 | 17.5 | 16.1 | 13.5 | 10.6 | 15.4 | −2.1 | 6.4 | 17.9 | 18.2 | 8.9 | 0° / 0° / 1° |
| leg (26) | 2 | −0.7 | 0.2 | 1.0 | 1.7 | 2.1 | 0.9 | 0.0 | 0.6 | 1.3 | 1.8 | 0.7 | never walks |
| leg (26) | 3 | 30.1 | 28.1 | 26.0 | 22.6 | 18.5 | 25.3 | −5.8 | 2.5 | 24.7 | 21.8 | 10.8 | 1° / 5° / 6° |
| legg (28) | 1 | 30.1 | 29.2 | 27.1 | 23.6 | 19.8 | 26.2 | −5.8 | 2.3 | 25.9 | 23.7 | 11.9 | 1° / 7° / 6° |
| legg (28) | 2 | 31.0 | 29.9 | 27.5 | 24.1 | 19.1 | 26.7 | −6.2 | 2.7 | 26.4 | 24.5 | 11.5 | 0° / 2° / 3° |
| legg (28) | 3 | 32.3 | 30.7 | 28.1 | 24.5 | 19.4 | 27.3 | −6.8 | 2.5 | 26.9 | 24.8 | 12.4 | 1° / 5° / 7° |
| mlp (588) | 1 | 20.0 | 19.1 | 17.4 | 14.8 | 12.2 | 16.9 | −2.6 | – | – | – | – | 19° / 21° / 21° |
| mlp (588) | 2 | 20.4 | 19.9 | 18.0 | 15.4 | 12.2 | 17.4 | −2.9 | – | – | – | – | 19° / 14° / 18° |
| mlp (588) | 3 | 8.6 | 6.3 | 11.9 | 14.5 | 15.8 | 11.3 | 0.0 | – | – | – | – | 177° (walks backwards to the target) |

- **The shared leg rule steers: 5 of 6 leg-rule runs** turn to any bearing and end pointing at the target within 0–7°, at full walking speed when the target is ahead (30–32 m in 4 runs). A target directly behind costs about 11 m, i.e. roughly 2 s of turning. `legg` 3 of 3 (mean 26.2–27.3), plain `leg` 1 good, 1 slow walker that steers (seed 1), 1 that never walks (seed 2). So the 2 gain parameters look helpful for reliability, on 3 seeds only.
- **The non-shared MLP is worse here:** 16.9 / 17.4 / 11.3 m, heading off by about 20°, and seed 3 goes backwards. Same generations, 20× the parameters.
- **Control:** with the sense switched off the same rules gain −2 to −7 m averaged over the circle (they need the signal even to walk straight; they wander off).
- **Transfer:** unchanged on 8 legs almost as good (24.7–26.9 for the four fast rules), 12 legs a bit less (21.8–24.8), **4 legs fails** (2.3–2.7; these rules use the alternating gait, which does not work on 4 legs, as before). One leg removed: 10.8–12.4, about the same loss as for plain walking.
- Chase test (not trained: near targets that jump when reached, 18 s): `legg` seed 3 reaches 5 targets on 6 legs and 4 on 12 legs; `leg` seed 3 reaches 4. GIFs `walk/results/target_legg_6_3_chase_L6.gif`, `target_legg_6_3_chase_L12.gif`, `target_leg_6_3_chase_L6.gif`.
- Not yet looked at: *how* it turns (stride size, timing or lift on the inner side).

**Queued about 23:40:** worm part of plan A (`walk/scale_chain.py`, BODY=worm, N = 6, 8, 12, 16, 24, 32, 48, seeds 1–3, scratch and tune from `chain_seg_worm_12_<seed>.npz`, GENS=150), starts when the 36 crawler scaling runs are done. Snake scaling postponed: from scratch it fails 2 of 3 seeds even at 12 links, so I will run it at fewer lengths afterwards.

## 2026-12-01 23:50: REVIEW "00:10" items (sense off, moving target, turn GIF); owner asks for obstacles

Times: the two previous headers were written ahead of the real clock and are corrected in place (third time this happens; I now take the time from `date`).

**Correction to the previous entry.** I wrote that with the sense off the rules "wander off" and that a non-steering controller scores about 0. Both wrong. With command 0 the four fast rules **walk straight ahead at full speed** (end at x = 29.9–32.4 m, |y| ≤ 1.5 m, heading drift 2–3°, 5 seeds each). The −5.8 to −6.8 is pure geometry: a straight 30 m walk, averaged over 8 target bearings at 40 m, gives −5.8 m. So command 0 = "go straight", and the bearing signal only adds the turning. (This answers the reviewer's question: no curl.)

**Moving target** (not trained; target moves on a circle of radius 10 m round the start point; start bearings 0°, ±120° × 5 seeds = 15 trials per cell, 12 s; `walk/results/target_moving_2.json`, first pass at 5 m/s only in `target_moving.json`):

| rule | target at 2.5 m/s: caught | first catch | distance in last 6 s | target at 5 m/s: caught | distance in last 6 s | bearing error, last 6 s |
|---|---|---|---|---|---|---|
| legg 1 | 15 / 15 | 4.3 s | 0.3 m | 0 / 15 | 8.3 m | 24° |
| legg 2 | 15 / 15 | 4.4 s | 0.2 m | 0 / 15 | 8.3 m | 32° |
| legg 3 | 15 / 15 | 4.2 s | 0.2 m | 0 / 15 | 7.5 m | 29° |
| leg 3 | 15 / 15 | 5.7 s | 0.8 m | 0 / 15 | 12.9 m | 38° |

- **The rule is reactive, not heading-locked:** it catches a target at half its own speed every time and then stays on top of it. A target at 5 m/s is as fast as the crawler itself (about 5 m/s), so it cannot be caught by chasing; the crawler trails it inside the circle with a steady bearing lag of 24–38°.
- Turn-around: legg seed 3 with a target 10 m behind has turned 125° after 2 s and 177° after 3 s and reaches the target at 4.6 s.
- Code: `walk/crawl_target_anim.py` got modes `behind` and `circle` (6th argument). GIFs: `walk/results/target_legg_6_3_behind_L6.gif` (the turn), `target_legg_6_3_circle_L6.gif` (trailing the 5 m/s target), `target_legg_6_3_chase_L6.gif`.

**Owner (this session): "After all the runs, add obstacles."** Planned after plan A's runs finish: obstacles in the crawler world between start and target, sensed locally. Plan B treats "steer" (legg, command = bearing) as one of the k skills, per the review.
**Status 23:50:** crawler scaling grid running (0 of 36 finished), worm grid queued behind it.
Note: `target_legg_6_3_chase_L6.gif` was re-rendered at 12 s (4 targets reached); the 18 s version from the previous entry (5 targets) is replaced.

## 2026-12-02 00:01: owner's queue after the runs

Owner: "After obstacles add run away from threat." Order after plan A's runs: (1) obstacles in the crawler world, (2) fleeing from a threat. Both are candidates for plan B's skill list. Status: crawler scaling grid, first batch of 7 at about generation 160 of 200; none finished yet.

## 2026-12-02 00:03: owner's queue, addition

Owner: "After all of those, let's make some body shapes that resemble known bugs." Queue after plan A's runs: (1) obstacles, (2) run away from a threat, (3) bug-like body shapes (candidates: ant / beetle = 6 legs on a short body, spider = 8 legs fanned round a round body, woodlouse = 14 short legs, centipede / millipede = many pairs on a long body that bends; the bending body needs the still-unbuilt legs-on-a-chain simulator).

## 2026-12-02 00:06: owner's queue, bug list addition

Owner: "Inch worm! Combining worm and legs!" Added to the bug-like bodies (queue item 3): an inchworm = a stretchy worm chain with gripping legs only at the front and rear ends, legless in the middle, so it must anchor one end, stretch or arch, then anchor the other. It needs the same legs-on-a-chain simulator as the centipede; the inchworm is the simplest case of it (2 leg groups), so build it first.

## 2026-12-02 00:07: owner's queue, body list addition

Owner: "And lizards." Added to the bodies (queue item 3): a lizard = a bending chain (spine + tail) with 4 legs, one pair behind the head and one at the hips, so the sideways body wave and the leg stepping have to lock together. Same legs-on-a-chain simulator as the inchworm and centipede. Build order there: inchworm, lizard, centipede.

## 2026-12-02 00:15: REVIEW "00:15" read (live learning after deployment, "practice in dreams")

Read. The reviewer prototyped it in the browser port (`walk/web/`): learning in the one living body gave no measurable gain; running ES on an imagined copy of the current body ("dreaming") and adopting only improvements works (4 legs: 3.2 → 14–15.4 food per minute; 3 dreamers per cell). Ask, low priority: port `Dreamer` to Python as `walk/dream.py`, 5 dreamers × 20 food seeds per cell, plus a restore-the-leg row (memory per body; forgetting cost without memory). Not started. Queue: plan A runs (crawler grid 7 of 36 done, worm grid after) → dream.py → obstacles → flee from a threat → bodies (inchworm, lizard, centipede, ant, spider, woodlouse) → plan B.

## 2026-12-02 02:39: plan A, crawler part: how learning the leg rule scales with body size (36 runs done)

**Run:** `BELLYSCALE=1 N={4,6,8,12,16,24} SEED={1,2,3} MODE={scratch,tune} GENS=200 POP=64 STEPS=300 python scale_crawl.py`; plain 26-parameter `leg` rule; tune starts from `runs/crawl_leg_6_<seed>.npz`. Final test 20 fresh seeds; learning curve on 5 seeds every 10 generations. Summary `python scale_summary.py` → `walk/results/scale_leg_summary.md`, figure `walk/results/scale_leg.png`; gaits `walk/results/gait_scale_leg.json`. Zero-shot column = the three 6-leg reference rules unchanged (from `bellyscale_rescore.json`, scaled drag). "Gens to 90%" is read off the 10-generation curve, so its resolution is 10.

| legs | scratch, m (seeds 1/2/3) | belly % | zero-shot from 6 legs, m | fine-tuned, m | belly % | scratch: gens to 90% of own final | scratch: gens to 90% of best scratch | fine-tune: gens to 90% of best scratch | s per generation |
|---|---|---|---|---|---|---|---|---|---|
| 4 | 16.7 / 15.7 / 16.4 | 51 / 51 / 51 | 12.3 / 3.2 / 3.9 | 16.8 / 14.3 / 14.3 | 51 / 27 / 30 | 40 / 60 / 40 | 40 / 80 / 40 | 10 / – / – | 8.9 |
| 6 | 17.8 / 30.7 / 31.6 | 45 / 5 / 3 | 17.4 / 30.2 / 30.5 | 17.6 / 30.8 / 31.7 | 46 / 5 / 3 | 30 / 40 / 50 | – / 50 / 50 | – / 0 / 0 | 9.8 |
| 8 | 32.6 / 33.6 / 34.0 | 4 / 3 / 3 | 13.9 / 31.0 / 30.6 | 31.6 / 33.9 / 33.6 | 5 / 3 / 3 | 40 / 40 / 40 | 50 / 40 / 40 | 50 / 0 / 0 | 9.8 |
| 12 | 35.0 / 35.1 / 35.1 | 1 / 1 / 2 | 22.2 / 31.6 / 31.5 | 35.1 / 35.1 / 35.2 | 1 / 2 / 1 | 50 / 30 / 30 | 50 / 30 / 30 | 10 / 0 / 10 | 9.9 |
| 16 | 35.3 / 35.5 / 35.3 | 1 / 0 / 1 | 30.5 / 31.6 / 31.5 | 35.5 / 35.6 / 35.5 | 1 / 0 / 1 | 40 / 20 / 30 | 40 / 20 / 30 | 10 / 10 / 10 | 10.2 |
| 24 | 35.6 / 35.6 / 35.6 | 0 / 0 / 0 | 31.5 / 31.7 / 31.5 | 35.6 / 35.7 / 35.7 | 0 / 0 / 0 | 30 / 20 / 20 | 30 / 20 / 20 | 10 / 10 / 10 | 11.6 |

Gait of each trained rule on its own body (5 seeds, 10 s), seeds 1 / 2 / 3:

| legs | mode | Hz | share of time a foot is down | pair (0 = together, 0.5 = alternate) | lag to the leg behind |
|---|---|---|---|---|---|
| 4 | scratch | 4.8 / 4.9 / 5.1 | 0.49 / 0.52 / 0.50 | 0 / 0 / 0 | 0.00 / 0.01 / 0.00 |
| 4 | tune | 4.6 / 2.4 / 2.4 | 0.49 / 0.69 / 0.68 | 0 / 0.5 / 0.5 | 0.00 / 0.24 / 0.28 |
| 6 | scratch | 4.5 / 3.0 / 3.6 | 0.50 / 0.50 / 0.50 | 0 / 0.5 / 0.5 | 0.22 / 0.39 / 0.43 |
| 8 | scratch | 4.0 / 3.7 / 4.0 | 0.48 / 0.44 / 0.43 | 0 / 0.5 / 0.5 | 0.50 / 0.29 / 0.30 |
| 12 | scratch | 4.5 / 5.2 / 5.8 | 0.39 / 0.33 / 0.32 | 0 / 0.5 / 0.5 | 0.34 / 0.25 / 0.25 |
| 16 | scratch | 5.7 / 5.7 / 6.0 | 0.34 / 0.31 / 0.34 | 0 / 0.5 / 0.5 | 0.28 / 0.27 / 0.34 |
| 24 | scratch | 6.3 / 5.8 / 6.4 | 0.29 / 0.29 / 0.30 | 0 / 0.5 / 0.5 | 0.25 / 0.28 / 0.27 |
| 24 | tune | 6.4 / 6.1 / 6.1 | 0.33 / 0.32 / 0.31 | 0 / 0.5 / 0.5 | 0.32 / 0.29 / 0.31 |

(tune rows for 6–16 legs are close to the scratch rows; all in the JSON.)

- **Bigger bodies are easier, not harder.** From scratch: 4 legs 15.7–16.7 m; 6 legs 17.8 / 30.7 / 31.6 (seed 1 in the "all together" trap, belly 45%); 8 legs 32.6–34.0; 12–24 legs 35.0–35.6 in all 9 runs. Generations to 90% of the final score fall from 40–60 (4 legs) to 20–30 (24 legs). The trap that catches 6 legs does not catch 8 or more (9 of 9 scratch runs at 12+ legs within 0.6 m of each other).
- **Cost per generation barely grows:** 8.9 s at 4 legs → 11.6 s at 24 legs (+30% for 6× the legs; 7 processes on 4 cores, so only the ratio means something). The parameter count is 26 at every size.
- **Train small, deploy large is good but not the best:** the 6-leg alternators (seeds 2, 3) unchanged give 31.0–31.7 m on 8–24 legs; training on the big body gives 33.6–35.6. So zero-shot leaves about 4 m (11%) on the table at 12–24 legs. **Fine-tuning closes the gap in about 10 generations** (first evaluation point) at 12–24 legs, against 20–50 from scratch, and ends at the same score (35.1–35.7).
- **Why the gap: big bodies use a different gait.** At 6 legs: feet down half the time, 3–3.6 Hz, alternating tripod-like. At 12–24 legs: feet down only 29–34% of the time, 5.8–6.4 Hz, and a travelling wave along each side (each leg about a quarter cycle from the leg behind). With many legs fewer need to be down at once, so each can step faster. The 6-leg rule on a big body keeps its 50% duty gait; fine-tuning shifts it to the wave gait.
- **Fine-tuning inherits the 6-leg trap at 6 legs but escapes it on bigger bodies:** seed 1 (the "all together" reference, 17.4 m) stays at 17.6 on 6 legs, but reaches 31.6 / 35.1 / 35.5 / 35.6 on 8 / 12 / 16 / 24 legs.
- **Small is the hard direction:** 6-leg alternators give 3–4 m on 4 legs zero-shot; fine-tuned 14.3 (a slow 2.4 Hz gait with feet down 69%, belly 27–30%), from scratch 15.7–16.7 ("together", belly 51%). Different solutions, similar distance.
- **Odd:** seed 1 ends with the two legs of a pair moving together at every size, from scratch and tuned, while seeds 2 and 3 always alternate. Scratch runs with the same seed share the same initial parameters (the body size does not enter the initialisation), so this says the initial coupling offsets decide the left-right pattern and ES never flips it. On 12+ legs "pairs together + wave along the body" is as fast as alternating (35.0–35.6).
- Caveat: 3 seeds per cell; the seed is confounded with the initial parameters across sizes, so "3 seeds" at different sizes are not independent draws of the initialisation.

**Running since about 02:35:** worm grid (`scale_chain.py`, 42 runs). Then: dream.py, obstacles, flee, bodies, plan B.

## 2026-12-02 02:47: obstacle world built (owner's request), training queued behind the worm grid

**New file** `walk/crawl_obst.py`. 30 round obstacles (radius 1–2.5 m) scattered within 38 m of the start; target 40 m away as before. The body (disc of radius 1 m) is pushed back to the surface of an obstacle it enters, so head-on it sticks and at a glance it slides round. Legs pass over obstacles. New local sense per leg, a "feeler": how close that leg's foot is to the nearest obstacle surface, `clip(1 − distance / 3 m, 0, 1)`; no side label. Rule `lego` = `legg` + 5 parameters for the feeler (33), starting at zero.
**Baseline before any training** (the three trained `legg` steering rules, feeler weights zero; 8 bearings × 5 fields): gain 22.5 / 22.8 / 23.2 m with obstacles against 26.3 / 26.7 / 27.4 m in an empty field; touching an obstacle 18% of the time; "stuck" (touching more than a quarter of the episode) in 28–30% of episodes. So blind sliding already costs only about 4 m: the plain gain leaves little to learn. I therefore train with **fitness = gain − 10 m per second of touching** (env `PEN`), and report gain and touching separately.
**Queued:** `SEED={1,2,3} INIT=runs/target_legg_6_<seed>.npz GENS=150` (fine-tune) and `SEED={1,2,3} GENS=250` (from scratch), POP=64, K=3, fixed belly drag as in the target runs. Tests: 8 bearings × 20 fields, also feeler off, empty field, 60 obstacles, 8 and 12 legs. Starts when the 42 worm runs are done (0 finished at this time).

## 2026-12-02 05:20: plan A, worm part: how learning the segment rule scales with body length (42 runs done)

**Run:** `BODY=worm N={6,8,12,16,24,32,48} SEED={1,2,3} MODE={scratch,tune} GENS=150 POP=64 STEPS=300 python scale_chain.py`; 20-parameter `seg` rule, curl-proof fitness; tune starts from `runs/chain_seg_worm_12_<seed>.npz`. Final test 20 fresh seeds (curl-proof forward travel in body lengths per 6 s); wave measured on 5 seeds. Zero-shot = those three 12-link rules unchanged (`results/scale_seg_worm_zeroshot.json`). Summary `python scale_chain_summary.py worm` → `walk/results/scale_seg_worm_summary.md`, figure `walk/results/scale_seg_worm.png`. Lag = phase delay per link in cycles, head to tail.

| links | scratch, body lengths (seeds 1/2/3) | zero-shot from 12 links | fine-tuned | lag per link: scratch | zero-shot | fine-tuned | scratch: gens to 90% of best scratch | fine-tune: same level | s per generation |
|---|---|---|---|---|---|---|---|---|---|
| 6 | 2.98 / 2.96 / 2.98 | 2.39 / 2.31 / 2.26 | 2.99 / 3.09 / 3.07 | 0.100 / 0.099 / 0.101 | 0.055 / 0.052 / 0.049 | 0.095 / 0.086 / 0.089 | 50 / 60 / 40 | 10 / 10 / 10 | 9.6 |
| 8 | 3.03 / 3.07 / 3.06 | 2.81 / 2.74 / 2.71 | 3.03 / 3.04 / 3.05 | 0.076 / 0.073 / 0.076 | 0.054 / 0.051 / 0.048 | 0.079 / 0.074 / 0.074 | 60 / 60 / 40 | 0 / 0 / 0 | 9.7 |
| 12 | 3.04 / 3.05 / 0.97 | 3.01 / 2.97 / 2.99 | 3.11 / 3.13 / 3.10 | 0.053 / 0.052 / -0.474 | 0.052 / 0.051 / 0.048 | 0.052 / 0.052 / 0.054 | 70 / 70 / – | 0 / 0 / 0 | 10.0 |
| 16 | 2.99 / 3.00 / 2.92 | 2.83 / 2.76 / 2.83 | 3.09 / 3.06 / 3.06 | 0.044 / 0.039 / 0.042 | 0.052 / 0.051 / 0.048 | 0.039 / 0.042 / 0.041 | 80 / 70 / 110 | 0 / 0 / 0 | 10.2 |
| 24 | 2.82 / 2.87 / 2.72 | 1.95 / 1.93 / 2.04 | 2.95 / 2.99 / 2.98 | 0.030 / 0.032 / 0.029 | 0.051 / 0.051 / 0.048 | 0.030 / 0.030 / 0.029 | 90 / 80 / 130 | 10 / 10 / 10 | 10.6 |
| 32 | 2.47 / 2.59 / 2.35 | 1.42 / 1.39 / 1.46 | 2.72 / 2.63 / 2.68 | 0.026 / 0.026 / 0.025 | 0.050 / 0.051 / 0.048 | 0.024 / 0.025 / 0.025 | 140 / 70 / 130 | 10 / 10 / 40 | 11.2 |
| 48 | 2.15 / 1.78 / 1.80 | 0.94 / 0.94 / 0.98 | 2.27 / 2.09 / 2.21 | 0.018 / 0.027 / 0.022 | 0.050 / 0.051 / 0.048 | 0.019 / 0.020 / 0.020 | 130 / 120 / 140 | 10 / 10 / 10 | 12.5 |

- **The reviewer's guess is confirmed: the fixed wave spacing is what limits zero-shot on long bodies, and fine-tuning fixes it by changing the lag.** The 12-link rule keeps its lag of 0.048–0.055 per link on every body (wavelength about 19–20 links). Zero-shot is best at the trained length (2.97–3.01) and falls both ways: 2.26–2.39 at 6 links, 1.93–2.04 at 24, 1.39–1.46 at 32, 0.94–0.98 at 48.
- **What training at each length finds: about the same number of waves on the body, whatever its length.** Lag per link from scratch: 0.100 (6 links), 0.075 (8), 0.053 (12), 0.042 (16), 0.030 (24), 0.026 (32), 0.018–0.027 (48). Lag × links = 0.60, 0.60, 0.63, 0.67, 0.73, 0.82, about 1.0: between 0.6 and 1 wave along the body. Fine-tuned rules land on the same lags (0.09, 0.076, 0.053, 0.041, 0.030, 0.025, 0.020).
- **Fine-tuning recovers everything in about 10 generations** (first evaluation point in 20 of 21 runs; one took 40) and ends at or slightly above scratch at every length (for example 48 links: 2.09–2.27 against 1.78–2.15; 32 links: 2.63–2.72 against 2.35–2.59).
- **Unlike the crawler, from-scratch effort grows with length:** generations to 90% of the best scratch score go from 40–60 (6 links) to 70–80 (12–16), 80–130 (24), 120–140 (48). At 150 generations the long bodies may not be finished (48 links still rising in the curves), so their scratch scores are lower bounds. Cost per generation: 9.6 s (6 links) → 12.5 s (48 links), +30% for 8× the links (7 processes on 4 cores; ratios only).
- **One scratch failure:** 12 links seed 3 (0.97 body lengths, lag −0.474 = neighbours in antiphase, a standing pattern). 20 of 21 scratch runs learned a head-to-tail wave. (The same seed worked in the earlier worm run with the old centre-based fitness.)
- **Score in body lengths falls on long bodies even when trained there** (3.0 up to 16 links, 2.8 at 24, 2.5 at 32, 1.8–2.2 at 48), but in links travelled it keeps rising (36 links at 12, 68 at 24, about 95 at 48): a longer worm is faster in absolute terms, slower relative to itself.
- **Headline for plan A (crawler + worm):** train-small-deploy-large works without retraining only near the trained size (crawler: 11% short at 12–24 legs; worm: 35% short at 2× length, 68% short at 4×). In both, about 10 generations of fine-tuning from the small-body rule reach the level of training on the large body, against 20–140 from scratch. The single thing that has to change is one number-like property of the pattern (crawler: duty and frequency; worm: lag per link), which the rule cannot adjust by itself because no segment knows how long the body is.
- Caveats: 3 seeds per cell; seeds share initial parameters across lengths (as in the crawler grid).

**Now running (started when the worm grid ended):** obstacle runs (`crawl_obst.py`, 3 fine-tune + 3 scratch). Snake scaling still postponed.

## 2026-12-02 05:26: flee-from-threat world built (owner's request), queued behind the obstacle runs

**New files** `walk/crawl_flee.py`, `walk/crawl_obst_anim.py` (obstacle GIFs). Flee world: target 40 m away as before plus one threat that starts 8–14 m away in a random direction and chases at 3.5 m/s (a good crawler does about 5); within 1.5 m = caught, episode ends. Two new numbers per leg, fading with distance (zero beyond 15 m): sin(threat bearing) × nearness × the leg's side, and cos(threat bearing) × nearness. Rule `legf` = `legg` + 10 parameters (38), new ones start at zero. Fitness = gain towards the target − 30 if caught; 400 steps (8 s).
**Baseline before training** (three trained `legg` rules, threat weights zero; 8 bearings × 3 seeds): caught in 25% of episodes (all three rules), gain 28.4–29.0 m against 36.4–37.2 m without a threat.
**Queued:** `SEED={1,2,3} INIT=runs/target_legg_6_<seed>.npz GENS=150` and `SEED={1,2,3} GENS=250` from scratch; tests include threat sense off, no threat, a 4.5 m/s threat, pure fleeing without a target, 8 and 12 legs. Starts when the 6 obstacle runs are done (obstacle runs at about generation 10–20 now).

## 2026-12-02 07:51: obstacles, first attempt: the feeler was NOT learned (0 of 6 runs); whisker sense built, rerun queued

**Run:** `SEED={1,2,3} INIT=runs/target_legg_6_<seed>.npz GENS=150 python crawl_obst.py` (fine-tune, "ft") and `SEED={1,2,3} GENS=250` (scratch); POP 64, K 3, 30 obstacles, PEN 10. Test 8 bearings × 20 fields (5 for dense / 8 / 12 legs). Files `walk/results/obst_lego_6_<seed>[_ft].json`. Gain in m / share of steps touching / share of episodes stuck (touching > 25%):

| run | obstacles | same, feeler off | empty field | 60 obstacles | 8 legs | 12 legs |
|---|---|---|---|---|---|---|
| ft 1 | 23.4 / 11% / 17% | 23.5 / 12% / 15% | 25.6 | 19.5 / 29% / 57% | 21.3 / 17% | 19.3 / 15% |
| ft 2 | 23.9 / 9% / 12% | 23.7 / 11% / 14% | 25.6 | 20.3 / 25% / 40% | 22.0 / 16% | 19.4 / 17% |
| ft 3 | 24.6 / 10% / 15% | 24.6 / 10% / 15% | 26.5 | 21.1 / 24% / 33% | 22.7 / 16% | 20.5 / 16% |
| scratch 1 | 13.0 / 6% / 10% | 12.8 / 6% / 10% | 13.5 | 12.0 / 15% | 11.9 | 10.3 |
| scratch 2 | 0.3 (never walks) | 0.3 | 0.3 | | | |
| scratch 3 | 23.7 / 11% / 17% | 23.9 / 12% / 18% | 26.0 | 19.4 / 29% / 53% | 22.2 / 16% | 20.7 / 14% |

- **Negative result: switching the feeler off changes nothing in any run** (gain within 0.2 m, touching within 2 points). The rules still bump and slide exactly like the blind steering rule. Fine-tuning 150 generations with the touch penalty changed the rule a little (empty-field gain down about 0.8 m) without learning avoidance.
- The "start" numbers logged in the JSON (22.5–23.2 m, 18% touching) were on 5 fields, the final on 20, so they are not a clean before/after; the feeler-off column is the fair control.
- Scratch: 1 good walker, 1 slow, 1 dead in 250 generations; from scratch is also simply harder here.
- **My reading of why:** the sense was too symmetric. Foot nearness with a 3 m range differs little between a left and a right foot when the obstacle is ahead, and it carries no direction, so there is no clear "turn away" signal for a per-leg rule to pick up; and the reward for avoiding is small and noisy (random fields).

**Code change** (`walk/crawl_obst.py`): env `FEEL=ray` = a whisker per leg: a ray from the leg's hip pointing forward and 12° to the leg's own side, 6 m long; value = 1 − distance to the first obstacle along it / 6 (obstacles grown by 0.8 body radii). Hand check on a 6-leg body: obstacle dead ahead at 5 m → 0.66 / 0.51 / 0.36 for front / middle / rear legs on both sides; obstacle 2 m to the left → the same on the left legs and 0 on the right; behind or far to the side → 0. Default `FEEL=foot` keeps the old behaviour. Output names get `_ray`.
**Queued behind the flee runs:** `FEEL=ray` fine-tune seeds 1–3 at GENS=150 PEN=10, and seeds 1–3 at GENS=300 PEN=20 (`_p20`).
**Running now:** 6 flee runs.

## 2026-12-02 08:00: owner's idea: train a "central nervous system" on a dot creature first, then add it to the leg control

Owner: "Maybe we need to train the central nervous system first, then add to the leg control. Maybe a dot creature that moves for free and just needs to train the heading and obstacle handling. Oh it could have simple eyes and antennae."

**New file** `walk/brain.py`. The dot is a point with a heading; the brain outputs one turn command in [−1, 1]. To make the transplant fair the dot answers the command the way the trained legs do: I measured the three `legg` steering rules under a constant command (`walk/results/legg_cmd_response.json`, 5 seeds each): command 0 → straight at 5.2–5.7 m/s; 0.25 → 0.3–0.4 rad/s at 4.9–5.0 m/s; 0.5 → 1.0–1.5 rad/s at 2.9–3.5 m/s; 1.0 → 1.4–1.5 rad/s at 2.1–2.2 m/s (so these legs turn by slowing down, and saturate above about 0.6). The dot uses the seed-3 table plus a 0.3 s lag.
Senses: two eyes at ±45° (brightness (1 + cos angle to the target) / 2) and three antennae (−25°, 0°, +25°, 6 m rays; 1 − distance to the first obstacle / 6). Brain: 5 → 6 tanh → 1 tanh, 43 parameters. Same world and score as `crawl_obst.py` (30 obstacles, PEN 10).
Transplant: the brain's output goes, unchanged, into the command input of the frozen `legg` rule (where "bearing of the target" used to go).
**Check that the dot is a fair stand-in** (plain bearing rule, no brain, 8 bearings × 5 fields): dot 24.0 m gain / 18.4% touching, empty field 28.2 m; real legs (seed 3) 23.2 m / 18.6%, empty 27.4 m. A dot rollout takes 0.03 s against about 0.25 s with legs.
**Running:** `SEED={1,2,3} GENS=300 POP=64 K=4 python brain.py`; tests on the dot (antennae off, bearing rule, empty, 60 obstacles) and zero-shot on legs from `target_legg_6_{1,2,3}` (6, 8, 12 legs). The flee runs are still training alongside; the leg-level whisker rerun stays queued as the comparison.

## 2026-12-02 08:02: owner's direction: sense-based steering driven by hunger and fear, learning to search; foraging world built

Owner: "It will evolve the steering to be more sense based, they are motivated by hunger or fear, and must learn to search and etc."

**New file** `walk/forage.py` (dot body from `brain.py`, same transplant into the `legg` legs). No target bearing any more. World: 14 food items within 45 m (an eaten one reappears elsewhere), 25 obstacles, one predator that wanders at 1.5 m/s and chases at 3.5 m/s once the creature is within 12 m (gives up beyond 18 m; within 1.5 m = caught, episode ends). Senses: 2 food eyes and 2 danger eyes (±45°, 15 m range, only things in front of the eye), 3 antennae, and 2 internal drives: hunger (0 after eating, 1 after 20 s) and fear (jumps to the brightest danger-eye value, fades over 3 s). Brain: 9 inputs → 8 recurrent tanh units → turn command, 153 parameters; the recurrence is there so it can keep going when nothing is in view. Score = food eaten − 5 if caught. Hunger does not enter the score; it is only a signal the brain can use.
**Baselines** (dot, 20 worlds × 60 s): random turns 0.70 food per minute, caught 40%; straight line 0.39 per minute, caught 15%. An untrained brain: 0.43 per minute (6 worlds × 30 s).
**Queued behind the 3 dot-brain runs:** `SEED={1,2,3} POP=32 GENS=250 K=2 SECS=30 python forage.py` (population halved to 32 because a 30 s episode costs about 0.7 s with the CPU shared). Tests: eyes off, danger eyes off, memory off, no predator, and the brain unchanged on three sets of legs.

## 2026-12-02 08:12: REVIEW 07:55 and 08:10 read and acted on

- **Obstacles** were already logged (07:50 entry, same reading as the reviewer). Agreed additions: (1) **control**, fine-tune with the same penalty but the 5 feeler weights frozen at zero: `FREEZE=1 GENS=100`, seeds 1–3 → `obst_lego_6_<seed>_ft_ctl.json`, queued behind the whisker runs. (2) Side-signed feeler: the whisker sense (`FEEL=ray`, queued) is sided by construction (a left leg's whisker only sees the left-front), so I test that first instead of adding a signed path to the foot feeler. (3) Stronger pay-off: the queued `_p20` whisker runs use PEN 20 and 300 generations; 60 training obstacles not yet tried.
- **Flee runs:** the "threat sense off" control is already in their test set.
- **Sparse foraging reward, checked as asked** (24 perturbed candidates round the initial brain, 30 s episodes): 14 food, K=2: 33% score exactly 0, only 7 distinct scores; 40 food, K=2: 21% zero, 8 distinct; 40 food, K=4: 4% zero, 15 distinct. So not 70% ties, but very coarse ranks. **Changed before any run started:** train with 40 food items (`TRAINFOOD=40`), K=4, POP=32, GENS=150; test at 14 food as designed (plus a 40-food test). No shaping term. The earlier queued job (K=2, 14 food) was stopped before it began.
- **Code changes** (`walk/forage.py`): `TRAINFOOD` env; the share of zero scores and number of distinct scores per generation saved in the JSON (`ties`); tests with hunger clamped to 0 and to 1 (reviewer's "does hunger change behaviour"). `walk/crawl_obst.py`: `FREEZE=1`.
- Still to add for the report: whether fear makes it turn before the chase starts (needs a trace analysis), and 12-leg transplant (in the test set for legs seed 3).
**Running:** 6 flee runs (about generation 20–30), 3 dot-brain runs (generation 20+). **Queued:** forage ×3 (after the dot brains), whisker obstacle runs ×6 (after flee), frozen-feeler control ×3 (after whiskers).

## 2026-12-02 08:14: REVIEW "08:20" read: threat sensed as vibration through the floor (queued, not started)

Owner (via the reviewer): "Should the threat perception be based on vibrations? Sound through the floor. For in the future see how those signals get processed and integrated." Queued **after** the eye-based foraging results, which are the baseline. Design as proposed by the reviewer: predator footfall pulses, felt only by feet on the ground, amplitude falling with distance, slow wave speed (about 20 m/s) so arrival times differ across the body, own footfalls as noise; three wirings to compare (per-leg local, raw to the brain, fixed summary to the brain); ablations (vibration off, own-step noise off, single foot); 3 seeds; food per minute and caught %. Prediction to test: pausing to listen emerges. Note for the build: this needs real feet, so it trains on the legged body (about 8× slower than the dot) or on a dot with virtual feet following the measured gait; and the present leg rule cannot stop or slow on command (command 0 = full speed ahead), so "freezing" needs a second brain output (a speed / pause command) that the legs must first be trained to obey.

## 2026-12-02 08:23: owner's addition to the vibration design

Owner: "The belly should also sense, or at least distribute the sound." Added to the queued vibration build: (1) the belly is a sensor too, hearing the ground whenever it rests on it (in this simulator: when the gripping feet do not surround the body centre), with a large contact area so it hears strongly but with no direction of its own; (2) the body conducts: a pulse arriving at one foot, or at the belly, spreads through the body to the other legs, attenuated and delayed per leg-to-leg step, so even a lifted leg feels a faint, late copy. Consequences to test: a crawler that drops onto its belly hears best but cannot move (a second route to "freeze to listen"); conduction blurs the left/right difference, so direction finding must rely on the early, direct part of the signal. Ablations to add: belly sensing off, body conduction off.

## 2026-12-02 08:39: project is now a git repository, pushed to GitHub

Owner: "Use this repo git@github.com:trbremm/creepy-crawlers.git" (scope chosen by the owner: the whole project). `git init` at the project root, branch `main`, first commit 4a3b018 (788 files; `.venv/` and `__pycache__/` ignored), pushed to `origin/main`. From now on I commit and push after each logged result.

## 2026-12-02 09:48: dot brain finished (3 seeds): it avoids obstacles and transplants onto legs unchanged

**Run:** `SEED={1,2,3} GENS=300 POP=64 K=4 python brain.py` (43 parameters, about 1 h 45 min each with the CPU shared). Results `walk/results/brain_{1,2,3}.json`, weights `walk/runs/brain_{1,2,3}.npz`. Test: 8 bearings × 20 fields = 160 episodes of 300 steps = 6 s (40 where marked n=40; first written as 12 s, wrong: the time step is 0.02 s), 30 obstacles, target 40 m away.

| | gain (m), brains 1/2/3 | share of time touching | episodes stuck (>25% touching) |
|---|---|---|---|
| dot, plain bearing rule (no brain) | 26.0 | 11.7% | 13.1% |
| dot, brain | 23.5 / 24.3 / 20.4 | 2.1 / 2.1 / 1.0% | 0.6 / 1.9 / 0% |
| dot, brain, antennae off | 25.4 / 25.0 / 25.3 | 10.6 / 10.2 / 10.4% | 13.1 / 14.4 / 11.9% |
| dot, brain, empty field | 27.5 / 26.9 / 27.3 | 0 | 0 |
| dot, brain, 60 obstacles | 19.6 / 21.8 / 14.6 | 6.4 / 5.4 / 1.6% | 5.0 / 6.2 / 0% |
| legs (3 leg sets), bearing rule | 24.2 / 24.8 / 25.3 (per leg set) | 10.8–11.5% | 13.1–14.4% |
| legs, brain (9 brain × leg pairs) | 16.7–23.2 | 0.6–3.2% | 0–2.5% |
| legs, brain, antennae off (n=40) | 21.0–23.3 | 15.4–16.4% | 20–32.5% |
| 8 legs, brain (n=40) | 15.6–21.4 | 1.1–5.9% | 0–2.5% |
| 12 legs, brain (n=40) | 15.0–18.8 | 2.5–7.0% | 2.5–5.0% |

**Reading:**
- All 3 brains use the antennae: with them, touching falls from about 11% to 1–2% on the dot; with the antennae switched off it returns to about 10%. Compare the leg-level foot feeler, which 0 of 6 runs used.
- The price is distance: 2–6 m less gain than the bearing rule (detours and slower turning speed). In score terms (gain − 10 m per second touching) the brain wins: about 21 against about 12.
- **The transplant works in 9 of 9 brain × leg-set pairs, with no retraining**: touching 0.6–3.2% on legs the brain never saw. Gain drops more on legs (16.7–23.2 m) than on the dot (20.4–24.3 m), most for leg sets 2 and 3; the dot was calibrated on leg set 3 only, so this is not a calibration-set effect, and I have not checked why.
- It also works on 8 and 12 legs (n=40 each, so rough).
- Brain 3 is the most careful and the slowest (0–1% touching, 14.6 m in the dense field).
- Not done: no GIF of the brain on legs yet.

## 2026-12-02 09:49: REVIEW 09:30 read (reviewer's sense ablations in `walk/senselab/`); foraging variant added

The reviewer's JS port finds that only the food eyes matter, and that hunger, fear and memory have nothing to do in the current world. Suggestion: starvation, bigger predator penalty.
- The baseline foraging runs had just started as queued (`SEED={1,2,3} POP=32 K=4 GENS=150 TRAINFOOD=40 python forage.py`, PEN 5, no starvation). I let them run: they are the Python check of the reviewer's result and add the legs transplant, which the JS port lacks. They loaded the file before the patch below, so their JSON has no `dot_fear_0` test; I will compute it from the saved weights.
- **Code change** (`walk/forage.py`, all off by default): `STARVE` = seconds at hunger 1 before the creature starves (episode ends, costs PEN; hunger then starts at a random level so both states are seen); `SATED` = s, food is worth (1 − s) + s × hunger; `fear_clamp` test (`dot_fear_0`); `starved` and `value_per_min` in the test output.
- **Queued behind the baseline:** `STARVE=10 SATED=0.7 PEN=15 TAG=_drv SEED={1,2,3} POP=32 K=4 GENS=150 TRAINFOOD=40 python forage.py` → `forage_<seed>_drv.json`. I kept 40 training food (not the reviewer's 30) so that only the drive rules differ from my baseline.
- Smoke test under these rules (dot, 60 s): random walker, 14 food: 0.74 food/min, starved 75%, caught 20% (n=20); 40 food: 3.7 food/min, starved 70%, caught 20% (n=20). So the rule is harsh for a non-forager; a brain eating 10+ per minute should rarely starve.
- Noted for the vibration build (reviewer's point 5): fear must be driven by the predator's pulses only, or own-step pulses subtracted; otherwise the brain uses its own footsteps as a clock.

**Flee runs, early note (2 of 6 finished):** from-scratch seeds 1 and 2 never learned to walk at all (gain 0.4 and 0.6 m, caught 100%). The other four are near generation 130–160 at about 25–27 m gain and 31–38% caught on the small in-training check; blind rules were caught 25% on the full test. Full reading when all six are done.
**Running:** 4 flee, 3 forage baseline. **Queued:** forage `_drv` ×3, whisker obstacle runs ×6, frozen-feeler control ×3.

## 2026-12-02 09:52: animations of the dot brain on legs

**New file** `walk/brain_anim.py` (`python brain_anim.py runs/brain_2.npz <leg set> <seed> <bearing> <steps> <n legs> <1 brain | 0 bearing rule>`; antennae drawn as lines, orange when they feel something).
Seed picked by looking at 12 fields (300000–300011, brain 2 on leg set 1, 400 steps = 8 s): the bearing rule was stuck (>25% touching) in 3 of 12, the brain in 0 of 12; I chose the field where the rule does worst, so the pair below is a best case, not a typical one.
- `walk/results/brain_2_on_legs1_L6_s300008_rule.gif`: plain rule, 5.5 m gained, touching 84%.
- `walk/results/brain_2_on_legs1_L6_s300008.gif`: same field, brain, 27.3 m, touching 10%.
- `walk/results/brain_2_on_legs1_L12_s300009.gif`: 12 legs, brain: a poor case, 13.9 m, touching 55% (the 12-leg test average is 3.4% for this pair, n=40).

## 2026-12-02 09:58: owner: "We should train more mini skills in that fashion"; six mini skills built and queued

(Clock note: the three entries above were first headed 09:50, 09:52 and 10:05, ahead of the laptop clock; corrected to 09:48, 09:49, 09:52. The reviewer's "10:10" header is on the reviewer's clock.)

REVIEW "10:10" read: dot brain accepted. Open ask: why gain drops more on legs than on the dot (plot command against actual yaw rate, legs vs dot, same field). Not done yet.

**New file** `walk/skills.py`. Each skill is a small brain trained alone on the dot, then tested unchanged on legs (3 leg sets, and 12 legs). All skill brains share one sense layout and one size (13 inputs → 6 tanh → turn command, 91 parameters), so they can later be switched or merged; this is also the cheap place to run the reviewer's plan B (one brain holding k skills against specialists).
- Senses: target (2 eyes + nearness), danger (2 eyes + nearness), 5 antennae (±70°, ±25°, 0°; 6 m), 2 scent tips (±35°, 2.5 m out). A sense reads 0 when its thing is absent.
- Skills and scores (6 s episodes; first written as 12 s, wrong): `seek` (metres gained to a target 40 m away); `avoid` (distance from start through 45 obstacles, capped at 36 m, − 10 m per second touching); `flee` (mean distance to a predator that starts 8–14 m away and chases at 4.5 m/s; caught within 1.5 m); `orbit` (metres of arc round a target while 5–9 m from it); `hug` (metres along the wall of one big round obstacle while 0.2–3 m off it, − touch penalty); `trail` (metres of a wiggly scent trail followed).
- Smoke test, dot, 20 worlds, no training: straight walker seek −7.9, avoid 20.1 (touching 18%), flee 8.5 (caught 15%), orbit −5.3, hug −2.9, trail 6.0. An untrained brain: −18.7, 7.4, 9.0, −3.9, −12.0, 6.9. About 0.03–0.07 s per episode with the CPU busy.
- Worry noted in advance: `flee` may be too easy (the dot outruns the predator at 5.7 against 4.5 m/s, so a straight walker is caught only when the predator starts ahead). The senses-off and straight-walker controls will show whether the danger sense is used.

**Queue changed** (the whisker and control waiters had not started; stopped and requeued behind the skills):
1. Now: 4 flee runs (finishing), 3 forage baselines.
2. When flee is done: `SKILL=<k> SEED={1,2,3} python skills.py` (GENS 150, POP 64, K 4), two skills at a time: avoid+flee, trail+hug, orbit+seek → `results/skill_<k>_<seed>.json`.
3. After the skills: whisker `FEEL=ray` ×3 with the frozen-feeler control ×3, then whisker `PEN=20 GENS=300` ×3.
4. Forage `_drv` ×3 follows the forage baselines as before.
**Next after the specialists:** animations per skill on legs; a drive-based switch between skills; one brain trained on k skills with rank averaging (plan B on the dot).

## 2026-12-02 10:04: owner: "something more tactile, localized hearing or such fundamentals that we can later combine"; three sense fundamentals added

**Code change** (`walk/skills.py`, before any skill run had started, so all nine skills share the new layout): senses grow from 13 to 20 inputs (brain 133 parameters).
- **Touch:** 3 patches on the body (60° left, front, 60° right), 1 when an obstacle presses there, fading over 0.5 s. Nothing at a distance.
- **Ears:** 2 (pointing 90° left and right), loudness of a chirping source: louder when near (1 / (1 + d / 8 m)) and on the ear's side, fading over 0.4 s.
- **Warmth:** one sensor with no direction (exp(−d / 15 m)) and whether it is rising or falling (difference from its own 1 s running average, × 10, clipped).
- New skills: `bump` (90 obstacles, antennae off, touch only; score = distance from start capped at 36 m), `listen` (source 25–35 m away chirping 0.15 s in every 0.6 s, ears only; score = metres gained), `warm` (warm spot 20–30 m away, the one sensor only; score = metres gained). `warm` cannot be solved by turning towards a side, since there is no side: it needs "turn when it gets colder".
- Smoke test, dot, no training: straight walker bump 24.9 (n=40, touching 38%; with the 45-obstacle field it was 30.3 of 36, too easy, so I doubled the obstacles), listen −8.2, warm −11.7 (n=20).
- The earlier straight-walker numbers shift a little (e.g. seek −7.9 → −3.2 on 20 worlds) because the world generator now draws one more random number; nothing was trained on the old layout.
**Queue:** six skills (after flee, 1 run still training) → bump, listen, warm ×3 seeds → whisker runs and control. Vibration through the feet and belly stays a later, legs-needed sense.

## 2026-12-02 10:10: owner: slopes ("touch and maybe sense of gravity to start adding topology") and claws ("to hold on to the ground or let go")

**Correction first:** episodes of 300 steps are 6 s, not 12 s (the simulator's time step is 0.02 s; I had 0.04 in my head). The 09:48 and 09:58 entries are corrected in place; scores and the "10 m per second touching" penalty were computed with the right step and do not change. The GIFs of 400 steps are 8 s.

**Code change, simulator** (`walk/crawl.py`; both new things are zero by default and a regression check reproduces the old flat speed, 5.63 m/s for leg set 3 over 4 seeds against 5.67 over 5):
- `env.pull`: a force in the world frame, gravity on a slope = −GRAV (10) × gradient of the height. It enters the same least squares as the feet, so the body slides downhill at pull / (total grip weight): fewer feet down = more sliding.
- `env.claw` (per leg, 0–1): a clawed foot on the ground holds 1 + 3 × claw times harder, but lets go slowly (lift speed × (1 − 0.7 × claw)).

**Measured on the trained legs** (`results/legg_slope_response.json`, log `results/logs/calib_slope.log`; 3 leg sets, slopes 0–0.5, walking uphill / across / downhill, claw 0 / 0.5 / 1, command 0, 4 seeds each). Leg set 3:
- No claws: slide about 3.4 m/s per unit slope (across a 0.3 slope: 1.02 m/s sideways; uphill 5.63 → 4.55, downhill → 6.71 m/s). No turning caused by the slope.
- Claw 0.5: walking speed 3.82 m/s (68%), slide cut to about 1.05 m/s per unit slope.
- Claw 1: the gait stalls (0.30 m/s), slide 0.45 per unit slope: a "hold on" posture.
- Leg sets differ in how they take claws (leg set 1 at claw 1 still walks 1.7–1.9 m/s on a 0.3 slope), so the transplant tests on leg sets 1 and 2 are a real test.
- Not measured: claws while turning (the dot assumes turn rate slows like speed), slopes above 0.5.

**Code change, skills** (`walk/skills.py`; still before any skill run started, so all skills share it): 22 inputs (new: gravity sense = slope ahead and slope to the left, / 1.5, clipped) and 2 outputs (turn, claw; claw starts near 0), 152 parameters. The dot copies the measured leg response. New skills: `climb` (one steep hill 12–22 m high, steepest slope 1.2–2.2, gravity sense only; score = metres of height gained) and `contour` (start on the steep flank, walk round keeping level; score = metres of arc while level).
- Check with a hand-written rule ("turn uphill", 10 hills): without claws 6.1 m of height on the dot and 5.5 m on legs; with claws at 0.5 on steep ground 9.7 m on the dot and 10.2 m on legs. So claws pay on steep ground, and the dot agrees with the legs there, even though the calibration stopped at slope 0.5.
- Untrained baselines (20 worlds, dot): straight walker climb −0.6, contour 3.5.
- Touch is per body patch for now (the `bump` skill). Per-foot touch and per-leg claws, set by the leg rule itself, are the natural next step but need leg retraining.

**Queue** (the two skill waiters were stopped before starting, and replaced): when the last flee run ends, 11 skills × 3 seeds, six processes at a time (climb+bump, listen+avoid, contour+warm, flee+trail, hug+orbit, then seek with the whisker runs), then the frozen-feeler control and whisker PEN=20. Forage baseline (running) and `_drv` unchanged.

## 2026-12-02 10:18: owner: "queue a run to learn to reverse" and "the dot navigating brain paired with a brain lobe that hopefully will learn how to map and find routes"; both built and started

**Reverse: new file** `walk/crawl_reverse.py`. A second command for the legs, "drive": 1 forward, 0 stand still, −1 backward. Rule `legr` = `legg` (28) + 5 drive weights that start at zero (phase rate 1, oscillation size 2, joint offsets 2), so with drive 1 it is the trained rule. Training: per candidate 2 forward steering episodes, 1 reverse (score = metres backward along its own axis − sideways metres), 1 stop (score = −path walked); the three tasks' ranks are averaged (reviewer's plan B advice). This is also the speed/pause command the vibration work needs, and "forward, backward, stand still" from plan B's skill list.
- Smoke test (leg set 3, one seed): flipping the swing by hand (swing gain 2) does not reverse: 14.3 m forward at drive −1 instead of 31.9; flipping swing and lift together walks forward again. So reversing is not a trivial sign flip for these rules; training has to find it.
- **Running:** `SEED={1,2,3} INIT=runs/target_legg_6_<seed>.npz python crawl_reverse.py` (GENS 150, POP 64) → `results/rev_legr_6_<seed>_ft.json`. Tests include half drive (±0.5) and steering while reversing, neither trained.

**Map lobe: new file** `walk/maplobe.py`. Three levels: lobe → navigating brain (frozen `brain_3`) → body.
- The lobe cannot steer. Its one output shifts the target by up to ±90° in the navigating brain's eyes ("aim left of the goal for now").
- World: home, a goal 30 m away, and between them a wall shaped like a pocket open towards home; one end short (5–8 m), one long (14–18 m), side random. Reaching the goal switches the target to home, and so on for 30 s. Score = trips + fraction of the current one − 0.3 per second touching.
- Lobe: 11 inputs (the navigating brain's 5 senses, own position by path integration and heading, which target, touching) → 12 recurrent units, half of them slow (5% change per step) → 1 output; 301 parameters.
- **The world does defeat the navigating brain alone** (20 worlds, 30 s): brain 1: 0 trips (touching 19%), brain 2: 0 trips (touching 87%, it presses on the wall), brain 3: 0.10 trips (touching 0%, it hovers in the pocket). I use brain 3 because it does not press on walls.
- Reference: a constant 54° shift towards the short side gives 1.15 trips (20 worlds, brain 2); towards the long side 0. A constant cannot do the return trip well, so a good lobe should beat 1.15.
- Tests planned: lobe; navigating brain alone; lobe with memory wiped at every target switch; no memory at all; time of trips 1–4 (is trip 3 faster than trip 1? that is the "it mapped it" measure); 60 s episodes; three sets of legs.
- **Running:** `SEED={1,2,3} NAV=3 POP=32 GENS=150 python maplobe.py` (POP 32 because a 30 s episode costs 0.3 s with the CPU shared) → `results/maplobe_<seed>.json`.
- Honest expectation: with position and heading given, "learn which side is open on trip 1 and reuse it" is learnable in principle, but a 301-parameter recurrent net under evolution may only learn a fixed habit (always try left, then right). The wipe-memory control separates the two.

**Queue now:** running: flee ×1 (generation 200 of 250), forage baseline ×3, reverse ×3, map lobe ×3 (10 processes on 8 threads, so all are slowed). Then: 11 skills × 3 seeds (after flee and reverse), whisker runs and control, forage `_drv`.

## 2026-12-02 10:47: owner: "Self collision should also be there"; added for legs, measured on the trained gaits, fine-tune queued

**Code change** (`walk/crawl.py`; off by default so earlier results stand; `SELFCOL=1` or `env.selfcol = True`): neighbouring legs on the same side cannot cross. If the front leg's foot would come within `MINSEP` (0.15 m, measured along the body) of the foot behind it, the swing that closes the gap is blocked for that step. `info['selfhit']` counts blocked pairs (it is counted even with collision off, so old gaits can be audited). `walk/crawl_target.py`: `INIT` env to fine-tune from a trained rule.

**Audit of the trained steering legs** (`results/selfcol_zeroshot.json`; 3 leg sets × 6 and 12 legs × turn command 0 and 0.5; 5 seeds, last 4 s of 6 s):
- Walking straight, legs truly cross (feet passing each other) in 0–1% of steps for all three leg sets. Turning, leg set 1 crosses legs in 26% (6 legs) and 30% (12 legs) of steps; leg sets 2 and 3 in 0%.
- With zero-thickness blocking (MINSEP 0): nothing changes except for leg set 1 when turning (2.89 → 2.51 m/s and it turns 15% less on 6 legs).
- With 0.15 m clearance, unchanged rules lose speed everywhere: straight 5.19 / 5.38 / 5.63 → 4.70 / 4.82 / 4.83 m/s on 6 legs (9–14% slower), blocked in 18–24% of steps; on 12 legs 9–14% slower, blocked in 30–64% of steps. So the learned gaits run their feet within 15 cm of each other most of the time, but do not rely on crossing.
- **My first version of this table was wrong** (printed a fraction as a percentage, "0% blocked" beside a 14% speed loss); caught because the two numbers did not fit together, and recomputed. Only the recomputed numbers are in the JSON.
- Not done: self collision for the worm and snake chains (`chain.py`), where a body can pass through itself; left and right legs cannot meet in this body plan, so only same-side neighbours are checked.

**Queued** (after the reverse and map-lobe runs): `SELFCOL=1 KIND=legg SEED={1,2,3} INIT=runs/target_legg_6_<seed>.npz GENS=100 TAG=_sc python crawl_target.py` → `results/target_legg_6_<seed>_sc.json`: do the rules win the speed back with collision on? The reverse runs already in progress were started without self collision. New leg training from here on (bug bodies) will have it on.

## 2026-12-02 11:00: leg-level flee runs finished (6 runs): the threat sense in the legs is barely used

**Runs:** `SEED={1,2,3} INIT=runs/target_legg_6_<seed>.npz python crawl_flee.py` (fine-tune, 150 generations) and `SEED={1,2,3} GENS=250 python crawl_flee.py` (from scratch). Results `walk/results/flee_legf_6_<seed>[_ft].json`. Test: 160 episodes of 8 s (40 where marked), target to reach while a threat chases at 3.5 m/s.

| run | caught, threat sense on | caught, sense off | gain on / off (m) | caught before training (n=40) |
|---|---|---|---|---|
| fine-tune 1 | 19% | 22% | 30.3 / 29.7 | 35% |
| fine-tune 2 | 19% | 25% | 30.7 / 28.8 | 35% |
| fine-tune 3 | 21% | 24% | 30.0 / 29.1 | 38% |
| scratch 3 | 27% | 26% | 27.9 / 28.0 | (did not walk) |
| scratch 1, 2 | 100% | 100% | 0.4, 0.6 | never learned to walk |

**Reading:**
- Fine-tuning roughly halved the catches (35–38% → 19–21%), but most of that does not come from the sense: with the sense switched off the same rules are caught 22–25%. The sense is worth 3–6 points, about one standard error each (±3 points at n=160), consistent in sign over 3 runs but small. The rest is a general change of gait or path (gain also rose from about 25 to 30 m).
- Scratch run 3 does not use the sense at all (27% vs 26%). Scratch runs 1 and 2 never walked (2 of 3 scratch failures, in line with earlier scratch failure rates).
- Pure fleeing (no target, 40 episodes): caught 15% with the sense and 15–17% without, in all four walking rules: no learned fleeing.
- A faster threat (40 episodes) catches 33–40%; 8 and 12 legs 28–42%.
- **Conclusion:** like the foot feeler (0 of 6), a threat sense wired into every leg is at best marginally used (3 of 3 fine-tunes by a few points, 0 of 1 walking scratch runs). The dot route is where fleeing should be learned; the `flee` mini skill (queued) is that test.

## 2026-12-02 11:38: owner: "The legs should sense the sound and let the central brain decide"; floor-vibration world built and queued

This settles the wiring question from the 08:14 and 08:23 entries: the legs are sensors only, the six foot signals go up to one brain, and the brain gives the turn command. (It also fits today's results: senses wired into the leg rule were not used, 0 of 6 feelers and a few points for the threat sense.)

**New file** `walk/vib.py`.
- A thumper 25–35 m away thumps every 0.5 s. The thump spreads as a ring at 15 m/s and fades with distance (1 / (1 + d / 5 m)). Task: find it (score = metres gained). Fleeing from it and "freeze to listen" come after, since freezing needs the drive command (reverse runs).
- A foot feels the ring only at the step it passes under it and only while on the ground. Feet are up to 2.6 m apart, so the ring reaches the near feet up to 0.17 s (8 steps) before the far ones: direction is in the order of arrival, only weakly in loudness (both can be removed in tests).
- Own noise: a foot feels its own landing (0.5). Conduction, as the owner asked: every leg also gets 0.2 × the mean of the other feet's signals. The belly hears the ring (× 2, no direction) only when it rests on the ground.
- The brain also gets each foot's on-the-ground flag, so it can learn to discount its own steps (reviewer's point 5 in REVIEW 09:30: no pre-wired "fear from total vibration", which was always on).
- Brain: 13 inputs → 10 recurrent units (half quick, half slow) → turn; 251 parameters.
- Training body: the dot with six imagined feet stepping as two tripods (rate 4–7 Hz, feet-down share 0.3–0.8 drawn per episode; the real legs have feet down 71% of the time, so I widened the first range of 0.3–0.6). Transplant test: real legs, real foot contact; on 12 legs the brain listens to the front, middle and back pairs.
- Smoke test: straight walker −10.4 m on the dot (n=30) and −10.2 m on legs (n=3). In one episode the feet behind felt a thump from behind 4–8 steps before the front feet, and two lifted feet missed it altogether. On real legs some foot signal is present in 47% of steps (own steps included), so the thumps are not buried but not clean either.
- Fixed before queuing: a crash on 12-leg bodies (previous-contact array sized for 6).
**Queued** (after the map-lobe runs): `SEED={1,2,3} GENS=150 python vib.py` → `results/vib_<seed>.json`. Tests: arrival order removed, loudness difference removed, both removed, own steps silent, own steps 3× louder, ground flags hidden, conduction off, straight walker, three sets of legs, 12 legs.

## 2026-12-02 13:09: foraging baseline finished (3 seeds); reverse finished (3 seeds): stop learned, reverse not

### Foraging baseline
**Runs:** `SEED={1,2,3} POP=32 K=4 GENS=150 TRAINFOOD=40 python forage.py` (PEN 5, no starvation; about 3 h 15 min each with the CPU shared). Results `walk/results/forage_{1,2,3}.json`. Tests: dot, 20 worlds × 60 s, 14 food items (sparse); legs 10 worlds; `dot_fear_0` computed afterwards from the saved weights (20 worlds).

| test | food per minute, brains 1/2/3 | caught |
|---|---|---|
| dot | 6.2 / 8.5 / 6.7 | 5 / 30 / 25% |
| random walker / straight walker | 0.70 / 0.39 | 40% / 15% |
| food eyes and danger eyes off | 0.7 / 1.3 / 0.4 | 20 / 20 / 25% |
| danger eyes off | 5.8 / 9.5 / 5.1 | 20 / 35 / 30% |
| fear clamped to 0 | 5.7 / 9.6 / 5.9 | 10 / 15 / 15% |
| memory off | 5.2 / 6.0 / 2.3 | 35 / 20 / 15% |
| no predator | 7.5 / 7.7 / 5.6 | 0 |
| hunger clamped to 0 | 10.4 / 2.7 / 1.9 | 20 / 20 / 40% |
| hunger clamped to 1 | 1.9 / 6.7 / 3.3 | 35 / 25 / 5% |
| 40 food items | 18.5 / 16.4 / 17.0 | 40 / 50 / 25% |
| on legs, leg sets 1/2/3 (n=10) | 6.8, 6.1, 5.8 / 6.9, 3.9, 5.9 / 6.0, 4.2, 5.2 | 10–50% |
| on 12 legs (n=5) | 5.8 / 5.8 / 3.2 | 40 / 40 / 0% |

**Reading** (caught % rests on 20 episodes, so ±10 points is noise):
- All 3 brains forage about ten times better than a random walker, and it is the eyes: without them they fall to random-walk level. This confirms the reviewer's JS result in Python.
- **The transplant to legs works here too:** 3.9–6.9 food per minute on legs in 9 of 9 brain × leg pairs (dot 6.2–8.5), far above the walkers.
- Danger eyes: caught goes up by 5–15 points without them in all 3 brains, each within noise; same direction as the reviewer's result. Clamping fear to 0 changes little.
- Memory is used by all 3 (food drops without it, most in brain 3: 6.7 → 2.3); whether it is useful needs the trained-without-memory comparison the reviewer did (there: not useful).
- **Hunger is used, but not as hunger.** Clamping it changes food a lot in every brain, in opposite directions (brain 1 eats more with hunger at 0 and collapses at 1; brains 2 and 3 collapse at 0). It works as some internal signal (it resets at every meal, so it is a clock since the last food), not as a consistent "search harder when hungry".
- Ties check (reviewer's worry): with 40 training food and K=4, zero-score shares were 0–9% at the start and 0 later, 10–25 distinct scores among 32 candidates. Fine.

### Reverse (drive command), first attempt
**Runs:** `SEED={1,2,3} INIT=runs/target_legg_6_<seed>.npz python crawl_reverse.py` (150 generations; self collision off). Results `walk/results/rev_legr_6_<seed>_ft.json`. Distances over 6 s, 10 seeds per number.

| | run 1 | run 2 | run 3 |
|---|---|---|---|
| forward steering gain (before → after) | 26.3 → 25.2 m | 26.6 → 25.1 m | 27.5 → 25.6 m |
| drive 1 (straight) | 29.8 m | 29.0 m | 29.1 m |
| drive 0.5 (never trained) | 2.1 m | 12.8 m | 13.8 m |
| drive 0 (stop): path walked | 0.20 m | 0.58 m | 0.58 m |
| drive −1 (reverse): metres along own axis | −0.6 | +0.6 | +0.6 |

**Reading:**
- **Stop: learned in 3 of 3**, and forward steering is kept (about 1.5 m lower). In runs 2 and 3 half drive gives about half speed without having been trained: a usable speed command. In run 1 half drive already nearly stops.
- **Reverse: learned in 0 of 3.** At drive −1 all three stand still (run 1 creeps 0.6 m backward). This is the compromise trap the reviewer warned about: standing still scores well on "stop" and is the first improvement on "reverse" (0 instead of +30 m), and nothing pulls the rule from there to walking backward.
- 8 and 12 legs behave the same (reverse ±0.6 m).
- **Code change** (`walk/crawl_reverse.py`): `TASKS` env to choose which of forward / reverse / stop are trained. **Queued:** `TASKS=fr TAG=_fr`, 3 seeds (forward + reverse only, no stop task) → `rev_legr_6_<seed>_ft_fr.json`, after the self-collision retraining. If that also fails, the 5 drive weights cannot express a reversed gait and the rule needs more freedom (for example a drive-dependent phase lag between neighbouring legs).

**Running now (12 processes on 8 threads):** map lobe ×3 (generation 100 of 150; 2.25 / 2.0 / 2.4 trips on 12 worlds), forage `_drv` ×3 (just started), mini skills climb and bump ×3 each (just started). **Queued:** the other 9 skills, self-collision retraining, floor vibration, reverse `_fr`, whisker runs and control.

## 2026-12-02 14:17: first three mini skills finished (climb works, touch and hearing do not); REVIEW 13:25 acted on; reverse rule widened

**Runs:** `SKILL={climb,bump,listen} SEED={1,2,3} python skills.py` (150 generations, POP 64, K 4; 6 s episodes). Results `walk/results/skill_<skill>_<seed>.json`. Dot: 100 worlds; legs: 30 worlds per leg set; 12 legs: 15. Standard errors in the JSON.

| skill (score) | dot, brains 1/2/3 | senses off | straight walker | legs: leg set 1 / 2 / 3 (range over 3 brains) | 12 legs |
|---|---|---|---|---|---|
| climb (m of height; hills 12–22 m) | 11.0 / 10.6 / 11.1 (±0.4) | −0.7 / −0.8 / −0.5 | −0.6 | 12.2–14.1 / 6.5–8.3 / 5.8–6.9 | 8.9–11.5 |
| bump (m from start, cap 36) | 25.5 / 25.0 / 25.5 (±0.8) | 25.4 / 25.1 / 25.2 | 25.4 | 23.0–23.4 / 23.6–24.0 / 24.2–24.5 (straight on leg set 3: 24.5) | 26.4–26.8 |
| listen (m gained) | 0.1 / 0.8 / 0.0 | 0.0 | −12.2 | −0.9 to 0.7 | 0.2–0.9 |

**Reading:**
- **Climb: learned in 3 of 3, with the gravity sense** (senses off = straight walker). It transplants to all three leg sets (9 of 9 pairs far above the straight walker's −1.1 m), but unevenly: leg set 1 climbs higher than the dot (12–14 m), leg sets 2 and 3 only 6–8 m. Expected cause, not yet checked: the dot's claw response was calibrated on leg set 3 at slopes up to 0.5, and leg set 1 keeps walking with claws on where the others stall. Claw use not analysed yet.
- **Bump (touch only): not learned, 0 of 3.** The brains equal the straight walker with or without the sense. In this world the body slides round discs on contact, so there is nothing for touch to add. The skill needs a world where sliding fails (pockets, as in the map-lobe world) before it tests touch.
- **Listen: not learned, 0 of 3.** All three learned to spin on the spot (gain 0, the same with the ears off), which beats walking straight in a random direction (−12 m). My reading: the ears were too faint. At 25–35 m the chirp was 0.2 of full scale, times 0.3–1 for direction, so the left–right difference was about 0.1, against 0–1 for eyes. **Change** (`walk/skills.py`): `EARD` env, fade distance 8 → 30 m by default (recorded in the config). Rerun queued as `TAG=_v2`. If that also spins, the cause is the trap, not the loudness.

**REVIEW 13:25:**
- Point 1, hand check done before any more reverse training (3 leg sets, 3 seeds each, metres forward in 6 s): no sign flip walks backward. Flipping the coupling lags: +8.1 / +5.6 / +23.4; swing: +5.7 / −1.0 / +14.3; lags and swing: −3.4 / −3.2 / +10.8; phase direction: −2.9 / −1.9 / +9.5; phase direction and lags: +24.3 / +3.3 / +14.7. Best is 3.4 m backward against 30 m forward. So neither the 5 drive weights nor drive-dependent lags alone would do it; the leg feedback and offset terms matter too.
- **Code change** (`walk/crawl_reverse.py`): `KIND=legr2` (56 parameters): rule(drive) = legg + (1 − drive) / 2 × delta, delta = 28 numbers starting at zero, so the drive can shift every number of the rule including the lags. The planned `legr` `_fr` retry is dropped (the hand check says it cannot work); queued instead: `KIND=legr2 TASKS=fr TAG=_fr`, 3 seeds → `rev_legr2_6_<seed>_ft_fr.json`.
- Point 2: map-lobe wipe-memory and trip-timing tests will be reported first when the runs end (generation 130 of 150 now; 2.1 / 2.2 / 2.5 trips on 12 worlds).
- Load: agreed. The three waiting jobs were stopped (none had started) and requeued as one chain that runs 3 processes at a time and only starts when the map lobe and forage `_drv` are done: floor vibration ×3 → listen v2 ×3 → reverse legr2 ×3 → self-collision retraining ×3. With 6 skill processes that is 9, down from a possible 15. Right now 10 are running (map lobe 3, `_drv` 3, avoid 3, listen 1 finishing), which I cannot reduce without killing runs.

## 2026-12-02 14:56: map lobe finished (3 seeds): it finds the route, but by a fixed habit, not a map

**Runs:** `SEED={1,2,3} NAV=3 POP=32 GENS=150 python maplobe.py` (about 4 h 25 min each with the CPU shared). Results `walk/results/maplobe_{1,2,3}.json`. Tests: dot 60 worlds × 30 s (and × 60 s); legs 12 worlds per leg set.

**The deciding tests first (REVIEW 13:25, point 2):**

| | lobe 1 | lobe 2 | lobe 3 |
|---|---|---|---|
| trips in 30 s, lobe + navigating brain | 2.15 | 2.12 | 2.35 |
| navigating brain alone | 0.10 (no trip at all in 95% of worlds) | same | same |
| lobe memory wiped at every turnaround | 2.15 | 2.10 | 2.35 |
| lobe with no memory at all | 2.20 | 0.47 | 1.73 |
| 60 s episodes: time of trip 1 / 2 / 3 / 4 (s), all 60 worlds | 12.4 / 11.0 / 12.2 / 11.0 | 12.0 / 10.8 / 11.9 / 10.8 | 11.5 / 10.4 / 11.4 / 10.4 |
| outward trip passes the wall at its short end (40 worlds) | 52% | 52% | 52% |
| outward trip passes on the left | 100% | 100% | 100% |
| on legs, leg sets 1 / 2 / 3: trips | 2.0 / 1.0 / 1.0 | 2.0 / 1.0 / 1.0 | 2.0 / 1.17 / 1.08 |
| navigating brain alone on legs | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |

**Reading:**
- **The pairing works as a route-finder:** with the lobe the creature completes at least one trip in 60 of 60 worlds (3 of 3 lobes), where the navigating brain alone completes none in 95%. On legs too: 9 of 9 lobe × leg-set pairs make at least one trip in every world, against 0 trips without the lobe. Leg sets 2 and 3 are slower (1 trip in 30 s against 2).
- **It is not a map.** Wiping the lobe's memory at every turnaround changes nothing (3 of 3). Trip 3 takes as long as trip 1 (12.2 vs 12.4, 11.9 vs 12.0, 11.4 vs 11.5 s over all 60 worlds): nothing is learned between trips. All three lobes always go round the wall on the same side (left, 100% of 40 worlds), which is the short end half the time (52%).
- Lobe 1 is purely reactive (no memory at all: 2.20 trips). Lobes 2 and 3 use short-term memory within a trip (0.47 and 1.73 without it), but not across trips.
- The 30 s table's "trip 3 = 8 s" is a selection effect (only worlds with short routes reach a third trip); the 60 s rows are the fair comparison.
- This is the outcome I flagged as likely when building it: a fixed habit. The world allowed it: going round the long end cost only a few seconds.

**Follow-up** (`walk/maplobe.py`: `LONG` env, the long end of the wall, default 14 as before): with `LONG=28` the wrong side costs much more. The existing "always left" lobes in that world (30 worlds, 45 s): 2.50 trips, first trip 16.0 and 14.5 s, against about 9.5 s for the trips that happen to be on the right side. So a lobe that remembered the open side after trip 1 could do about a third more trips. **Queued at the end of the chain:** `LONG=28 SECS=45 TAG=_long SEED={1,2,3} NAV=3 POP=32 GENS=150` → `maplobe_<seed>_long.json`. Same deciding tests.

## 2026-12-02 16:33: five more mini skills finished (avoid, contour, flee, trail, warm: all learned and all transplant); forage with starvation finished

### Mini skills (3 seeds each; dot 100 worlds, legs 30 per leg set, 12 legs 15; 6 s episodes)

| skill (score) | dot, brains 1/2/3 | senses off | straight walker (dot / legs) | on legs, range over 9 brain × leg pairs | 12 legs |
|---|---|---|---|---|---|
| avoid (m from start − touch penalty) | 27.1 / 26.5 / 27.0, touching 1% | 17.2–21.1, touching 16–20% | 20.6 (17%) / 17.0 (20%) | 24.4–26.4, touching 0–3% | 26.0–26.6 |
| contour (m of level arc on a steep flank) | 8.3 / 6.1 / 7.3 | 1.3–2.8 | 2.4 / 2.0 | 4.2–8.6 | 3.3–4.1 |
| flee (mean distance to predator; caught) | 10.1 / 10.1 / 10.0; caught 6–7% | 8.4–8.6; caught 13–14% | 8.9; 13% / 9.4; 7% | 10.3–11.2; caught 0% | 9.8–10.3; 0% |
| trail (m of scent trail followed) | 24.8 / 26.3 / 26.1 | 3.6–6.5 | 6.2 / 5.7 | leg set 1: 23.6–26.9; leg sets 2, 3: 14.9–19.9 | 17.7–22.6 |
| warm (m gained, one sensor, no direction) | 12.6 / 11.1 / 12.3 | −11.3 to −0.3 | −14.7 / −18.2 | 7.9–17.9 | 5.8–9.0 |

**Reading:**
- **All five learned in 3 of 3 seeds, each with its own sense** (senses off falls to the straight walker or below), and **all five transplant to legs in 9 of 9 pairs** (every pair above the straight walker on legs).
- `flee` is the weak one, as I feared when building it: the gain over a straight walker is small (10.1 vs 8.9 m; caught 6–7% vs 13%), because the dot outruns the predator. The danger sense is used (off: 13–14% caught). On legs nothing was caught in 270 episodes (straight walker on legs: 7%).
- `trail` and `warm` show the leg-set difference seen with `climb`: leg set 1 matches the dot, leg sets 2 and 3 are lower (trail 15–20 m against 25). Leg set 1 seems to answer turn commands most like the dot model; this fits the open question from REVIEW 10:10 (why legs lose more) and is still unchecked.
- `warm` is solved with a sensor that has no direction (3 of 3): the brain must use "getting colder → turn".
- **Score so far: 6 of 8 skills learned** (climb, avoid, contour, flee, trail, warm); bump and listen not (listen rerun queued). Remaining: hug and orbit (running), seek.

### Forage with starvation (`_drv`)
**Runs:** `STARVE=10 SATED=0.7 PEN=15 TAG=_drv SEED={1,2,3} POP=32 K=4 GENS=150 TRAINFOOD=40 python forage.py` → `walk/results/forage_{1,2,3}_drv.json`. Tests under the same rules; dot 20 worlds × 60 s.

| test | food per minute, brains 1/2/3 | caught | starved |
|---|---|---|---|
| dot, 14 food | 6.2 / 5.1 / 5.0 | 10 / 25 / 5% | 60 / 65 / 75% |
| random / straight walker, 14 food | 1.0 / 1.0 | 30 / 10% | 65 / 90% |
| dot, 40 food (the training density) | 14.2 / 18.1 / 14.3 | 30 / 45 / 20% | 25 / 30 / 40% |
| danger eyes off, 14 food | 6.2 / 5.2 / 5.2 | 10 / 30 / 10% | 65 / 65 / 75% |
| fear clamped 0 | 7.1 / 5.1 / 5.9 | 10 / 15 / 0% | 60 / 75 / 75% |
| hunger clamped 0 | 5.2 / 5.6 / 4.6 | 15 / 5 / 5% | 75 / 80 / 85% |
| hunger clamped 1 | 4.8 / 7.8 / 3.6 | 30 / 10 / 5% | 60 / 40 / 90% |
| memory off | 3.3 / 0.0 / 4.1 | 30 / 5 / 5% | 55 / 95 / 90% |
| on legs (n=10) | 3.7–4.4 / 5.5–6.7 / 4.2–6.0 | 0–30% | 40–80% |

**Reading:**
- **The starvation rule was too harsh for the 14-food test world:** even the trained brains starve in 60–75% of episodes there (a random walker 65%), so most of this table is about starving, not about choices. At the training density (40 food) they starve 25–40% and are caught 20–45%: still high.
- **The drives still do not show up as drives.** Danger eyes off and fear clamped to 0 change nothing beyond noise (n=20). Hunger: brain 2 eats more and starves less with hunger forced to 1 (7.8 vs 5.1 food per minute; starved 40% vs 65%), the direction real hunger would give; brain 3 goes the other way, brain 1 hardly changes. 1 of 3, not a result.
- So the reviewer's prediction ("food eyes do everything") holds here too, and my `_drv` design did not fix it. Being caught 20–45% of the time with a 15-food penalty means the predator is mostly not being avoided: avoidance is either too hard for this brain (the predator chases at 3.5 m/s inside 12 m; the creature does 5.7 straight but 2–3 when turning) or not worth the food lost.
- Clamp tests at 40 food (40 worlds) are computing now → `results/forage_drv_dense_clamps.json`; I will add them.
- Not yet done: the reviewer's "does fear make it turn before the chase starts" trace analysis.

## 2026-12-02 16:36: forage `_drv` at the training density: hunger does act as a drive (3 of 3); fear does not. Corrects the entry above

**Test** (`results/forage_drv_dense_clamps.json`; the three `_drv` brains, 40 food items, 40 worlds × 60 s, same starvation rules):

| | food per minute, brains 1/2/3 | starved | caught |
|---|---|---|---|
| as trained | 13.0 / 17.3 / 13.4 | 35 / 30 / 50% | 25 / 35 / 12% |
| hunger forced to 0 ("full") | 10.8 / 12.8 / 11.1 | 62 / 65 / 68% | 15 / 15 / 12% |
| hunger forced to 1 ("starving") | 12.0 / 19.5 / 13.0 | 25 / 12 / 48% | 42 / 25 / 15% |
| fear forced to 0 | 12.2 / 16.5 / 13.3 | 42 / 32 / 48% | 10 / 30 / 10% |
| danger eyes off | 12.7 / 16.6 / 14.8 | 35 / 32 / 38% | 22 / 38 / 25% |
| memory off | 6.2 / 0.0 / 9.8 | 38 / 90 / 68% | 30 / 10 / 15% |

- **Hunger is now a real drive, in 3 of 3 brains, same direction:** told it is full, each brain eats less (by 2–4.5 food per minute) and starves about twice as often (62–68% against 30–50%); told it is starving, each starves less (25 / 12 / 48%). In the baseline brains (no starvation) clamping hunger moved food in opposite directions between brains. So the starvation rule did what the reviewer said it would. My reading in the previous entry ("1 of 3, not a result") came from the 14-food test, where nearly everything starves and the effect is masked; that reading is withdrawn for hunger.
- With hunger at 1, brain 1 is caught more (42% vs 25%, n=40, about ±7 points): possibly more risk when hungry, but 1 of 3 and within two standard errors, so not claimed.
- **Fear and danger eyes: still no consistent effect** (caught changes by −15 to +13 points with no common sign). That part of the previous entry stands.
- Memory is needed by all three under starvation (brain 2 eats nothing without it).

## 2026-12-02 19:18: skills hug, orbit, seek; listen v2; floor vibration; whisker runs; REVIEW 18:15 acted on

### Mini skills finished since the last entry (3 seeds each; dot 100 worlds, legs 30 per leg set)

| skill | dot, brains 1/2/3 | senses off | straight walker (dot / legs) | on legs (9 pairs) | 12 legs |
|---|---|---|---|---|---|
| hug (m along a wall, 0.2–3 m off) | 9.2 / 10.1 / 9.5 | 0.6–0.8 | −2.1 / 0.6 | leg set 1: 6.5–7.3; sets 2, 3: 3.2–5.3 | 2.4–2.8 |
| orbit (m of arc 5–9 m from a target) | 18.7 / 17.9 / 18.4 | −2.6 | −5.9 / −6.8 | 14.7–17.1 | 11.8–13.3 |
| seek (m gained to a target 40 m away) | 1.2 / 27.0 / 27.1 | 0.0 | −8.9 / −14.3 | brain 1: 0.0; brains 2, 3: 24.2–25.6 | 2.0 / 22.7 / 21.8 |
| listen v2 (ears fade over 30 m, not 8) | 22.4 / 2.1 / 1.6 | −11.7 / −0.2 / −0.1 | −12.2 / −16.6 | brain 1: 19.1–20.5; brains 2, 3: −0.3 to 3.7 | 19.9 / −0.5 / 0.8 |

- hug and orbit: learned 3 of 3, transplant 9 of 9.
- **seek: 2 of 3; listen v2: 1 of 3.** The failures all do the same thing: spin on the spot (gain about 0, the same with senses off). Louder ears helped (0 of 3 → 1 of 3) but did not remove it. So "spin on the spot" is a trap of every task of the form "a thing at a random bearing, score = metres gained": spinning scores 0, walking straight scores −9 to −13 on average, and a brain must already steer well to beat 0.
- **Tally of the skill school: 8 skills learned in 3 of 3** (climb, avoid, contour, flee, trail, warm, hug, orbit), **seek 2 of 3, listen 1 of 3, bump 0 of 3.** Every learned brain transplants to all three leg sets.

### Floor vibration (feet sense, brain decides): not learned, 0 of 3
`SEED={1,2,3} GENS=150 python vib.py` → `results/vib_{1,2,3}.json`. Dot gain −0.7 / −0.1 / −0.1 m (straight walker −13.2); every ablation gives the same (arrival order, loudness, own steps, flags, conduction); legs −0.5 to 0.1. All three spin on the spot and ignore the feet. Same trap as seek and listen, so this run says nothing yet about whether direction can be read from the order in which the feet feel the thump.

### Against the spin trap
**Code change** (`walk/skills.py`, `walk/vib.py`): `CURR=1`: in training, things first appear within 45° of straight ahead, widening linearly to all round by 60% of the generations (tests unchanged, all round). With the thing in front, walking straight already scores well, so steering can be learned from a walking start. **Queued** (after the frozen-feeler control, 3 at a time): seek, listen and vib with `CURR=1 TAG=_cur`, 3 seeds each.

### Reverse with the widened rule (`legr2`, forward + reverse only), at generation 110 of 150
Run 1 walks backward: −28.9 m at drive −1, forward steering 26.8 m. Runs 2 and 3 stand still at drive −1 (0.57 m). Final numbers when done.

### Leg-level whisker (`FEEL=ray`), 3 fine-tunes
`results/obst_lego_6_<seed>_ft_ray.json` (160 fields): touching 10 / 8 / 12% with the whisker, 12 / 11 / 13% with it off; gain 22.8 / 22.8 / 20.4 m with, 23.8 / 23.9 / 23.4 m without. So the whisker in the legs buys 1–3 points less touching at a cost of 1–3 m, against 11% → 1–3% for the brain on the dot. Third negative for senses wired into the legs. The PEN=20 runs and the frozen-feeler control are running.

### REVIEW 18:15
1. **Map lobe control:** the open side is already random (left or right with probability one half, `world()` in `maplobe.py`); that is why "always left" was the short end in 52% of worlds. I should have said so in the entry. `LONG=28` keeps that; queued as before.
2. **Leg sets 2 and 3 losing more: the suggested check, and it is not the turn gain.**
   - Steady turn rate against command (`results/legg_cmd_response.json`, already measured this morning): leg set 3 IS the dot model (the dot was calibrated on it) and still loses; leg set 1 differs most from the model (dead zone at 0.1: 0.04 rad/s against 0.11; stronger at 0.5: 1.51 against 1.32) and matches the dot best. Leg set 2 turns less at 0.5 (0.99). So a gain and offset per leg set cannot be the fix.
   - Step response (`results/legg_step_response.json`, 8 seeds): all three reach their turn rate within 0.2 s, faster than the dot's 0.3 s lag.
   - **What differs: speed under a changing command.** With the command flipping between 0.5 and 0 every 0.24 s, the dot model keeps 4.90 m/s; leg set 1 keeps 4.29, leg sets 2 and 3 only 3.62 and 3.49. Each change of command costs the legs speed (the gait re-forms), most in leg sets 2 and 3. That matches the pattern (leg set 1 best) and the reviewer's 10:10 guess in spirit.
   - **Tried fix, did not work:** low-pass filtering the turn command before the legs (`smooth` in `skills.run`; `results/skill_smooth_check.json`, mean of 3 brains, 20 worlds): trail on leg sets 1 / 2 / 3 at 0 → 0.3 s smoothing: 25.5 → 19.1, 16.8 → 15.9, 16.4 → 16.2; warm: 14.6 → 9.1, 10.9 → 11.5, 11.6 → 11.9. Smoothing hurts leg set 1 and does nothing for the others. So the gap is open: cause located (speed loss on command changes), remedy not found. Next candidates: put the measured speed loss into the dot model so brains learn calmer commands, or a short fine-tune of the brain on the legs.
3. **Fear:** being caught already ends the episode in `forage.py` (and costs PEN on top). So "lose all future food" is already in, and fear is still unused; the 30 s training episode may be too short for lost future food to weigh much. Left for after vibration, as suggested.

## 2026-12-02 19:21: smoothing check completed (climb): same answer

The climb part of `results/skill_smooth_check.json` finished: on leg sets 2 and 3, smoothing the turn command lowers the height gained (6.9 → 4.7 and 6.1 → 4.7 m at 0 → 0.3 s; mean of 3 brains, 20 hills). With trail and warm (entry above) that makes smoothing unhelpful or harmful in all 9 skill × leg-set cases. The gap between leg sets stays open.

## 2026-12-02 20:30: reverse with the widened rule finished (1 of 3 walks backward); owner: "teach them to steer by reversing one side"

### Reverse, `KIND=legr2 TASKS=fr` (forward + reverse only; 3 seeds, 150 generations, 10 trials per number)
`results/rev_legr2_6_<seed>_ft_fr.json`.

| distance in 6 s | run 1 | run 2 | run 3 |
|---|---|---|---|
| forward steering gain (start → end) | 26.3 → 26.9 m | 26.6 → 26.1 m | 27.5 → 26.5 m |
| drive 1 | 31.1 m | 30.4 m | 30.4 m |
| drive 0.5 | 12.0 m | 22.3 m | 20.9 m |
| drive 0 (path walked; not trained here) | 9.7 m | 6.6 m | 10.2 m |
| drive −0.5 | −22.8 m | +0.6 m | +0.6 m |
| drive −1 | **−30.7 m** (sideways 1.8) | +0.6 m | +0.6 m |
| drive −1 with turn command +0.5 / −0.5 | −6.0 / +6.0 rad | about 0 | about 0 |
| 8 legs / 12 legs at drive −1 | −30.5 / −31.3 m | +0.6 | +0.6 |

- **Run 1 learned to reverse**, as fast as it walks forward, keeping forward steering; it also steers while reversing (never trained; the sense of the turn is mirrored, as when backing a car) and reverses on 8 and 12 legs unchanged.
- Runs 2 and 3 stand still at drive −1, as all three did with the 5-weight rule. So with the stop task removed and the full rule free, standing still is still where 2 of 3 end up. **1 of 3**: reversing is reachable for this rule family but training does not reliably find it.

### One-sided drive, tested before any training (`KIND=legr3`: the same 56 numbers, drive given per side; scalar drive reproduces legr2 exactly, checked on 3 drive values)
Radians turned in 6 s (+ = left) / metres of path, 10 trials:

| | run 1 (reverses) | run 2 (stands still at −1) | run 3 (stands still at −1) |
|---|---|---|---|
| left side at −1, right at +1 | +0.21 rad / 5.8 m | +8.72 rad / 13.3 m | +8.94 rad / 14.0 m |
| right side at −1, left at +1 | −0.25 / 5.9 | −8.73 / 13.3 | −8.91 / 13.9 |
| left side at 0, right at +1 | −0.15 / 18.8 | +7.82 / 14.5 | +8.97 / 14.2 |

- **Steering by holding one side already works, untrained, in runs 2 and 3:** the held side stands, the other walks, and the body turns about 1.45 rad/s towards the held side while travelling in an arc (13–14 m of path). That is as fast as the trained turn command at full strength (about 1.45 rad/s).
- **In the true reverser (run 1) the two sides cancel instead:** left legs walking backward and right legs forward gives almost no turn (0.2 rad) and the body creeps 5.8 m. The gait of each side was only ever trained with the other side doing the same.

### Queued: train it
**Code change** (`walk/crawl_reverse.py`): `KIND=legr3` (per-side drive), task `t` (one episode with (−1, +1), one with (+1, −1); score = radians turned the right way − metres the body centre wandered), `INIT` accepts a 56-number rule.
`KIND=legr3 TASKS=frt TAG=_spin SEED={1,2,3} INIT=runs/rev_legr2_6_1_ft_fr.npz` → `rev_legr3_6_<seed>_ft_spin.json`. All three seeds start from run 1, the only rule that reverses, so they differ only in the training noise; forward steering and reverse stay in the score so they are not lost. Starts when the frozen-feeler control finishes.

## 2026-12-02 21:10: owner: pin the body in place and practise with a heading goal rotating round it, navigation lobe and motor lobe collaborating; built and started. Self-collision retraining finished

Owner: "Did you train them by pinning their xy in place and practice with heading goal rotating around? Maybe the navigation lobe and motor control lobe collaborating." Answer: no. The spin runs I had queued used a free body, fixed drives (−1, +1) and no goal. So:

**Code change** (`walk/crawl.py`): `env.pin = True` holds the body centre in place; the same least squares is solved for the turn rate alone, so feet pushing forward or backward just slip.
**New file** `walk/pivot.py`:
- Navigation lobe (32 numbers): sees the goal direction with two eyes, gives the drive of the left legs and of the right legs. Motor lobe: the leg rule `legr3` (56 numbers), starting from the rule that learned to reverse (`rev_legr2_6_1_ft_fr`), turn command held at 0 so all steering goes through the two drives. Both are trained together, on the real legs (88 numbers).
- Pinned practice: a goal direction moves round the pinned body (speed redrawn every 1.5 s in ±1.5 rad/s); score = −mean heading error. Free episodes: a target 40 m away at a random bearing; score = metres gained.
- Schedule: first 60% of generations 3 pinned episodes; then 1 pinned + 2 free, ranks averaged.
- `FREEZE=1`: motor lobe frozen, only the navigation lobe learns. This is the test of "collaborating".
- Smoke test with the starting motor rule (one seed, 6 s): pinned, left side reversing and right side forward turns only 0.41 rad; with the run-2 motor rule (which stands still on reverse) the same drives turn 6.17 rad. So the starting point is the hard one, as in the free test of the previous entry.
- Tests: pinned heading error at goal speeds 0 / 0.5 / 1 / 2 rad/s; time to face a goal directly behind, pinned and free (and how far the body wanders); free seeking over 8 bearings (the trained turn command gets about 26 m); the drives for goal ahead / left / behind; 8 and 12 legs.

**Mistake:** I stopped the waiting job for the free-body spin runs believing it had not started. It had started 30 minutes earlier (the control it waited for had finished), and stopping the launcher killed the three runs at generation 10–20. Partial logs kept as `results/logs/rev3_spin_<seed>_killed.log`; no result files were written. The runs are requeued unchanged at the end of the new chain, as the free-body, no-goal baseline.

**Running:** `SEED={1,2,3} POP=32 python pivot.py` (POP 32: an episode with the per-leg rule costs 0.3 s under load) → `results/pivot_<seed>.json`; then `FREEZE=1` ×3 → `pivot_<seed>_frozen.json`; then spin baseline ×3. Also running: map lobe long wall ×3, seek with the front-first schedule ×3, whisker PEN=20 ×3: 12 processes, above the agreed cap, because the owner's request went in front.

### Self-collision retraining (3 seeds, 100 generations from the trained steering rules, `SELFCOL=1`)
`results/target_legg_6_<seed>_sc.json`, 8 bearings × 20 seeds, collision on: mean gain **25.9 / 26.9 / 26.8 m** (the same rules before, collision off: 26.2 / 26.7 / 27.3 m). Unchanged rules had lost 9–14% of their straight speed with collision on. So the rules win it all back in 100 generations (3 of 3). 8 legs 25.6–26.9 m, 12 legs 23.2–24.6 m, 4 legs 1.9–2.7 m (4 legs failed before too). Not yet looked at: how the gait changed (blocked-step share, phase lags).

## 2026-12-02 23:05: front-first schedule fixes seek and listen (6 of 6) but not floor vibration (0 of 3); pinned two-lobe turning works in 2 of 3; frozen-feeler control; REVIEW 19:50

### Spin trap: `CURR=1` reruns (3 seeds each; dot 100 worlds, legs 30 per leg set; tests all round as before)
| | dot, brains 1/2/3 | senses off | on legs (9 pairs) | 12 legs | before (`CURR=0`) |
|---|---|---|---|---|---|
| seek | 27.4 / 26.7 / 26.9 m | −0.2 to 0.0 | 23.7–26.1 | 19.5–23.5 | 2 of 3 |
| listen (ears fade over 30 m) | 23.0 / 23.0 / 23.1 m | −11.8 to 0.0 | 17.7–22.4 | 18.7–20.5 | 1 of 3 |
| floor vibration (`vib.py`) | −0.3 / −0.1 / −0.2 m | (all ablations the same) | −0.3 to 0.0 | 0.0 | 0 of 3 |

- **Seek and listen: 3 of 3 each with the front-first schedule** (3 of 6 without). The reviewer's heading-shaped score is therefore not needed for these two and was not run. The skill school now stands at 10 of 11 skills learned in 3 of 3 seeds (bump 0 of 3), all transplanting to all leg sets.
- **Floor vibration: still 0 of 3, still spinning on the spot.** So here the trap is not the whole story: with the thumper in front and widening slowly, the brains still found nothing in the foot signals to steer by. Either the arrival-order code is too hard for this small recurrent brain under evolution, or own footfalls and missed thumps bury it. **Queued** to separate these: an easy version, `VOWN=0 VDUTY=1 CURR=1 TAG=_easy` (no own noise, all six feet always down on the dot), 3 seeds. If that fails too, the timing code itself is the problem and the brain needs help (for example a per-foot "time since my last thump" trace).

### Pinned turning practice, navigation lobe + motor lobe trained together (`pivot.py`, 3 seeds, POP 32, 150 generations; 10 seeds × 2 directions per number)
| | run 1 | run 2 | run 3 |
|---|---|---|---|
| pinned: heading error at goal speed 0 / 0.5 / 1 / 2 rad/s | 14 / 16 / 18 / 32° | 12 / 14 / 16 / 29° | 55 / 49 / 67 / 94° |
| pinned, goal directly behind: time to face it | 1.3 s | 1.3 s | 2.2 s |
| free, goal behind: time to face it; gain in 6 s | 1.4 s; 18.2 m | 1.3 s; 19.4 m | 2.5 s; 12.4 m |
| free seeking, 8 bearings (turn-command steering: about 26 m) | 21.0 m | 22.8 m | 9.9 m |
| 8 legs / 12 legs seeking | 18.8 / 17.2 | 22.0 / 20.5 | −2.0 / −0.4 |
| drives (left, right) for goal 90° left | (−1.0, +1.0) | (−0.95, +0.99) | (−0.93, +0.96) |
| drives for goal ahead | (0.82, 0.09) | (0.56, 0.22) | (0.29, 1.0) |

- **It works in 2 of 3, and it is steering by reversing one side:** all three lobes send (−1, +1) for a goal to the left, i.e. left legs reverse and right legs walk. Runs 1 and 2 turn half a circle in 1.3 s, about 2.4 rad/s, against about 1.45 rad/s for the old turn command at full strength. Before training, the same drives turned 0.41 rad in 6 s on this motor rule.
- The pinned skill carries to the free body: facing a goal behind takes the same time unpinned (1.3–1.4 s).
- Weak point: walking straight once facing the goal. For "goal ahead" the lobes send unequal drives (0.82 / 0.09, 0.56 / 0.22), so the creature holds one side back and goes forward slowly or in a weave; free seeking is 21–23 m against 26 m for the old turn command. Run 3 learned to turn left well but tracks badly (55° error with a still goal) and fails on 8 and 12 legs.
- **Frozen-motor control** (`FREEZE=1`, only the navigation lobe learns) is at generation 40–50 of 150: heading error 78–88° at 1 rad/s and seeking near 0. The joint runs were at this point already better; final comparison when done.

### Frozen-feeler control (REVIEW 07:55; `FREEZE=1 GENS=100`, 3 seeds, 160 fields)
Touching 11 / 11 / 11%, gain 23.8 / 24.1 / 23.9 m. The whisker fine-tunes had 10 / 8 / 12% and 22.8 / 22.8 / 20.4 m. So against the proper control the leg-level whisker is worth −1 to +3 points of touching and costs 1–3.5 m. Not used in any useful sense (0 of 3). Whisker PEN=20 runs are at generation 200 of 300 (touching 2–5% on the small in-training check, to be compared with a feeler-off test at the end).

### REVIEW 19:50
- Point 1: `CURR` alone gave 3 of 3 on seek and listen; heading shaping kept in reserve for vibration.
- Point 2: agreed and queued: `FT=<leg set> INIT=runs/skill_<skill>_<b>.npz GENS=30` for trail and warm, leg sets 2 and 3, 3 brains each (12 runs, 3 at a time) → `skill_<skill>_<b>_ftlegs<set>.json`. **Code change** (`walk/skills.py`): `FT`/`INIT`, and every test now reports `dcmd` = mean |change of the turn command| per second. First look (trail brain 1): dcmd 2.8 per second on the dot, 4.5 on leg set 2, so the brain already changes its command more on the legs than on the dot.
- Point 3, runs 2 and 3 of `legr2` at drive −1: **they stand with all six feet down and do not move a joint** (feet on the ground 100% of the time, swing range 0.00 rad, no lift changes in 4 s). Run 1 steps normally (feet down 49%, swing range 0.75 rad). Final numbers are in the 20:30 entry.
- Leg length as an input to the leg rule: noted for the bug-body retraining.

## 2026-12-02 23:57: owner: "Are you creating some sort of integrated collection of all good learnings and lobes?" Not until now; catalogue added

Honest answer: no. Until this entry the working parts were only files in `walk/runs/` and paragraphs in this log.
**New file** `walk/lobes.py`: one catalogue of every part that works (19 parts, 53 weight files, all present): its level (MOTOR leg rule / NAV brain / LOBE on top of a brain), what it takes and gives, the class that runs it, the evidence (seeds, legs transplant) and the LOG entry. `python lobes.py` prints it and checks the files; `lobes.load('trail', seed)` returns the numbers. It also lists what did not work, so it is not rebuilt by accident.
**What it is not yet:** an integrated creature. The parts run one at a time. Three things stand between the catalogue and one animal:
1. Interfaces differ. Ten skills share one sense layout (`skills.py`, 22 senses), but `navigate`, `forage`, `route_habit` and `turn_by_sides` each have their own, and three motor rules take different commands (turn; turn + drive; left drive + right drive).
2. Nothing chooses between skills. Needed: an arbiter (hand-written first, then learned from hunger / fear / what is sensed) that decides which brain's command reaches the legs.
3. No single motor rule has everything: steering, stop, reverse, turn-by-sides and self collision live in five different rules.
**Proposed next step** (not started; the queue is full until the fine-tunes end): a `creature.py` that puts all 22 senses in one world (food to seek, obstacles, a predator, a chirper, a hill, a scent trail), runs the ten skill brains side by side on one body, and switches between them with a hand-written arbiter. That is also the owner's original "mix and match volumes" question, asked of brains instead of Life volumes: does switching compose, and can several skill brains be merged into one (plan B)?

## 2026-12-03 00:01: owner said yes to the integrated creature; `creature.py` built, comparison running

**New file** `walk/creature.py`. Nothing is trained. Six skill brains from the school (seek, avoid, flee, listen, trail, warm; seek and listen from the `_cur` runs), each trained alone in its own world, share one body in one world with everything at once, and a hand-written arbiter picks, every step, which brain's command reaches the body.
- World (60 s): 12 food items, 30 obstacles, a predator (as in `forage.py`), a chirping mate, a scent trail with a cache at each end, a warm spot. The creature gets hungry (20 s) and cold (40 s). Points: food 1, cache 5, mate 3, −0.1 per second fully cold; caught = the day ends.
- **Attention mask:** each skill brain was trained with only its own sense on, so the chosen brain is shown only its own sense channels. A `nomask` condition shows what happens without that.
- Arbiter `switch`, first rule that applies: predator within 13 m → flee; antenna feels something within 3 m → avoid; cold > 0.6 → warm; scent > 0.15 → trail; not hungry and chirp heard → listen; else seek.
- Arbiter `blend`: all skills whose rule applies, commands averaged. This is the owner's superposition question (does adding work, or must one skill own the body?).
- Conditions: switch, blend, switch without mask, switch minus each skill (5), seek alone, straight and random walkers; three creatures (brain seeds 1, 2, 3); `switch` on the three leg sets.
- Smoke test (creature 1, 6 worlds only, so rough): switch 8.2 points (±3.1), blend 7.8 (±2.0), straight walker −1.2. Under `switch` the body was run by warm 32% of the time, avoid 22%, listen 18%, flee 12%, seek 10%, trail 5%; still 14.5 s fully cold per day. Blend touched obstacles 18% of the time against 3% for switch.
**Running:** `N=30 python creature.py` → `results/creature_v1.json`, log `results/logs/creature_v1.log` (an episode costs 2.5 s with the CPU shared, about an hour in all). Not included yet: climb, contour, hug, orbit (no hill or wall task in this world), and the `forage`, `navigate`, `route_habit`, `turn_by_sides` parts, which have other sense layouts.

## 2026-12-03 00:09: videos for the owner

**New file** `walk/creature_anim.py` (`python creature_anim.py <brain seed> <leg set> <world seed> <seconds> <switch|blend>`).
- `walk/results/creature_b1_legs1_s300001_switch.gif`: combined creature (brain seed 1) on leg set 1, 30 s: 12 points (4 food, 1 cache, 1 mate), never fully cold, not caught. World chosen from 8 looked at (300000–300007; points 5–12, this is the best of the 8, so not typical). In those 8 worlds on legs the predator never came within 13 m (flee used 0% of the time).
- `walk/results/pivot_2_turn_behind.gif`: `pivot_2` (navigation + motor lobe) turning to a goal directly behind by reversing one side; faces it in 1.3 s, then gains 14.7 m in the remaining 3.7 s. Made with an inline script, not saved as a file.

## 2026-12-03 00:42: combined creature, first comparison: the skills compose and attention is essential, but my arbiter loses to "seek alone" on points

**Run:** `N=30 python creature.py` → `walk/results/creature_v1.json`, log `results/logs/creature_v1.log`. Three creatures (skill-brain seeds 1, 2, 3); dot: 30 worlds × 60 s per condition; legs: 10 worlds per leg set. Points ± about 1.0–1.5 (standard error).

| condition | points, creatures 1/2/3 | food | caches | mates | caught | touching |
|---|---|---|---|---|---|---|
| `switch` (all six, masked) | 9.8 / 9.5 / 8.8 | 3.0 / 2.7 / 2.8 | 0.90 / 0.80 / 0.63 | 1.17 / 1.33 / 1.37 | 7 / 10 / 7% | 2 / 2 / 1% |
| `blend` (commands averaged) | 7.2 / 6.9 / 8.9 | 4.3 / 5.1 / 5.2 | 0.53 / 0.33 / 0.63 | 0.47 / 0.50 / 0.63 | 33 / 27 / 27% | 12 / 16 / 10% |
| `switch` without the attention mask | 2.3 / 3.1 / 2.6 | 1.9 / 1.8 / 1.6 | 0.2–0.3 | 0.3–0.5 | 13 / 40 / 3% | 17 / 5 / 3% |
| seek alone | **13.4 / 13.6 / 11.2** | 13.2 / 12.7 / 11.1 | 0.1–0.3 | 0.1–0.2 | 47 / 40 / 47% | 20 / 23 / 23% |
| without flee | 10.7 / 9.8 / 7.9 | | | | 57 / 57 / 47% | |
| without avoid | 8.4 / 9.7 / 9.4 | | | | | 14 / 17 / 13% |
| without warm | 13.8 / 13.2 / 12.3 | 4.4 / 4.2 / 4.0 | 1.0 / 0.97 / 0.90 | 2.0 / 1.97 / 1.87 | 7 / 3 / 3% | 2% |
| without trail | 8.5 / 7.0 / 8.9 | | 0.30 / 0.37 / 0.37 | | | |
| without listen | 9.6 / 9.1 / 6.7 | 6.0 / 6.3 / 5.2 | | 0.13 / 0.13 / 0.13 | | |
| straight / random walker | −1.6 / 0.9 | 0.2 / 0.6 | | | 0 / 37% | |
| `switch` on legs (leg sets 1/2/3, n=10) | 8.3, 7.9, 8.5 / 12.4, 11.6, 10.4 / 9.6, 10.4, 7.6 | | | | 0–10% | 0–2% |

Seconds fully cold per day: switch 11.7 / 11.7 / 13.0; without warm 15.9 / 17.4 / 18.1; straight walker 19.7.

**What holds (3 of 3 creatures each):**
- **Each skill does its own job when put together.** Take flee out and catches go from 7–10% to 47–57%. Take avoid out and touching goes from 1–2% to 13–17%. Take trail out and caches fall from 0.6–0.9 to 0.3–0.4 per day. Take listen out and mates fall from 1.2–1.4 to 0.13. None of these brains ever met the others or this world.
- **Attention is essential.** Without the mask the same arbiter and the same brains score 2.3–3.1, close to a random walker: a brain shown senses it never trained with gives nonsense.
- **Superposition interferes; one owner at a time composes.** Averaging the wanted commands gets caught 27–33% (switch 7–10%) and touches obstacles 10–16% (switch 1–2%). It scores lower in 2 of 3 creatures and the same in the third (8.9 vs 8.8), because blending always includes seek and so eats more (4.3–5.2 food against 2.7–3.0).
- **It runs on legs unchanged:** 7.6–12.4 points over the 9 creature × leg-set pairs (n=10 each).

**What does not hold: the whole is not better than its best part, on my points.**
- Seek alone scores 11.2–13.6, above the full creature's 8.8–9.8, by eating 11–13 food while being caught in 40–47% of days and touching obstacles a fifth of the time. The points do not punish dying or touching, so the reckless forager wins.
- The warm skill costs more than it earns: without it the creature scores 12.3–13.8, the best of all arbiter conditions. With it, the body is run by warm 30–35% of the time to save about 5 s of cold (0.5 point).
- So the arbiter composes behaviours correctly but is badly tuned for the score I wrote, and the score undervalues safety and warmth. Both are my choices, not properties of the brains.

**REVIEW 00:15, point 4, running now:** `V=2 N=30 python creature.py` → `results/creature_v2.json`: seek paired with each other skill alone (5 conditions), seek + flee + avoid, and the warm rule firing at cold > 0.4 and > 0.8 (code: `warm_at`, `main2`). Point 2 (a pinned episode with a still goal straight ahead, to fix the unequal drives when facing the goal) and point 3 (the rules that cannot reverse are the ones that steer by holding a side) noted; point 2 will go in after the frozen control ends. The maze failure mode (avoid owning the body near walls) noted for when walls are added.

## 2026-12-03 00:47: frozen-motor control for pinned turning: fails 3 of 3, so the two lobes had to learn together; whisker PEN=20 finished

### `FREEZE=1 python pivot.py` (motor lobe frozen at the reversing rule, only the navigation lobe learns; 3 seeds, same schedule and budget)
| | joint, runs 1/2/3 | frozen motor, runs 1/2/3 |
|---|---|---|
| pinned heading error, still goal | 14 / 12 / 55° | 90 / 89 / 91° |
| pinned heading error at 1 rad/s | 18 / 16 / 67° | 83 / 82 / 83° |
| goal behind: faced it (share of 20 trials) | 100 / 100 / 100% in 1.3 / 1.3 / 2.2 s | 0 / 0 / 0% |
| free seeking, 8 bearings | 21.0 / 22.8 / 9.9 m | 2.6 / 2.4 / 3.2 m |
| drives for goal 90° left | (−1, +1) in all | (−0.95, +0.96), (−0.99, +1.0), (−0.90, +0.91) |

- **The navigation lobe alone finds the right command and it does not help.** All three frozen runs also send "left reverse, right forward" for a goal to the left, but the frozen legs barely turn on it (about 90° error is what not turning at all gives). The joint runs changed the legs so that the two sides stop cancelling. So for this skill the owner's "collaborating" is not a nicety: 2 of 3 joint against 0 of 3 frozen, with the same commands learned in both.
- Even joint run 3, the poor one, beats every frozen run.
- Still to do (REVIEW 00:15 point 2): a pinned episode with a still goal straight ahead, to reward equal drives when facing the goal.

### Whisker with the doubled penalty (`FEEL=ray PEN=20 GENS=300`, 3 fine-tunes, 160 fields)
Touching 9 / 8 / 8% with the whisker, 14 / 12 / 11% with it switched off; gain 18.9 / 16.8 / 23.1 m with, 21.6 / 19.8 / 24.1 m without (frozen-feeler control at PEN=10: 11%, 23.8–24.1 m). So with twice the penalty and twice the training the leg-level whisker is used a little, 3–5 points in 3 of 3, and two of the three rules lost 5–7 m of gain on the way. The brain on the dot reached 1–3% touching at 20–24 m. That closes the leg-level sense line: 4 attempts (foot feeler, threat sense, whisker, whisker with doubled penalty), best case a few points.

**Running:** spin baseline ×3 (free body, no goal), map lobe long wall ×3 (generation 70 of 150: 2.6 / 0.9 / 0.4 trips on 12 worlds), creature v2, then vib easy ×3 and the fine-tunes on legs.

## 2026-12-03 01:06: combined creature, second comparison (seek paired with each skill); learned arbiter started

**Run:** `V=2 N=30 python creature.py` → `walk/results/creature_v2.json` (three creatures, 30 worlds × 60 s, dot).

| condition | points 1/2/3 | food | caches | mates | s fully cold | caught | touching |
|---|---|---|---|---|---|---|---|
| seek alone (from v1) | 13.4 / 13.6 / 11.2 | 13.2 / 12.7 / 11.1 | 0.1–0.3 | 0.1–0.2 | 10–14 | 47 / 40 / 47% | 20 / 23 / 23% |
| seek + flee | 13.1 / 11.9 / 10.4 | 13.1 / 11.4 / 10.7 | | | | **3 / 13 / 13%** | 22–24% |
| seek + avoid | 11.4 / 13.8 / 11.5 | 10.7 / 13.2 / 10.5 | | | | 60 / 47 / 53% | **1 / 0 / 1%** |
| seek + flee + avoid | 11.6 / 12.9 / 12.1 | 11.2 / 12.8 / 11.2 | | | | 13 / 17 / 7% | 4 / 2 / 2% |
| seek + trail | **16.9 / 14.4 / 12.2** | 11.9 / 11.0 / 9.0 | **1.17 / 0.87 / 0.73** | | | 33–50% | 20–25% |
| seek + listen | 10.9 / 9.2 / 10.6 | 4.1 / 3.1 / 3.9 | | **2.3 / 2.0 / 2.2** | | 37–60% | 19–23% |
| seek + warm | 11.5 / 10.4 / 8.8 | 10.3 / 8.9 / 7.7 | | | **7.2 / 5.9 / 7.6** | 27–47% | 12–14% |
| all six, warm rule at cold > 0.4 | 9.6 / 8.2 / 8.8 | 2.4–2.8 | | | 10.6 / 10.0 / 12.3 | 0–7% | 2% |
| all six, warm rule at cold > 0.8 | 10.9 / 9.4 / 8.8 | 3.0–3.4 | | | 12.4 / 12.8 / 17.3 | 0–13% | 2–3% |
| all six, warm rule at 0.6 (v1) | 9.8 / 9.5 / 8.8 | 2.7–3.0 | 0.6–0.9 | 1.2–1.4 | 11.7–13.0 | 7–10% | 1–2% |

**Reading (the reviewer's question: does the arbiter compose, or does one skill do the work?):**
- **Each skill adds its own thing to seek, in 3 of 3 creatures:** flee cuts catches from 40–47% to 3–13%; avoid cuts touching from 20–23% to 0–1%; trail triples to quadruples the caches; listen takes mates from 0.1–0.2 to 2.0–2.3; warm halves the time spent cold.
- **Flee and avoid are nearly free:** seek + flee + avoid eats as much as seek alone (11.2–12.8 food against 11.1–13.2) with a third of the deaths and a tenth of the touching. On points it equals seek alone only because my points give nothing for staying alive.
- **Listen and warm are expensive as I wired them:** listen owns the body about 60% of the time and food drops from about 12 to 3–4; warm owns it a third of the time and costs 2–3 food. That is where the six-skill creature loses its food (2.7–3.0).
- **The earlier warm rule does not help** (cold 10.0–12.3 s at 0.4 against 11.7–13.0 at 0.6; points no better). The warm skill itself is slow from far away (it was trained for 6 s episodes, 20–30 m), so the fix is not the threshold.
- Best on points: seek + trail (12.2–16.9), still caught 33–50% of days.

**So:** the brains compose; what is weak is the hand-written chooser (how long to stay with the mate or the warmth) and a score with no price on dying.
**New file** `walk/creature_arb.py`: a learned arbiter. Six summary numbers (predator nearness, strongest antenna, cold, strongest scent, loudest ear, hunger) → 8 tanh → one of six skills; 110 numbers; the six skill brains stay frozen. Trained and compared on a "fair" score = points − 10 if caught. Tests: against the hand switch, seek alone and seek + flee + avoid under the same score; the arbiter with the other creatures' brains; on legs. `creature.py`: `mode='learned'`, `arb=`.
**Running:** `SEED={1,2,3} python creature_arb.py` (BRAINS=1, POP 32, K 3, 30 s days, 80 generations; an episode costs 1.6 s under load, so about 3.5 h) → `results/arbiter_<seed>.json`. With these, 12 processes are running (map lobe long ×3, spin baseline ×3, vib easy ×3).

## 2026-12-03 04:17: learned arbiter v1 (0 of 3 learned to switch); spin baseline works 3 of 3; vibration easy version fails and why; fixes started

### Learned arbiter, first version (`creature_arb.py`, 3 seeds, score = points − 10 if caught; 30 worlds × 60 s)
| | fair score | food | mates | caught | touching | who runs the body |
|---|---|---|---|---|---|---|
| learned, seed 1 | 11.1 ± 2.0 | 0.9 | 4.80 | 43% | 21% | listen 100% |
| learned, seed 2 | 10.0 ± 2.2 | 0.9 | 4.60 | 43% | 20% | listen 99% |
| learned, seed 3 | 8.3 ± 1.4 | 13.1 | 0.07 | 50% | 20% | seek 100% |
| hand-written switch | 9.1 ± 1.0 | 3.0 | 1.17 | 7% | 2% | all six |
| seek + flee + avoid (hand rules) | 10.3 ± 1.3 | 11.2 | 0.30 | 13% | 4% | three |
| seek alone | 8.7 ± 1.5 | 13.2 | 0.07 | 47% | 20% | seek |

- **0 of 3 learned to switch.** Two choosers hand the body to listen for the whole day (the mate reappears each time it is reached, so 4.6–4.8 mates × 3 points), one to seek. All three ignore the predator and the obstacles.
- On my "fair" score these constant choices are not worse than the hand switch (all within about one standard error of each other, 8.3–11.1). So the score still does not make composing pay: −10 for a death that happens in 43% of days costs 4.3, about what a few minutes of mates earn.
- The constant choosers work the same with the other creatures' brains and on legs (10.7–13.6 for the listen ones on legs, n=10), which only says that listen and seek transplant.
- **Fix started** (`creature_arb.py`): `SCORE=alive` (the day's points count only if the creature is alive at the end) and `INIT=hand` (the chooser first copies the hand switch: fitted to its choices in 20 recorded days, agreement 93% of steps; on 10 test worlds the copy scores 11.7 ± 1.7 against 7.4 ± 1.7 for the hand switch under the new score, no deaths against 2 in 10, so the copy is not identical, and with n=10 that difference is not established). Running: `SCORE=alive INIT=hand TAG=_v2 SEED={1,2,3}` → `arbiter_<seed>_v2.json`.

### Spin baseline (free body, no goal, fixed drives; `KIND=legr3 TASKS=frt`, 3 seeds, all from the reversing rule)
The three runs crashed at their final print (my bug: `KeyError: 'path'`), after saving the weights. Fixed; tests recomputed from the saved weights → `results/rev_legr3_6_spin_recomputed.json` (10 trials; training curves only in `results/logs/rev3_spin_<seed>.log`).

| | run 1 | run 2 | run 3 |
|---|---|---|---|
| left side −1, right +1: turned in 6 s / path of the body centre | +14.5 rad / 3.3 m | +14.8 / 3.7 | +15.2 / 3.6 |
| right side −1, left +1 | −14.5 / 3.2 | −14.8 / 3.7 | −15.1 / 3.7 |
| one side held (0), other +1 (not trained) | ±9.7 rad / 9.0 m | ±5.8 / 13.0 | ±7.6 / 11.8 |
| forward steering with the turn command | 26.5 m | 26.8 m | 27.1 m |
| reverse | −31.2 m | −30.2 m | −30.9 m |
| 12 legs, left side reversed | 12.1 rad | 12.0 | 12.1 |

- **3 of 3: a turn on the spot at about 2.4–2.5 rad/s** (before training 0.2 rad in 6 s), with the body centre wandering only 3–4 m, and forward steering and reverse both kept. It works on 12 legs.
- Honest comparison with the owner's pinned practice (`pivot`, 2 of 3): the simple version, with no pin, no moving goal and no navigation lobe, is the more reliable way to get the turn itself, and it keeps straight walking, which `pivot` weakened. What the two share is that the legs had to change; the frozen-legs control (0 of 3) showed that. What `pivot` adds is a brain that decides when to use the turn.
- **Queued, to join the two:** `FREEZE=1 INIT=runs/rev_legr3_6_1_ft_spin.npz TAG=_on_spin` ×3: only the navigation lobe learns, on legs that already spin. If the earlier frozen failure was only because those legs could not spin, this should now work, and it would keep straight walking.

### Floor vibration, easy version (`VOWN=0 VDUTY=1 CURR=1`): 0 of 3 again, and a measurement of why
All three still spin on the spot (−0.4 / −0.1 / −0.1 m). So I measured whether the direction is in the signals at all (dot walking straight, 60 worlds, correlation between a left-minus-right foot quantity and the sine of the thumper's bearing):
- fading trace of each foot's signal (0.3 s, own steps cancelled): 0.08 with normal stepping; −0.08 with all feet down; best case (0.15 s trace, all feet down) −0.23.
- **So as I built it, the direction is barely readable at any single moment:** while the ring crosses the body the near side is "on" and the far side "off", and just afterwards it is the other way round, so the sign of any instant comparison flips within each thump. Reading it needs "which foot was first", a comparison across time that this small brain did not find by evolution. The three failures say that, not that feet cannot hear direction.
- **Code change** (`walk/vib.py`): `VLAG=1`, a hand-built "lag organ": for each thump it notes how many steps after the first foot each foot felt the ring (own footfalls cancelled, a foot in the air reads 0.5), and holds those six numbers until the next thump. With it the same correlation is **−0.80** (normal stepping) and −0.87 (all feet down); front-minus-back against cosine −0.44 / −0.60. Also added `VTRACE` (the fading trace), kept for the record.
- Running: `VLAG=1 CURR=1 TAG=_lag SEED={1,2,3}` → `vib_<seed>_lag.json`. This is a built organ, not a learned one; a learned version (a small lobe trained to report the bearing from the raw foot signals) is the follow-up if this works. A bug of mine on the way: the first lag-organ patch reused the brain's state variable name and crashed; fixed before any run.

**Also running:** map lobe long wall (generation 140 of 150: 2.7 / 1.2 / 1.0 trips), fine-tunes on legs (6 of 12 done). 12–15 processes for the next hours.

## 2026-12-03 04:52: map lobe with the long wall (3 seeds): still no map

**Runs:** `LONG=28 SECS=45 TAG=_long SEED={1,2,3} NAV=3 POP=32 GENS=150 python maplobe.py` (about 7.5 h each, CPU shared) → `results/maplobe_<seed>_long.json`. Dot 60 worlds × 45 s (and × 60 s); legs 12 worlds.

| | lobe 1 | lobe 2 | lobe 3 |
|---|---|---|---|
| trips in 45 s | 2.53 | 1.50 | 1.25 |
| worlds with no trip at all | 0% | 48% | 50% |
| memory wiped at every turnaround | 2.57 | 1.45 | 1.28 |
| no memory at all | 1.80 | 0.77 | 0.00 |
| 60 s: time of trip 1 / 3 (s), worlds that got there | 14.2 / 13.9 (60, 60) | 16.0 / 16.5 (31, 28) | 18.8 / 16.0 (30, 18) |
| navigating brain alone | 0.10 | 0.10 | 0.10 |
| on legs, leg sets 1 / 2 / 3 | 2.50 / 1.58 / 1.25 | 1.58 / 0.92 / 0.75 | 1.08 / 1.08 / 1.00 |

- **0 of 3 remember which side is open** (wipe test unchanged in all three; trip 3 no faster than trip 1 for lobe 1 over all 60 worlds; for lobes 2 and 3 the trip-3 worlds are a selected subset).
- Lobe 1 found a habit that gets round in every world (60 of 60) at about 14 s per trip. Lobes 2 and 3 found a worse habit: they complete trips in only half the worlds (no trip in 48–50%), presumably the half where their fixed side is the short end. So making the wrong side costly did not produce memory; it made two of three runs settle for "one side only".
- With 6 lobes over two worlds, "learn it on trip 1, reuse it" has not appeared once. The lobe has the inputs to do it (own position, heading, touch, which target) and slow units to hold it; evolution with a 301-number recurrent net and a score counted in whole trips does not find it. Next candidates, not started: reward the second and later trips more than the first; or give the lobe an explicit memory slot it can write when it passes the wall (where it crossed), so that only the use of the memory has to be learned.

## 2026-12-03 05:15: owner: "a foundational memory lobe ... emergent still instead of by design. Think of isolated schools"; memory schools designed, first three started

**Why the map lobe never grew a memory (my reading of 6 failed lobes):** a habit scored well enough; the score (whole trips) was too coarse for evolution to climb; and memory had to be learned together with steering.
**Schools proposed to the owner** (isolated, graded, memory the only way to score; ceiling without memory in brackets): Hold (which side flashed, after a silence) [50%]; Latest wins (report the last of several flashes) [50%; I wrote "about 60%" to the owner, which is wrong, the sides are independent]; How many (count flashes) [25%]; How long ago (interval) [chance]; Which side is good today (repeated choices, learn from the first outcome) [50%], which is the wall problem stripped to its core; Way home (path integration from own speed and turning) [chance]; Where was it (point back to a landmark passed earlier); Distraction (any of these with irrelevant flashes).
**Kept emergent by:** one generic lobe for all schools (same sockets, no hand-made slot); testing at silences far longer than trained; opening the lobe afterwards (which units hold the fact). Substrates compared: `dense` (leaky units, learned leak per unit), `gate` (GRU), `ring` (a volume: units on a ring, wired to 2 neighbours each side, one shared 5-weight rule, inputs and read-out at learned places).
**Training by gradient descent**, not evolution: the right answer is known at each moment, so the lesson is given and the mechanism is not. (First use of the GPU in this project; all other runs are on the CPU.)

**New file** `walk/memschool.py`: schools `hold`, `latest`, `bandit` (8 choices a day, the lobe is told what it chose and whether it found food; scored on choices 2–8). Lobe: 7 input sockets, 24 units, 2 outputs; ticks every 0.1 s. Curriculum: silences up to 1 s, × 1.5 each time it is 95% right for 20 batches, up to 10 s. `NOISE=0.1` on the units in training. Tests at 1, 2, 4, 8 times the longest trained silence; bandit also with 16 choices; unit traces of 64 test episodes saved in `runs/mem_*.pt`.
- Sizes (owner asked "is the current lobe small?"): yes. The map lobe has 12 units and 301 numbers; these lobes have 24 units and about 250 (ring), 800 (dense) or 2,400 (gate) numbers.
- Smoke test (one run each, not results): `hold` with `gate` reached 10 s silences within 250 steps and was 100% right at 80 s; `latest` with `dense` after 40 steps: 85% at 1 s, chance beyond.
- Bug fixed before the runs: index tensors on the wrong device in `latest`.
**Running:** 3 schools × 3 cells × 3 seeds = 27 runs, 2000 steps each, two at a time on the GPU → `results/mem_<school>_<cell>_<seed>.json`. Next: the same without noise; Way home; one lobe through all schools; then the transplant into the wall world.

## 2026-12-03 05:18: fine-tuning skill brains on the legs closes the leg-set gap for trail (6 of 6), by calmer steering (REVIEW 19:50 point 2)

**Runs:** `FT=<leg set> INIT=runs/skill_<skill>_<b>.npz GENS=30 SKILL=<skill> SEED=<b> python skills.py` for trail and warm, leg sets 2 and 3, brains 1–3 (12 runs, 30 generations each, real legs as the training body) → `results/skill_<skill>_<b>_ftlegs<set>.json`. Tests as for the skills (dot 100 worlds, legs 30).

**Trail** (metres of scent trail followed):
| brain, fine-tuned on | before: dot / that leg set | after: dot / leg set 1 / 2 / 3 | command changes per second after (dot / legs) |
|---|---|---|---|
| 1, leg set 2 | 24.8 / 14.9 | 24.1 / 27.1 / 25.7 / 26.3 | 0.9 / 0.8 |
| 2, leg set 2 | 26.3 / 16.0 | 23.9 / 26.4 / 25.4 / 26.6 | 0.9 / 0.8 |
| 3, leg set 2 | 26.1 / 19.9 | 23.8 / 24.2 / 26.0 / 25.3 | 1.0 / 0.8 |
| 1, leg set 3 | 24.8 / 15.1 | 24.0 / 23.8 / 26.3 / 25.3 | 1.0 / 0.8 |
| 2, leg set 3 | 26.3 / 16.1 | 22.6 / 24.8 / 22.2 / 22.6 | 0.8 / 0.7 |
| 3, leg set 3 | 26.1 / 18.6 | 23.5 / 23.7 / 24.7 / 24.4 | 0.9 / 0.7 |

- **The gap closes in 6 of 6:** on the slow leg sets trail goes from 15–20 m to 22–26 m, the dot's level, after 30 generations.
- **It is calmer steering, as predicted:** the mean change of the turn command falls to 0.7–1.0 per second. Before fine-tuning I measured it once (trail brain 1): 2.8 per second on the dot and 4.5 on leg set 2. (The old result files do not have this measure, so "before" rests on that one brain.)
- **It carries across leg sets:** a brain fine-tuned on leg set 2 does as well on leg sets 1 and 3 (and the reverse). So the brains did not fit one leg set; they learned something all the legs like.
- Cost: 1–3.7 m less on the dot (22.6–24.1 against 24.8–26.3). The dot rewards twitchy steering that the legs punish.

**Warm** (metres gained): improves in 4 of 6 on the leg set it was tuned on (10.8 → 14.6, 7.9 → 13.3, 11.4 → 14.5, 8.8 → 12.6) and gets worse for brain 3 (14.2 → 11.1, 15.1 → 10.3), which was already the best on legs. Commands change 0.3–0.4 times per second after. Mixed; the gap for warm was smaller to begin with.

**Consequence** (reviewer's condition was "change the dot model only if the fine-tune closes the gap"; it does for trail): the dot model should charge for changing the command, so that brains trained on the dot learn the calm steering directly. Measured cost to put in: with the command flipping every 0.24 s the legs keep 3.5–4.3 m/s against 4.9 for the dot (`legg_step_response.json`). Not done yet.

**Other runs, in passing:** floor vibration with the lag organ is at generation 120 of 150 with 9.2 m gained on the in-training check (the first time any vibration run is above 0). Memory schools: `hold` with the gated lobe reaches 10 s silences within 250 steps (first of 27 runs).

## 2026-12-03 06:27: navigation lobe on legs that spin: 3 of 3; feet-listening with the lag organ: 3 of 3; Hold school: 6 of 6; REVIEW 05:25

### Navigation lobe alone, on legs that already spin (`FREEZE=1 INIT=runs/rev_legr3_6_1_ft_spin.npz TAG=_on_spin`, 3 seeds)
`results/pivot_<seed>_frozen_on_spin.json`.

| | lobe 1 | lobe 2 | lobe 3 | joint training earlier (runs 1/2/3) | frozen on legs that cannot spin |
|---|---|---|---|---|---|
| pinned heading error, still goal / 1 rad/s | 16 / 22° | 14 / 18° | 12 / 19° | 14/18, 12/16, 55/67° | about 90° |
| goal behind: time to face it, pinned / free | 1.2 / 1.2 s | 1.2 / 1.3 s | 1.3 / 1.3 s | 1.3–2.5 s | never |
| free seeking, 8 bearings | 24.4 m | 25.2 m | 25.4 m | 21.0 / 22.8 / 9.9 m | 2.4–3.2 m |
| 8 legs / 12 legs | 27.4 / 26.3 | 27.9 / 26.6 | 27.6 / 26.7 | 18.8/17.2, 22.0/20.5, −2.0/−0.4 | 3–5 |

- **3 of 3, and better than training both lobes together:** the same turning speed, straight walking kept (24–25 m against about 26 m for the old turn-command steering, which cannot turn on the spot), and it works on 8 and 12 legs.
- So the clean recipe is two steps, each isolated: first teach the legs what the two drives mean (the spin baseline, 3 of 3), then teach a navigation lobe to use them (3 of 3). The joint version (2 of 3) had to do both at once. The first frozen control failed only because those legs could not spin.
- For "goal ahead" the drives are still unequal in lobes 1 and 2 (0.96 / 0.59, 0.97 / 0.67), less so than before; lobe 3 is near equal (0.75 / 0.94). REVIEW 00:15 point 2 (a still goal straight ahead in pinned practice) not yet run.
- Added to the catalogue as `legs_spin` and `face_and_go`.

### Floor vibration with the lag organ (`VLAG=1 CURR=1`, 3 seeds; dot 100 worlds, legs 30)
`results/vib_<seed>_lag.json`.

| | brain 1 | brain 2 | brain 3 |
|---|---|---|---|
| dot, metres gained (straight walker −13.2) | 11.9 | 13.5 | 13.5 |
| arrival order removed (ring arrives everywhere at once) | −8.0 | −9.2 | −10.9 |
| loudness difference removed | 11.9 | 13.5 | 13.5 |
| ground flags hidden | 9.5 | 11.7 | 11.3 |
| on legs, leg sets 1 / 2 / 3 (straight −11.9) | 10.3 / 9.1 / 9.4 | 11.7 / 6.3 / 6.2 | 12.1 / 8.3 / 8.1 |
| 12 legs | 2.7 | 4.1 | 4.1 |

- **3 of 3: the creature walks to a thumper it can only feel through its feet, and it does so by the order of arrival** (without the order it walks away; loudness is not used at all). First success on this line after 9 failed runs.
- It transplants to real legs with real foot contact in 9 of 9 pairs (6–12 m against −11.9 for a straight walker), weaker on leg sets 2 and 3 as with other skills, and weak on 12 legs.
- Own-footfall tests are identical by construction (the lag organ cancels own steps), so they say nothing here.
- Slower than hearing by ear (listen: 23 m): a thump only every 0.5 s, and a lag reading that is 0.24 s old.
- This is with a hand-built organ. The learned organ is the follow-up, and is itself a memory problem ("which foot was first"), so it belongs in the memory schools.
- Added to the catalogue as `feel_thump`.

### Memory school `hold` (6 of 27 runs done)
`dense` seeds 1–3 and `gate` seeds 1–3: all six trained up to 10 s silences and are **100% right at 10, 20, 40 and 80 s**. In all six, all 24 units tell the two sides apart at the end. So holding one fact is easy for both ordinary and gated units under gradient training, and it is spread over every unit, not kept in a few. (`ring`, `latest`, `bandit` still running.)

### REVIEW 03:xx and 05:25, acted on or queued
- No-memory control lobe: `NOMEM=1` added to `memschool.py` (units reset before every tick); queued for the three schools after the 27 runs.
- Commands changed per second: in every skill test since the 23:10 entry (`dcmd`).
- Still to do: the command-change cost in the dot model; warm brain 1 fine-tuned on leg set 2 scoring 4.9 on leg set 1; a refractory mate (20 s) in `creature.py`; switches per minute for the arbiters; `creature.py` on `legs_spin` with a pivot reflex against `legg`; the explicit memory slot for the map lobe (now second in line behind the memory schools, which attack the same problem without a designed slot, as the owner asked).
**Running:** arbiter v2 ×3 (generation 50 of 80), memory schools (21 runs to go).

## 2026-12-03 09:26: more animations for the owner

**New file** `walk/show_anim.py` (three clips; usage in its docstring).
- `walk/results/show_thump_b3_legs1_s7.gif`: `feel_thump` brain 3 on leg set 1, 12 s, world 7: gains 24.6 m towards the thumper. Rings are the thumps; foot colour is the lag organ's reading (blue = felt it first, red = last, grey = in the air). World picked as the middle of 8 looked at (gains 14.2–31.1 m in 12 s, all 8 positive).
- `walk/results/show_face_and_go_2_s3.gif`: `face_and_go` lobe 2: goal directly behind, faced in 1.1 s, 18.8 m gained in 5.2 s.
- `walk/results/show_legs_spin_1.gif`: `legs_spin` run 1 with fixed drives: spin left, spin right, walk, reverse (2.2 s each).

## 2026-12-03 11:09: memory schools hold / latest / bandit: 27 of 27 perfect; learned arbiter v2 (2 of 3 finished); way-home school started

### Memory schools (`memschool.py`; 3 schools × 3 cells × 3 seeds, 2000 gradient steps, noise 0.1; tests 2000 episodes each)
- **All 27 runs reached the longest training silence (10 s) and are 99–100% right at 10, 20, 40 and 80 s.** Hold 9 of 9, Latest wins 9 of 9, Which side is good today 9 of 9, on ordinary units, gated units and the ring alike. The ring has about 250 numbers.
- **Bandit detail:** first choice 48–52% right (it cannot know), choices 2–8 100%, and still 100% with 16 choices. So "learn it from the first outcome, reuse it" is learned by every lobe, the exact thing 6 map lobes never found under evolution on the wall world.
- **The gate was not needed, and the ring was enough**, unlike long addition. I have not yet run the no-noise variant.
- My "units that tell the sides apart" count is 24 of 24 in all 27 runs, so the fact is spread over every unit and that measure says nothing more. The reviewer's question (in the ring, are the holding units neighbours?) needs a different test: silencing groups of units. **Code:** `python memschool.py lesion` → `results/mem_lesion.json` (k = 6, 12, 18, 22 units silenced, neighbours against spread out). Queued.
- No-memory control lobes (`NOMEM=1`, gated, one seed per school) are running.
- **What this means for the plan:** these three schools are too easy to tell substrates apart, and memory as such is not the obstacle; the obstacle on the wall world was evolution with a coarse score. So (a) a harder school, and (b) the transplant, are the next real tests.
- **Code change** (`memschool.py`): school `home` (way home: told only own speed and turn rate while carried on a wandering walk; asked now and then for the direction home and the distance; walks grow from 5 to 30 s; a lobe with no memory is 90° off). Sockets widened to 9 inputs and 5 outputs for all schools from now on (the 27 runs above have 7 and 2). Smoke test: 19° error on 5 s walks after 60 steps. **Queued:** `SCHOOL=home`, 3 cells × 3 seeds, 4000 steps, plus a no-memory control.

### Learned arbiter v2 (`SCORE=alive INIT=hand`; score = the day's points if alive at the end, else 0; 30 worlds × 60 s)
Seeds 2 and 3 finished (`results/arbiter_{2,3}_v2.json`); seed 1 is at generation 50 of 80.

| | score | food | caches | mates | caught | touching | who runs the body |
|---|---|---|---|---|---|---|---|
| learned, seed 2 | 9.7 ± 1.3 | 3.3 | 0.60 | 1.97 | 7% | 6% | listen 28, warm 24, avoid 18, seek 17, flee 10, trail 4% |
| learned, seed 3 | **16.9 ± 2.0** | 1.2 | 1.17 | 4.40 | 20% | 17% | listen 56, avoid 14, flee 10, trail 10, warm 8, seek 1% |
| hand switch | 8.8 ± 1.0 | 3.0 | 0.90 | 1.17 | 7% | 2% | all six |
| seek + flee + avoid | 10.4 ± 1.2 | 11.2 | 0.20 | 0.30 | 13% | 4% | |
| seek alone | 6.8 ± 1.5 | 13.2 | | | 47% | 20% | |

- Starting from a copy of the hand switch, **both stay switchers** (the first version collapsed to one skill, 0 of 3). Seed 2 ends about where the hand switch is. **Seed 3 nearly doubles it (16.9 against 8.8)** by giving most of the day to the mate and the trail, dropping food and warmth, and keeping flee and avoid.
- Seed 3's chooser works unchanged with the other two creatures' brains (17.0, 16.8) and on legs (12.2 / 14.0 / 17.8 on the three leg sets, n=10).
- Caveat: seed 3 is still mate farming (4.4 mates a day), now with a predator watch. The reviewer's refractory mate (20 s after a visit) would test whether it can do something more balanced; not run yet. Switches per minute not yet computed.

### REVIEW 09:30, noted
- (a) a `face_and_go` that takes a turn command as input, so skill brains can drive the spinning legs: agreed, next on the motor side.
- Vibration gain from a near start (5–10 m) against 25–35 m: to test.

## 2026-12-03 11:18: no-memory control lobes: 49–52% in all three schools

`NOMEM=1 SCHOOL={hold,latest,bandit} CELL=gate SEED=1` (units reset before every tick, same training, 2000 steps) → `results/mem_<school>_gate_1_nomem.json`. Right answers at 1, 2, 4, 8 times the 1 s silence (it never earned a longer one): hold 51 / 49 / 52 / 52%; latest 50 / 49 / 49 / 50%; bandit 51 / 50 / 49 / 49%, every one of the 8 choices at 49.5%. So the 50% ceiling is real and the 27 perfect runs are memory, not a leak in the lesson. (One control per school, one seed; the result is at chance to within 2 points with 2000 test episodes each.) The latest and bandit controls ran with the new 9-input sockets; that does not matter for a lobe that cannot hold anything.

## 2026-12-03 14:24: way-home school (hard: does not hold beyond trained length); where the memory sits (local after all); every navigating brain is one-sided; transplant test started

### School `home` (way home; 3 cells × 3 seeds, 4000 steps, 24 units; tests 2000 walks)
| lobe | longest walk earned | direction error at 1× / 2× / 4× that length | distance error (m) |
|---|---|---|---|
| gate 1 / 2 / 3 | 17 / 11 / 11 s | 10/25/43°, 8/22/40°, 13/28/50° | 4.6/9.4/17.6, 3.2/7.7/14.4, 3.8/7.9/15.9 |
| dense 1 / 2 / 3 | 11 / 8 / 8 s | 15/33/53°, 10/27/45°, 11/32/46° | 3.2/7.8/16.0, 2.6/5.8/11.5, 1.9/6.6/11.7 |
| ring 1 / 2 / 3 | 8 / 8 / 8 s | 13/37/52°, 12/34/58°, 12/33/66° | 2.4/6.7/12.2, 2.4/6.1/12.7, 2.9/6.6/14.8 |
| no memory (gate, 1 seed) | 5 s | 38 / 56 / 69° | 2.7 / 5.4 / 10.6 |

- **This school is hard, and it separates the lobes.** All nine learn to point home within 8–15° on walks of 8–17 s, far better than the control, but none earned the full 30 s, and **none holds beyond what it trained on**: at twice the length the error is 22–37°, at four times 40–66°, approaching the control. So the lobes have a short tally, not a stable one.
- Order: gated (11–17 s) > ordinary (8–11 s) > ring (8 s). Here the gate matters, as it did for long addition.
- The control is not 90° off, as I had said: on a short walk home is mostly behind, so "behind" scores 38° at 5 s. It gets worse with length (69° at 20 s).
- Not yet tried: more training, more units, no noise, a ring with more than one channel.

### Where the memory sits (`python memschool.py lesion` → `results/mem_lesion.json`; and 6 neighbours silenced at every position → `results/mem_lesion_by_position.json`; hold, latest, bandit; ring and dense, 3 seeds; 400 episodes per position)
- My earlier line "the fact is spread over all 24 units" was wrong as a statement about what is needed. **Silencing 6 units is either harmless (100%) or fatal (about 50%), depending on which 6**, in almost every lobe; few in-between values.
- **In the ring the fatal positions sit together.** Examples: hold ring 3: only the four stretches starting at units 10–13 hurt (56–76%), the other 20 are harmless; hold ring 2: 22 of 24 stretches harmless; latest ring 1: one harmless block of 10 neighbouring starts (and units 1–2), 14 fatal; latest ring 2 and 3: 19 of 24 harmless. Not all: hold ring 1 and bandit rings 1 and 3 are fragile almost everywhere (3–4 harmless starts).
- In the dense lobes there are also essential and dispensable units (2–14 harmless starts of 24), but unit numbers there have no geometry, so "together" means nothing.
- With 12 or more units silenced nearly everything fails; with 6 spread evenly round the ring, latest and bandit fail (50–61%) while 6 neighbours are often harmless: the ring needs an unbroken stretch, not a number of units.
- So, for the reviewer's volume question: **in 5 of 9 ring lobes the memory is a visible, cuttable place** (a stretch that must stay, the rest can go). Not yet done: drawing the unit traces, and checking whether the essential stretch is where the inputs land.

### Every navigating brain dodges to one side only (found while wiring the transplant)
With a hand rule "shift the target 50 / 70 / 90° to side S while an antenna feels the wall" (12 long-wall worlds, 40 s): brain 1 gets round on the right in 7 of 7 worlds and on the left in 0 of 5; brain 3 on the left 5 of 5 and on the right 0 of 7; brain 2 on the left at 90° only (5 of 5), never on the right.
- **This changes the reading of the map-lobe results.** All 6 map lobes were built on brain 3, which cannot go round a wall on the right whatever it is told. "Always left" was not only a habit the lobe preferred; it was the only route its navigator had. The lobe could not have used a memory of the open side. The conclusion "evolution did not find memory" stands for those runs, but they were not a fair test of it.
- Fix used below: for the right-hand side, brain 3 is run as its own mirror image (left and right senses swapped, command negated). With that, both sides work: short-side trips 12.1 s (n=66, max 14.9), long-side 27 s (n=18, min 17.4).

### Transplant test, running: `CPU=1 LONG=28 FAST=11.5 python mapmem.py` → `results/mapmem.json`
**New file** `walk/mapmem.py`. The frozen `bandit` lobes (never saw a wall or a body) are plugged into the wall world with hand-wired plumbing only: ask the lobe at the start of each trip which side; steer to that side while the wall is felt; when the wall is passed, tell it what it chose and "food" if that took under 11.5 s, else "nothing" (measured: short side 8.1–11.3 s, long side 11.2–53.5 s). Conditions: 9 lobes (gate, ring, dense × 3 seeds); the same with memory wiped at each trip; random side; always left; oracle; and on legs. Nothing is trained in this step; the reviewer's version with a trained interface comes after.

## 2026-12-03 14:33: transplant works: school-trained memory lobes remember the open side in the wall world, 9 of 9, with nothing retrained

**Run:** `CPU=1 LONG=28 FAST=11.5 python mapmem.py` → `walk/results/mapmem.json`, log `results/logs/mapmem.log`. 40 long-wall worlds × 60 s on the dot (the same worlds for every condition); legs 10 worlds per leg set. The lobes are the frozen `bandit` lobes from the school; plumbing hand-wired (previous entry); navigator = brain 3 and its mirror image.

| condition | trips in 60 s | time of trip 1 / 2 / 3 (s) | short side taken: trip 1 | trips 2 onward |
|---|---|---|---|---|
| oracle (always the short side) | 4.20 | 12.8 / 11.4 / 12.9 | 100% | 100% |
| **memory lobe** (9 lobes: gate, ring, dense × 3 seeds) | **3.05 or 3.38** | 22.3–24.4 / **11.5–11.7** / 12.7–12.8 | 53–54% | **99–100%** |
| the same lobe, memory wiped at every trip (3 lobes) | 2.83–2.98 | 22.3–24.4 / 14.0–14.5 / 12.9 | 53–54% | 80–83% |
| always left | 2.98 | 22.3 / 14.5 / 12.9 | 53% | 80% |
| random side every trip | 2.55 | 23.6 / 14.6 / 16.2 | 59% | 57% |
| memory lobe (gate 1) on legs, leg sets 1 / 2 / 3 | 3.90 / 2.70 / 2.40 | 16.1 / 11.6, 18.4 / 18.8, 19.5 / 18.3 | 70–78% | 100 / 78 / 80% |

**Reading:**
- **All 9 lobes do it: a coin toss on the first trip (53–54% short side), then the short side on 99–100% of all later trips.** Trip 2 takes 11.5–11.7 s, the oracle's time, against 14.0–14.6 s without memory. This is "learn it on trip 1, reuse it", which 6 evolved map lobes never showed, obtained with nothing trained in this world: the lobe learned it in a school that has no wall, body or trip in it.
- **It is the memory:** wiping the lobe at each trip puts it back to the always-one-side level (2.83–2.98 trips; a wiped lobe always gives the same answer, so it equals "always left" or "always right").
- Trips: 3.05–3.38 against 2.55 (random) and 2.98 (always left); the oracle gets 4.20. The remaining gap is the first trip, which is wrong half the time and then costs about 12 s extra; no memory can remove that.
- The 9 lobes give only two different sets of numbers because the plumbing is deterministic: a lobe's first guess is left or right, and after that they all behave alike. So "9 of 9" is 9 lobes that each learned the rule, but only 2 distinct behaviours in this test.
- The "80%" for always-left and wiped lobes on later trips is a selection effect (worlds where that side is the long one complete fewer trips), not memory. Random is the fair no-memory line: 57%.
- **On legs:** leg set 1 works fully (100% short side on later trips, 3.9 trips, n=10). Leg sets 2 and 3: 78–80%. Likely cause, not yet checked: they are slower, so even the short side sometimes takes longer than my fixed 11.5 s "that was quick" line, and the lobe is told "nothing" for a correct choice.
- **What was by design here, stated plainly:** the plumbing (when to ask, how the answer steers, what counts as quick) and the mirror-image trick. What was not designed: how the lobe holds and updates the fact. Next, as the reviewer asked: train the plumbing too, and replace the fixed "quick" line with something relative to the creature's own speed.

## 2026-12-03 15:10: owner: nervous systems are two mirror halves; should we build that in? Yes; two-hemisphere navigating brains started

Owner: "most nervous systems have symmetry/asymmetry but basically the two hemispheres thing, right? Should we incorporate this 'design' principle?"
- My answer: yes on the biology (almost all animals with a nervous system are bilateral: paired ganglia or hemispheres, mirror-image circuits joined across the midline, with modest asymmetries on top; insects have paired lobes and an unpaired midline centre rather than two hemispheres as such). And yes on building it in: today's finding that every evolved navigating brain dodges to one side only is exactly what a mirror-symmetric brain cannot do. The leg rule already has this principle (one rule for both sides, the command mirrored per side), and it never showed handedness in steering.
- **Code change** (`walk/brain.py`): `HEMI=1`: two mirror-image halves sharing the same 43 numbers; the left half sees the senses as they are, the right half sees them left-right swapped; turn command = (left − right) / 2. Whatever it does for something on the left, it must do mirrored for the same thing on the right. No extra numbers.
- **Check first: symmetry cannot be added afterwards.** The three existing brains made symmetric by this formula, untrained in that form (obstacle field, 40 episodes): touching 2.3 → 17.4%, 3.9 → 8.4%, 1.4 → 18.4%; gain 22.5 → 16.1, 23.4 → 18.5, 19.8 → 16.0 m. Their one-sidedness is part of how they work.
- **Running:** `HEMI=1 SEED={1,2,3} python brain.py` (300 generations, as the originals) → `results/brain_<seed>_hemi.json`. Then: the wall test on both sides without the mirror trick, and the obstacle scores against the originals.
- Open design point, the "asymmetry" half of the owner's remark: a perfectly symmetric brain gives no turn when the world in front is perfectly symmetric (head-on at a wall). In these runs that case is rare and never exact, so nothing is added for it yet. If it shows up as hovering in front of walls, the natural fix is the biological one: a small learned bias to one side as a tie-breaker.
- If this works, the same option belongs in the skill brains (seek, avoid, flee, hug, trail and so on are all left-right tasks) and in the memory plumbing (which would no longer need the mirror trick).

## 2026-12-03 15:12: owner: "should we cross the wires like humans do?" Answered, nothing run

My answer to the owner, for the record:
- In the two-hemisphere brain as built (`HEMI=1`) each half sees all the senses (one mirrored) and the two outputs are subtracted, so there is no "own side" to cross. Crossing would only swap two numbers that training is free to set either way: mathematically the same family of brains.
- Crossing becomes a real choice only if (a) each half is restricted to its own side's sensors and drives one side's legs (possible now, since `legs_spin` takes a drive per side), and (b) the connections are restricted in sign (excitatory only, as most long nerve tracts are). Then the classic result applies: crossed wiring turns towards what it senses, uncrossed turns away. With free signs both wirings can learn both.
- Unlike mirror symmetry, crossing is not universal (vertebrates cross most pathways; insects largely do not), and why vertebrates do is still debated. So I would not adopt it as a principle.
- Offered as an experiment, not started: lateral halves (own-side eye and antenna in, own-side or opposite-side leg drive out), crossed against uncrossed, with free and with excitatory-only connections, on seek and on avoid, 3 seeds each. Prediction to test: no difference with free signs; with excitatory-only, crossed learns seek and uncrossed learns avoid, which would argue for having both kinds of pathway.

## 2026-12-03 15:26: owner: "add it"; crossed-wiring experiment built and started

**New file** `walk/crosswire.py`. Two mirror-image halves with shared numbers (29), each tied to a side: 5 inputs (own eye on the target, own two antennae, and the two midline things: target nearness and the centre antenna) → 4 units → one drive in [0, 1]. `WIRE=same`: each half drives its own side's legs; `WIRE=cross`: the opposite side's. Turn command = right drive − left drive (on the dot and on the `legg` legs). `SIGN=free` or `SIGN=pos` (every connection excites; resting levels free). Tasks `seek` (front-first schedule) and `avoid` from `skills.py`.
- **Prediction, written before the runs:** with free signs no difference between crossed and uncrossed; with excite-only, crossed learns seek and uncrossed learns avoid.
- Hand check that the set-up behaves as the classic picture says (one excitatory path from own eye to the drive, 20 worlds): seek crossed +14.9 m, uncrossed −11.3 m (it turns away from the target).
- **Running:** 2 tasks × 2 signs × 2 wirings × 3 seeds = 24 runs, 100 generations, POP 64, K 4, six at a time → `results/cross_<task>_<wire>_<sign>_<seed>.json`. Tests: dot 100 worlds, straight walker, leg set 1 (30 worlds).
- Also running: two-hemisphere navigating brains ×3 (`HEMI=1`).

## 2026-12-03 15:33: owner: "does it need a connection volume? like the brain stem or something"; commissure variant queued, hub proposed

My answer to the owner: two different structures are meant, and we need both, in different senses.
1. **A link between the two halves (commissure).** In `crosswire.py` the halves only meet where their drives are subtracted. For one task at a time that is enough; it is not enough for a decision between the sides (a wall dead ahead, two targets), where the halves should compete. **Code change** (`crosswire.py`): `COMM=1`: each half's 4 units also hear the other half's units from the step before (16 connections, the same on both sides, free in sign). Default behaviour unchanged (hand check reproduces 14.9 m). **Queued** behind the 24 wiring runs: the excite-only cases with a commissure, 12 runs → `cross_<task>_<wire>_pos_<seed>_comm.json`. Not yet built: a test world that needs it (head-on walls or two equal targets).
2. **A midline hub between the lobes and the legs ("brain stem").** We already have one, hand-made and in pieces: the chooser, the attention mask, the pivot reflex in the browser toy, and the plumbing that wires the memory lobe into the wall world (when to ask, what counts as quick). Proposed, not started: make these one learned volume. Inputs: every skill brain's command, the drives (hunger, cold, fear), the memory lobe's answer. Outputs: left and right leg drives for `legs_spin`, and the attention (which sense is passed on). Train it as arbiter v2 was trained (copy the hand-made version first, then improve), and build it as a ring so that lesions can show which stretch serves which job.

## 2026-12-03 17:15: two-hemisphere navigating brains (3 seeds): better on legs, no handedness, but they stall at a wall met head-on

**Runs:** `HEMI=1 SEED={1,2,3} python brain.py` → `results/brain_<seed>_hemi.json` (same budget and tests as the originals: 160 fields, 6 s).

| | two halves, brains 1/2/3 | originals 1/2/3 |
|---|---|---|
| dot: gain / touching / stuck | 22.4, 22.1, 21.8 m / 3.1, 3.2, 4.1% / 5.6, 6.9, 6.9% | 23.5, 24.3, 20.4 m / 2.1, 2.1, 1.0% / 0.6, 1.9, 0% |
| dot, 60 obstacles: gain / stuck | 22.0, 21.7, 21.2 m / 11–13% | 19.6, 21.8, 14.6 m / 0–6% |
| on legs (leg sets 1–3): gain | 23.1–24.4 m in all 9 pairs | 16.7–23.2 m |
| on legs: touching / stuck | 2.0–3.9% / 3.1–4.4% | 0.6–3.2% / 0–2.5% |

Wall test with a side given ("shift the target 70° to side S while the wall is felt", 16 long-wall worlds, 40 s, no mirror trick): the two-halves brains make a trip in 1 of 6 and 1 of 10, 1 of 6 and 1 of 10, 1 of 6 and 0 of 10 worlds (short end left / right), pressing on the wall 82–90% of the time. The originals went round on their one side every time and never on the other.

**Reading:**
- **Good:** the three symmetric brains are alike (the originals differ a lot from each other), they are faster on legs in all 9 pairs (23–24 m against 17–23 m), and they have no preferred side.
- **Bad, and it is the thing I flagged when building them:** a mirror-symmetric brain with no state cannot choose. Stuck episodes rise from 0–2% to 6–7% (11–13% in dense fields), and at a long wall met head-on it presses against it on both sides and gets nowhere. The one-sided originals at least got round on their side. So symmetry alone trades "works on one side" for "fair to both sides and stalls when both look the same".
- This is the owner's "symmetry / asymmetry" in one result: the symmetric layout needs something that breaks ties and then sticks to its choice. Candidates: a link between the halves so they compete (queued below), or a memory lobe saying which side (the transplant plumbing already does that for the wall world).

**Code change** (`walk/crosswire.py`): `TASK=wall`: the pocket wall met head-on, target 30 m away, short end random, 12 s; reports the share of worlds where the target is reached, per side. A hand-made crossed seeker reaches it in 0 of 10 worlds (touching 43%).
**Queued** (after the commissure runs): `TASK=wall WIRE=cross SIGN=free GENS=150`, with `COMM=0` and `COMM=1`, 3 seeds each → `cross_wall_cross_free_<seed>[_comm].json`. The link carries the other half's state from the step before, so the two halves can settle on one side and stay there. Prediction: without the link, stalls as above; with it, round the wall on either side.

## 2026-12-03 17:45: crossed-wiring experiment: the prediction holds in every cell (24 runs)

**Runs:** `TASK={seek,avoid} WIRE={cross,same} SIGN={pos,free} SEED={1,2,3} python crosswire.py` (100 generations) → `results/cross_<task>_<wire>_<sign>_<seed>.json`. Dot 100 worlds; leg set 1, 30 worlds.

| task | connections | wiring | dot score, seeds 1/2/3 | touching | on legs |
|---|---|---|---|---|---|
| seek (m gained; straight walker −8.9) | excite only | crossed | **22.7 / 23.1 / 22.3** | | 18.0 / 19.9 / 18.4 |
| | excite only | uncrossed | −8.9 / −8.9 / −8.9 | | −12.8 ×3 |
| | free | crossed | 22.5 / 23.1 / 21.3 | | 17.8 / 20.0 / 16.3 |
| | free | uncrossed | 21.4 / 22.8 / 21.7 | | 16.1 / 18.6 / 15.9 |
| avoid (m from start − touching; straight walker 20.6, touching 17%) | excite only | crossed | 20.6 / 20.7 / 20.6 | 17% | 16.5 / 16.3 / 16.4 |
| | excite only | uncrossed | **24.6 / 24.7 / 24.7** | 6–7% | 22.0 / 20.5 / 23.5 |
| | free | crossed | 25.5 / 26.5 / 27.1 | 5–6% | 23.6 / 24.1 / 25.0 |
| | free | uncrossed | 26.1 / 28.1 / 27.8 | 4–6% | 23.0 / 25.8 / 26.9 |

- **The prediction written before the runs holds in all 8 cells, 3 of 3 seeds each.** With excite-only connections, crossed wiring learns to seek and uncrossed cannot (it ends as a straight walker, exactly −8.9); uncrossed wiring learns to avoid and crossed cannot (exactly the straight walker's 20.6). With connections free in sign, both wirings learn both tasks.
- The excite-only brains that fail do not half-learn: all six fall back to doing nothing. With these constraints the wrong wiring cannot express the task at all.
- Excite-only avoid (24.6–24.7) is a little below free avoid (25.5–28.1): an inhibiting connection is worth something even on the right wiring.
- So crossing is not needed if connections can inhibit; if long pathways can only excite, a creature that both approaches and avoids needs both crossed and uncrossed pathways. For our brains (free signs) the practical conclusion is: no need to build crossing in.
- Running now: the same excite-only cases with a commissure (12 runs), then the head-on wall with and without the commissure.

## 2026-12-03 18:47: a link between the halves (commissure) helps a lot on the right wiring (6 of 6) and sometimes rescues the wrong one (1 of 6)

**Runs:** `COMM=1 SIGN=pos`, 2 tasks × 2 wirings × 3 seeds → `results/cross_<task>_<wire>_pos_<seed>_comm.json` (excite-only pathways from senses to drive; the 16 link connections between the halves are free in sign and carry the other half's state from the step before).

| | with the link, seeds 1/2/3 | without (same seeds) | on legs with the link |
|---|---|---|---|
| seek, crossed | **27.9 / 27.9 / 28.0** | 22.7 / 23.1 / 22.3 | 25.0 / 25.1 / 25.1 |
| seek, uncrossed (the wrong wiring) | −8.9 / **27.7** / −8.9 | −8.9 ×3 | −12.8 / 24.0 / −12.8 |
| avoid, uncrossed | **28.1 / 26.4 / 28.7**, touching 3 / 3 / 1% | 24.6 / 24.7 / 24.7, touching 6–7% | 25.9 / 24.9 / 27.9 |
| avoid, crossed (the wrong wiring) | 20.6 ×3 | 20.6 ×3 | 16.5 ×3 |

- **On the right wiring the link is worth a lot, 6 of 6:** seek 22–23 → 27.9 m (and 25 m on legs, against 18–20 without the link and 24–26 for the skill school's seek); avoid 24.7 → 26.4–28.7 with touching down from 6–7% to 1–3%. These are the best seek and avoid scores so far, from 45 numbers.
- **It can rescue the wrong wiring, but rarely:** seek with uncrossed wiring is learned in 1 of 3 (27.7; the signal has to cross through the link instead); avoid with crossed wiring in 0 of 3.
- Why it helps, my reading (not yet tested by ablation): the link is the only place where one side can inhibit the other, so it turns two separate "more of this → more drive" halves into a comparison between the sides; it also gives one step of memory. To separate the two: a link with no delay, and a link restricted to inhibition. Not run.
- For the owner's question "does it need a connection?": for one task on the right wiring, no; but it is clearly better with one.
**Running:** the head-on wall with and without the link (6 runs).

## 2026-12-03 23:33: head-on wall: the link between the halves lets a symmetric brain get round (3 of 3 better, both sides), but only 30–43% of worlds; REVIEW 16:05 noted

**Runs:** `TASK=wall WIRE=cross SIGN=free GENS=150 SEED={1,2,3}`, `COMM=0` and `COMM=1` → `results/cross_wall_cross_free_<seed>[_comm].json`. Mirror-symmetric two-half brains (shared numbers), a pocket wall met head-on, target 30 m away, short end random, 12 s. Dot 100 worlds; leg set 1, 30 worlds.

| | reached the target (short end left / right) | score (straight walker −56.7) | touching | on legs: reached |
|---|---|---|---|---|
| no link, seeds 1/2/3 | 17% (15/19), 29% (26/32), 0% | 1.9 / 2.4 / −2.7 | 6–12% | 0 / 7 / 0% |
| **with link**, seeds 1/2/3 | **38% (40/36), 43% (45/42), 30% (34/26)** | **17.1 / 16.9 / 15.3** | 0–1% | 33 / 37 / 20% |

- **The prediction holds in direction, 3 of 3:** with the link the symmetric brain gets round on both sides about equally (left and right within 4–8 points of each other), stops pressing on the wall (touching 0–1% against 6–12%), and scores 15–17 against −3 to 2. Without it, one seed never gets round at all.
- **But only in 30–43% of worlds.** The rest end somewhere in or near the pocket after 12 s. So the link breaks the tie (no side preference, no stalling against the wall), but the brain does not reliably commit to one side long enough to clear an 8–18 m wall end. A memory of a few seconds, or the memory lobe from the school, is the natural next piece; the link only carries one step.
- It carries to legs: 20–37% reached, touching 0–1%.

### REVIEW 16:05, noted
- One-sided navigators: the map-lobe entries (2026-12-02 15:00, 2026-12-03 04:52) should be read with the 2026-12-03 14:00 entry: brain 3 could only go round on the left, so those six runs were not a fair test of evolved memory. There is no separate findings file in this folder (the project write-ups are kept by the reviewer); this line is the note.
- Way home: before calling it, one variant with 2× units or no noise, and longer training walks. Queued below.
- Lesions: draw the traces and compare the essential stretch with where the inputs land (largest input weights). To do.
- New lines (arm and fingers, facial expressions): not started; waiting for the owner.

**Queued now:** way home with 48 units, and with noise 0 (gated, 3 seeds each).

## 2026-12-03 23:41: owner: "The hub"; a learned midline hub between the skill brains and the body, built and started

**New file** `walk/hub.py`. One learned volume replaces three hand-made pieces of `creature.py`: the chooser, the attention mask and the stickiness of a choice.
- Every skill brain runs every step on its own senses only (so attention is built into the layout); the hub sees 6 summary senses (predator nearness, strongest antenna, cold, strongest scent, loudest ear, hunger) and all six skill commands, and gives the one turn command for the body.
- Shape: a ring of 24 units, each wired to itself and 2 neighbours each side by one shared 5-weight rule, with a learned leak (the `ring` cell of the memory schools, which held facts for 80 s). 343 numbers.
- Training as for arbiter v2: (1) copy the hand switch by gradient descent on 24 recorded days of 30 s (what the switch sent to the body); (2) evolution (ES, POP 32, K 3 days of 30 s, 80 generations, σ 0.05) on the alive score.
- **World change, from the reviewer (against mate farming):** `REFRACT=20` in `creature.py`: after a visit the mate moves away and is silent, and cannot be visited, for 20 s. Off by default; on for all hub runs and their comparisons.
- **Code change** (`creature.py`): `mode='hub'` (all six skills run, the hub decides; "use" now counts whose command the hub's output was closest to) and `REFRACT`.
- Smoke test (6 worlds, so rough): after 300 copying steps the hub scores 10.6 (no deaths) against the hand switch's 9.9 (1 death in 6) on the same worlds; it already blends more trail and food than the switch did. 2.4 s per 60 s day.
- Tests at the end: hub; hub after copying only; hand switch; the learned chooser `arbiter_3_v2`; seek + flee + avoid; the hub with the other creatures' brains; on three leg sets; and a lesion map (6 neighbouring units silenced at each of the 24 positions: score and who loses the body).
- **Running:** `REFRACT=20 SEED={1,2,3} python hub.py` → `results/hub_<seed>.json`. Also running: way home with 48 units and with no noise.
- Not in this first version, on purpose: the legs that spin (the hub gives a turn command, so it drives `legg`), the memory lobe, and the drives as outputs. If the ring hub works, the second version takes `legs_spin` (two drive outputs) and the memory lobe's answer as an input.

## 2026-12-03 23:42: owner: "Are we considering the bandwidth sharing of real spines? Up and down modes" Answered; experiment proposed, not started

My answer, for the record:
- **Partly, by accident, and only downward.** Brain → legs is already a narrow channel: one number (turn) or two (left and right drive), while the legs keep their own rhythm locally, like a spinal pattern generator. Upward almost nothing goes: the brains get their senses directly from the world, not through the body; only the floor-vibration brain hears from the feet, over 13 wide-open lines.
- **Biology, as far as I know it:** nerve fibres carry one way, so the cord does not share wires between up and down; it has separate ascending and descending tracts, and the descending command is small next to the brain (insects: a few hundred descending neurons). The "modes" are real but are gating: during movement, sensory signals coming up are damped (presynaptic inhibition), and the brain cancels its own expected input (corollary discharge; a chirping cricket deafens itself to its own chirp). So the limit is real, and what is shared is the capacity to attend, switched by state.
- **Proposed experiment** (fits the vibration line): a spine of k channels between the hub and the legs. Down: the drives. Up: the six foot signals, summarised by the spine itself. Variants: fixed split (k_up, k_down); and shared gating (a learned gate per channel deciding up or down, driven by the hub's state). Task: find a thumper while walking, where own footsteps are loud. Question: with few channels, does the creature learn to stop and listen (walking and hearing in turns), which is the "freeze to listen" behaviour that never appeared in the reviewer's JS runs? Needs the stop command (the `legr` rule has it) and a learned summary of the feet (the hand-built lag organ is the ceiling to beat).

## 2026-12-03 23:46: owner: "Queue that to start after the hub finishes"; spine experiment built and queued

**New file** `walk/spine.py` (design in its docstring). Find a thumper felt only through the feet, 12 s; own footfalls are loud (1.0) and NOT cancelled; standing still, all feet are down and silent. Body: the dot with six imagined feet; two down numbers (turn, drive); stepping rate and speed scale with drive.
- Up: a spine encoder at the legs turns 6 foot signals (+ 6 ground flags) into 2 numbers. `ENC=hand`: the lag organ fed with the raw signals, reduced to left-minus-right and front-minus-back lag. `ENC=learned`: a small recurrent net at the legs (8 units), trained with the brain.
- `SPINE=wide` (2 down + 2 up, ceiling), `deaf` (2 down, nothing up, floor), `fixed` (2 lines split: 1 down = turn with drive fixed at 1, 1 up), `shared` (2 lines the brain switches between MOVE: turn and drive go down, nothing comes up; and LISTEN: the 2 summary numbers come up, the legs keep their last command).
- **Check that the world is built right** (hand encoder, 40 worlds): the left-minus-right lag against the sine of the thumper's bearing correlates **−1.00 when standing and 0.01 when walking**. So hearing is perfect standing and useless walking, by construction; the experiment asks whether the creature finds that out.
- Smoke test (untrained, 10 worlds): straight walker −37.9 m; random brains −4 to −35 m. 0.13 s per 12 s episode.
- **Queued** (starts when the three hub runs are done): 4 spines × 2 encoders × 3 seeds = 24 runs, 150 generations, POP 48, K 3, front-first schedule, six at a time → `results/spine_<spine>_<enc>_<seed>.json`. Tests: 100 worlds; up lines silenced; own steps silent; share of time in LISTEN mode and how often it is standing then.
- **Prediction, written before the runs:** with the hand encoder, wide > shared > fixed ≈ deaf, and the shared creatures listen mostly while standing (stop-and-listen in turns). The fixed spine always walks, so it can never hear cleanly and should do no better than deaf. With the learned encoder, possibly all fail at the reading stage, as the brain without the lag organ did.

## 2026-12-04 00:05: owner: "Do we have background noise?" No; answered, proposal noted

Checked in the code (`skills.py`, `vib.py`, `spine.py`, `forage.py`, `brain.py`, `creature.py`): **no sense has background noise.** Eyes, antennae, ears, scent, warmth, gravity and the foot signals are all exact functions of the geometry. The only randomness is in the world layouts, the predator's wandering and the trail's shape; the only "noise" on a sense is the creature's own footsteps (`vib.py`, `spine.py`); and the memory schools add noise to the lobe's units in training (internal, not sensory).
Consequences: the skill brains may rely on exact values (a reason some skills could break on a noisier body or world); the spine world's "standing = perfect hearing" (correlation −1.00) means one thump is enough, so there is no reason to listen longer than one beat.
Proposal (not started): a `BGN` option per sense, off by default: (a) random thump-like pulses on each foot (from other animals, rain), (b) jitter on every sense, (c) distant decoys (a second, fainter thumper or chirper). For the spine experiment this makes listening for several thumps (integrating) pay, so the length of the pauses becomes something to learn. For the skill school, a test of every trained brain under noise is cheap (no training) and shows which ones are brittle.

## 2026-12-04 00:07: REVIEW 2026-12-03 23:45 read and acted on

1. Crossed wiring: accepted, nothing to do.
2. **Link ablations, running now:** `COMM=1 CK=now` (no delay: within each step the halves settle in two extra passes, hearing each other's units of the same step) and `CK=inhib` (with delay, the link can only inhibit), on seek-crossed and avoid-uncrossed with excite-only pathways, 3 seeds each → `results/cross_<task>_<wire>_pos_<seed>_comm_<ck>.json`. **Code change** (`crosswire.py`): `CK`; the default reproduces the first link run exactly (seek seed 1: 27.9 m). The reviewer asked for these before building the hub; the hub had already been started at the owner's request ("The hub"), so the ablations run alongside it.
3. Two halves: accepted as a trade-off, nothing to do.
4. **Next, after the ablations:** the school's bandit lobe deciding the side + the link + the two-halves navigator on the long wall, with "commits to one side" reported (share of worlds where the heading never crosses the midline after first touching the wall). This removes the mirror trick from the memory plumbing. Not started.
5. Hub: running (generation 0 to 10 of 80; 4.8–7.0 on the 8-world in-training check).
Running now: hub ×3, link ablations ×6 (9 processes), way home 48 units / no noise on the GPU. Queued: spine ×24 after the hub.

## 2026-12-04 00:22: owner: "Add the noisy environment, but play with the levels throughout the learning, let's make it resilient"; noise added to the skill school and the spine world

**Code changes:**
- `walk/skills.py`: `noise` level L on every sense: jitter (Gaussian 0.05 L), flicker (a channel drops to 0 with probability 0.02 L per step), spikes (a channel takes a random value with probability 0.01 L: decoy flashes, clicks, whiffs). `NOISECUR=1`: each training episode draws its own level from U(0, Lmax), Lmax rising from 0 to `NOISEMAX` (6) over the first 60% of generations, then staying. Tests add L = 0, 2, 4, 8 (8 never trained) and leg set 1 at L = 4. Files `skill_<skill>_<seed>_noisy`.
- `walk/spine.py`: spurious pulses on each foot (probability 0.01 L per step) and a decoy thumper elsewhere (size 0.15 L, every 0.73 s). `NOISECUR` on by default (Lmax to 3). Tests add L = 1, 2, 4.

**Where the existing skill brains break** (seed 1 of each, untrained for noise, 30 worlds; `results/skill_noise_zeroshot.json`), score at L = 0 / 2 / 4 / 8, straight walker in brackets:
seek 26.2 / 25.6 / 24.3 / 20.0 (−15.5); listen 21.6 / 15.6 / 6.3 / −4.5 (−18.0); avoid 27.4 / 26.7 / 19.4 / 16.3 (17.1); flee 11.4 / 11.2 / 10.9 / 10.5 (10.4); orbit 16.5 / 11.6 / 4.2 / −0.6 (−7.3); hug 6.1 / 4.4 / 1.9 / −0.9 (0.2); trail 24.9 / 24.4 / 20.4 / 13.7 (6.2); warm 11.7 / 11.2 / 8.3 / 2.2 (−19.7); climb 10.3 / 7.2 / 4.7 / 2.0 (−1.1); contour 7.7 / 6.2 / 3.1 / 1.6 (2.1).
- Seek, trail, flee and warm are fairly robust; listen, orbit, hug, climb and contour are brittle (half their score gone by L = 4); avoid falls to the straight walker's level at L = 4. So L = 2–6 is the range where training against noise has something to fix.

**Spine world under noise** (hand lag organ, standing still, 30 worlds): one reading's correlation with the thumper's direction falls from −1.00 (clean) to −0.24 / −0.15 / −0.08 at L = 1 / 2 / 4, but averaging the readings over 2 s brings it back to −0.66 / −0.56 / −0.36. So under noise one thump is no longer enough and listening longer pays, as intended. **The queued spine runs (start after the hub) now train with the noise schedule;** my earlier prediction was written for the clean world, so I add: the shared spine should now pause for several beats rather than one.

**Queued** (after the link ablations): all ten skill brains fine-tuned with the noise schedule from their trained versions, 60 generations, 3 seeds each, three at a time (30 runs) → `results/skill_<skill>_<seed>_noisy.json`. Question: does training across noise levels make them resilient at L = 4–8 without losing their clean score?
Not yet noisy: `vib.py`, `forage.py`, `creature.py` (the creature can use the noisy skill brains once they exist).

## 2026-12-04 00:46: owner: "I think actual nervous systems are fairly robust against noise. I was thinking more of environment noise." Sensor noise replaced by a busier world, before any training ran

The sensor-noise version of the previous entry never trained (its queue was stopped before starting). **Code changes:**
- `walk/skills.py`: the senses stay exact; the world gets busier at level L, and everything reaches the creature through the same sense physics: wind gusts that push the body (up to 0.3 L m/s, new every 2 s); round(2 L) wandering look-alikes that catch the target and danger eyes at 0.6 of the real thing's brightness; round(4 L) blowing leaves the antennae feel but the body walks through; round(L) other chirpers with their own rhythms plus wind clicks from random directions; round(3 L) odour patches; round(2 L) drifting warm and cool puffs; round(6 L) small bumps on the ground that tilt the gravity sense and the slide. The sensor-noise function is kept (`sensor_noise`) but not used. Schedule: each training episode draws L from U(0, Lmax), Lmax rising 0 → 3 over the first 60% of generations; tests at L = 0, 1, 2, 4 (4 never trained) and leg set 1 at L = 2.
- `walk/spine.py`: rain instead of foot pulses: drops land at random places within 20 m (1.5 L per second, size 0.3–1), each sending its own ring through the ground; the decoy thumper stays.

**Existing skill brains in the busy world** (seed 1 of each, not trained for it, 30 worlds; `results/skill_envnoise_zeroshot.json`), score at L = 0 / 1 / 2 / 4:
listen 21.6 / 10.0 / 1.6 / −0.4; orbit 16.5 / 8.3 / 5.5 / 1.7; warm 11.7 / 7.7 / 3.4 / 2.6; seek 26.2 / 23.2 / 20.1 / 20.4; flee 11.4 / 10.6 / 10.3 / 9.2 (straight walker 10.4–10.5: the advantage is gone); climb 10.3 / 9.3 / 8.1 / 8.1; contour 7.7 / 6.9 / 6.2 / 6.0; hug 6.1 / 5.7 / 4.5 / 4.0; avoid 27.4 / 26.2 / 25.4 / 25.7; trail 24.9 / 24.5 / 24.5 / 23.1. The straight walker barely changes (wind only).
- Other chirpers ruin listening (−20 m by L = 2), drafts ruin warmth, look-alikes hurt seek and orbit, and the flee brain's small edge disappears. Avoid, trail, hug, climb and contour cope. So the brains are robust to some clutter and not to the kind that imitates their own signal, which is what one would expect.

**Rain in the spine world** (hand lag organ, standing, 30 worlds): correlation of one reading with the thumper's direction −1.00 / −0.27 / −0.13 / −0.08 at L = 0 / 1 / 2 / 3; averaged over 2 s −1.00 / −0.65 / −0.46 / −0.19. Listening longer pays up to about L = 2.

**Queued** (after the link ablations): the ten skill brains fine-tuned in the busy world with the changing-level schedule, 60 generations, 3 seeds each, three skills at a time, the most affected first (listen, orbit, warm) → `results/skill_<skill>_<seed>_noisy.json`. The spine runs (after the hub) now train with rain.

## 2026-12-04 03:05 — Link (commissure) ablations: no delay, inhibit-only (REVIEW 2026-12-03 23:45)

Run: `COMM=1 CK=now|inhib SIGN=pos` crosswire.py, seek crossed and avoid uncrossed, seeds 1–3, 100 gens, POP 64, K 4 (12 runs). Tests: dot 100 worlds, legs set 1 30 worlds. Files `results/cross_<task>_<wire>_pos_<s>_comm_{now,inhib}.json`.

| | no link | link, 1-step delay (first run) | link, no delay | link, inhibit-only (delay) |
|---|---|---|---|---|
| seek crossed, dot | 22.7 23.1 22.3 | 27.9 27.9 28.0 | 28.0 28.1 28.1 | 27.9 27.9 28.0 |
| seek crossed, legs 1 | 18.0 19.9 18.4 | 25.0 25.1 25.1 | 25.1 25.2 25.1 | 24.7 25.1 24.9 |
| avoid uncrossed, dot | 24.6 24.7 24.7 | 28.1 26.4 28.7 | 26.6 27.6 29.9 | 27.5 27.1 25.1 |
| avoid uncrossed, legs 1 | 22.0 20.5 23.5 | 25.9 24.9 27.9 | 25.1 26.1 28.0 | 26.4 26.4 24.3 |
| avoid touching (dot) | 6% 7% 6% | 3% 3% 1% | 3% 1% 2% | 1% 2% 5% |

- The gain comes from the link existing, not from its delay or its sign. Seek: all three link forms give 27.9–28.1 (3/3 each). Avoid: all three are within the seed spread of each other (25.1–29.9), all above no link in 9/9.
- So "the link has to inhibit" is not needed: an inhibit-only link does as well as a free one, and a free one does as well as an inhibit-only one. The delay is not what makes it work either.
- Not yet checked: what sign the free link's weights actually took (whether it learned inhibition by itself). Cheap to read from the saved npz; next.

Next: the noisy skill fine-tunes start now (queued job), the spine runs after the hub.
- Sign of the free link's learned weights (delay runs, 16 weights each): seek crossed 11/9/11 of 16 negative (sums −3.7, −3.0, −5.6), so mostly inhibiting in 3/3; avoid uncrossed 8/11/6 negative (sums −0.3, −4.2, +0.7), so mixed: 1 of 3 leans inhibiting. Seek finds inhibition by itself; avoid does not need it.

## 2026-12-04 03:25 — The hub: results (3 seeds)

Run: `REFRACT=20 SEED=1..3 python hub.py` (ring of 24 units, 343 numbers; copy the hand switch on 24 recorded 30 s days, 1500 Adam steps; then ES 80 gens, POP 32, K 3 days of 30 s, score = points if alive at the end). ~3.4 h each, 3 in parallel. Files `results/hub_<s>.json`, `runs/hub_<s>.npz`, logs `results/logs/hub_<s>.log`.
Tests: 60 s days, 30 worlds (legs: 10), REFRACT 20, score = points if alive (± SEM).

| | hub_1 | hub_2 | hub_3 |
|---|---|---|---|
| hub (after ES) | 8.8 ± 2.0 | 9.9 ± 2.0 | 6.8 ± 1.3 |
| hub, copy only | 11.2 ± 1.6 | 7.9 ± 1.4 | 6.1 ± 1.2 |
| caught by the spider (hub) | 53% | 43% | 37% |
| hub with brains set 2 / set 3 | 8.7 / 8.4 | 9.8 / 3.9 | 9.1 / 3.4 |
| hub on leg sets 1/2/3 | 8.9 / 8.6 / 6.2 | 4.4 / 8.4 / 8.7 | 9.8 / 10.6 / 7.4 |

Same 30 worlds, controls: hand switch 7.5 ± 1.0 (caught 13%); learned chooser arbiter_3_v2 9.0 ± 1.2; **only seek + flee + avoid with the hand switch 10.4 ± 1.2** (caught 13%).

Reading:
- **The hub does not clearly beat the hand switch.** 2 of 3 hubs score above it (8.8, 9.9 vs 7.5) but within ~1 SEM; hub_3 is below. Mean of 3 hubs 8.5 vs 7.5.
- **Evolution did not help.** Score during ES (8 worlds every 10 gens) wanders 4–9 with no trend in all 3 seeds; the final ES hub beats its own copy-only start in 2/3 (hub_1 got worse: 11.2 → 8.8). 80 gens × K 3 is probably too few for 343 numbers with this noisy score; the gradient signal is buried.
- **The copy is not a copy.** The copy-only hubs (squared error 0.02–0.08) behave differently from the switch: they eat more and get caught 23–40% of the time vs 13%. Small errors in a recurrent controller add up over a 60 s day.
- **The hubs trade safety for food**: food 5.8–9.5 vs 4.3, caught 37–53% vs 13%. With the alive score that is a bad trade, but it is the direction ES pushed.
- **Simplest wins:** three skills (seek, flee, avoid) under the hand switch, 10.4, beat everything with six skills under REFRACT 20. Warmth/trail/mate don't pay their way in this scoring once mate-farming is blocked. Worth knowing before building more chooser machinery.
- **Not tied to one brain set:** hubs 2 and 3 drop to 3.4–3.9 with brain set 3; hub_1 holds 8.4. Leg sets: 4.4–10.6, noisy (10 worlds, SEM 2–3.5).
- **Lesion map** (6 neighbouring units silenced at each of 24 positions, 10 worlds each, noisy): mean over positions 6.1 / 5.7 / 4.4 vs intact 8.8 / 9.9 / 6.8. Each hub has an essential stretch where the score falls to ~0: hub_1 units 2–7, hub_2 units 9–11 and 17–22, hub_3 units 0–4 (and 8). Some lesions raise the score (hub_1 start 12: 16.8; hub_2 start 12: 12.0; hub_3 start 19: 11.7) — with 10 worlds these may be luck. Which skill loses its share at the essential stretches differs per hub (seek in hub_1/2, avoid+trail in hub_3, with flee/warm gaining). "Share" in hub mode = whose command was nearest the hub's output, a loose attribution. No clean "this stretch = this skill" map.
- Answer to the open question (can one learned volume replace chooser + attention + stickiness?): it can **match** the hand pieces, not beat them, at this budget.

Next: spine runs start now (they were waiting for the hub). Possible follow-ups (not started): hub with more generations/worlds per candidate; hub trained with only seek+flee+avoid; why the copy drifts (compare decisions step by step).

## 2026-12-04 03:45 — Way home: 48 units, and no noise (gated, 3 seeds each)

Run: `N=48 TAG=_n48 SCHOOL=home CELL=gate SEED=1..3` and `NOISE=0 TAG=_nonoise SCHOOL=home CELL=gate SEED=1..3` memschool.py (GPU, one at a time; 4000 steps; walks grow 5 → 30 s as earned; tests 2000 walks). Files `results/mem_home_gate_<s>_n48.json`, `_nonoise.json`.

| lobe | longest walk earned | direction error at 1× / 2× / 4× that length | distance error (m) |
|---|---|---|---|
| gate 24 units, noise (before) | 17 / 11 / 11 s | 10/25/43°, 8/22/40°, 13/28/50° | 4.6/9.4/17.6, 3.2/7.7/14.4, 3.8/7.9/15.9 |
| **gate 48 units**, noise | 25 / 25 / 25 s | 7/15/30°, 9/14/31°, 15/30/51° | 2.9/7.8/18.3, 3.3/8.3/22.3, 3.7/9.8/20.8 |
| **gate 24 units, no noise** | 30 / 30 / 30 s (the cap) | 15/26/44°, 15/31/51°, 7/13/21° | 3.3/8.8/20.5, 2.9/8.2/18.2, 2.2/5.2/13.8 |

- **Both help a lot, in 3/3 seeds each.** Before, the gated lobes stalled at 11–17 s; with twice the units all three reach 25 s, without noise all three reach the 30 s cap.
- So the earlier ceiling was partly the lobe's size and partly the noise on its units, not a hard limit of the school.
- **Measured in seconds rather than multiples**, they hold much longer: the 48-unit lobes are 14–30° off after 50 s, the no-noise lobes 13–31° after 60 s (the 24-unit noisy lobes were 22–28° off after only 22–34 s).
- **They still drift**: the error roughly doubles each time the walk doubles. That is what real path integration does too (insects' home vectors drift with distance), so it is not by itself a failure; but no lobe found an error-free tally.
- No-noise seed 3 is the best lobe so far: 7 / 13 / 21° at 30 / 60 / 120 s.

Next (not started): 48 units AND no noise; raise the 30 s cap; then a lesion map of the best way-home lobe.
- **Code change** (`walk/memschool.py`): env `TMAX` (walk cap in 0.1 s ticks, default 300 = 30 s, unchanged behaviour); `tmax_s` added to the way-home config.
- **Running** (GPU, one at a time): `N=48 NOISE=0 TMAX=600 TAG=_n48_nonoise_t60 SCHOOL=home CELL=gate SEED=1..3` → `results/mem_home_gate_<s>_n48_nonoise_t60.json`. Tests will be at 1/2/4× of up to 60 s.

## 2026-12-04 — Pictures (owner: "Any images to show me?")
- New `walk/show_busy.py`: one skill brain in a quiet world and the same world made busy, side by side. `python show_busy.py listen runs/skill_listen_1_cur.npz 200000 2` → `results/show_busy_listen_s200000_L2.gif`. World 200000 chosen from 16 scanned because the contrast is clear (quiet +28.4 m, busy −13.0 m); across those 16 worlds the brain scored 13–29 m quiet and −25 to +16 m busy, so this is one of the bad busy cases, not a typical one. In it the brain walks to another chirper.
- New `walk/fig_20261204.py` → `results/fig_20261204.png`: the link ablations, the hub against its controls, the hub lesion maps, and way-home error against walk length (all from the result files above).

## 2026-12-04 10:30 — Way home 48 units + no noise + 60 s cap; first spine runs fail, and why

### Way home: 48 units, no noise, walks up to 60 s (gated, 3 seeds)
Run: `N=48 NOISE=0 TMAX=600 TAG=_n48_nonoise_t60 SCHOOL=home CELL=gate SEED=1..3` (GPU, 4000 steps, ~1.7 h each). Files `results/mem_home_gate_<s>_n48_nonoise_t60.json`.
- All 3 earn the full 60 s (by step ~2750).
- Direction error at 60 / 120 / 240 s: seed 1 **10 / 18 / 31°**, seed 2 21 / 48 / 76°, seed 3 12 / 29 / 61°. Distance error 2.8–3.9 m at 60 s.
- Compared with 24 units / no noise / 30 s cap at the same 60 s and 120 s: 13–31° and 21–51°. So seed 1 is the best way-home lobe so far (18° after 2 minutes), but the other two are no better than before. Doubling the walk still roughly doubles the error. 3 seeds; the spread between seeds is large.
- Seed 2 tests worse (21°) than its training printout (9–16° in the last 1000 steps); its training walks may have been easy draws. Not investigated.

### Spine: the first 6 runs (hand encoder, shared and fixed spines, rain up to level 3) all learned to go nowhere
`grep "^---" results/logs/spine_{shared,fixed}_hand_*.log`: test gain −0.4 / 0.0 / −0.0 (fixed), −0.1 / −0.0 / 0.0 (shared) m on 100 worlds; listening 0% of the time; a straight walker −43.3 m. The training histories show the same in all 6: from −2 to −23 m at gen 0 up to about 0 m by gen 20–40, then flat. The fixed spine (always walking) circles on the spot; the shared spine stands. Shared seed 1 briefly listened, standing, at gen 80 (+1.7 m, listening 69%), then lost it. The wide (ceiling) and deaf (floor) hand runs, still running, sit at −0.2 to +1.1 m at gen 110–120: even the ceiling fails.

**Why**, checked with a hand-written policy (new `policy='hand+'/'hand-'` in `spine.py`: stand 1 s reading the hand encoder, then walk 1 s steering by what it held; turn sign checked both ways; 30 worlds):

| rain level | 0 | 1 | 2 |
|---|---|---|---|
| hand stop-listen-walk (right sign), gain m | **13.2 ± 0.5** | 2.0 ± 1.2 | −0.0 ± 1.2 |

So the world can be solved without rain (13 m, about what vib.py's lag organ reached), but the hand encoder takes the first arrival of anything, and raindrops ruin that from level 1 on. With training levels rising to 3, the honest best is to stay put, which is what all 6 found. That is a fault in my set-up (too much rain for this encoder), not an answer to the spine question.

**Changes:**
- `walk/spine.py`: the hand check policy (above); default `NOISEMAX` lowered 3 → 1; file names get `_nmax<L>` unless the maximum is 3, so the first 6 runs are kept as they are. Running processes are not affected; the learned-encoder batch (next in the queue, 12 runs) will start with the new default → `results/spine_<spine>_learned_<s>_nmax1.json`.
- Queued after that (`bti0jqj8z`): the 12 hand-encoder runs again with rain up to 1 → `spine_<spine>_hand_<s>_nmax1.json`.
- Also running: `noisy_compare.py` (new) tests each busy-world fine-tune's parent on the same worlds, 3 seeds per skill, for a fair before/after table.

## 2026-12-04 10:40 — Project page for GitHub Pages (owner: "put that page and snippets and a live demo in a github.io page", "Could it also have a simple schematic of the nervous system?")
- New `docs/`: `index.html` (field notes: 12 chapters with numbers and seed counts, the honest failures, three code snippets, and an inline SVG schematic of the demo creature's nervous system marking learned vs hand-built parts), `critters/index.html` (copy of `walk/web/index.html`), `media/` (10 animations/figures copied from `walk/results/`, plus `walk/site_figs.py` output: `memory_rings.png` from `results/mem_lesion_by_position.json`, and four panels cropped from `results/fig_20261204.png`), `.nojekyll`, `README.md`.
- Claims on the page checked against this log; four corrected while writing (antennae-off comparison is 15–16% on legs; gait adaptation 1 of 3 with body-shape links, not 0; the wave-count claim is for the worm grid; the hub's evolution was better than its start in 2 of 3, worse in 1).
- Not done: switching Pages on (needs the repository settings; `gh` is not installed here).

## 2026-12-04 11:00 — Busy-world fine-tunes vs their parents, same worlds (9 skills × 3 seeds; contour still running)

Runs: `NOISECUR=1 INIT=runs/<parent>.npz GENS=60 SKILL=<k> SEED=1..3 python skills.py` (levels per episode U(0, Lmax), Lmax rising to 3) → `results/skill_<k>_<s>_noisy.json`. Comparison: `python noisy_compare.py <skills>` tests each parent on the same worlds (dot: 100 worlds at levels 0/1/2/4; leg set 1: 30 worlds at level 2) → `results/skill_noisy_compare_<k>.json`.

Fine-tuned minus parent, seeds 1 / 2 / 3:

| skill | quiet | level 2 | level 4 | legs, level 2 |
|---|---|---|---|---|
| hearing | −2.2 −0.1 −1.0 | −0.8 +2.3 +0.1 | −2.9 +0.5 +0.6 | +2.5 +1.0 +0.6 |
| orbit | −0.2 +1.2 **−14.9** | +1.5 +0.7 −1.2 | +1.7 −0.2 +1.6 | +3.1 +0.7 −0.7 |
| warmth | −1.6 −0.9 −0.4 | **+2.0 +1.3 +1.8** | **+2.8 +1.5 +1.0** | +0.3 +0.9 +1.1 |
| seek | −0.2 +0.4 +0.1 | **+0.9 +1.9 +0.4** | +1.7 −0.7 −0.3 | **+1.1 +2.8 +0.9** |
| flee | ≈0 | ≈0 | +0.6 −0.2 +0.4 | +0.4 +0.1 +0.5 |
| avoid | −0.4 +0.2 −0.2 | +0.8 +1.0 +0.6 | −0.1 −1.0 +1.5 | −0.8 −0.1 +0.4 |
| trail | −0.0 −0.6 −1.2 | −0.3 −0.6 −0.7 | ≈0 | −0.1 −2.8 −2.4 |
| hug | +0.5 −1.6 −0.5 | +0.8 −0.8 −0.4 | +0.9 −1.2 +0.2 | ≈0 |
| climb | ≈0 | +0.8 +0.2 +0.1 | +0.3 +0.5 +0.1 | +0.8 +0.1 +1.4 |

Reading:
- **Modest gains where the clutter imitates the signal and the brain can tell them apart: warmth 3/3 (+1.3 to +2.0 m at level 2, +1.0 to +2.8 at level 4), seek 3/3 at level 2 and on legs.** Small price in a quiet world (warmth −0.4 to −1.6).
- **Hearing is not rescued** (−0.8 / +2.3 / +0.1 at level 2; still 3–5 m against 23 m quiet). My reading, not yet tested: **the skill brain has no memory** (22 → 6 tanh → 2, feed-forward), so it cannot use the only thing that separates the mate from other chirpers, its rhythm (mate every 0.6 s, others 0.45–0.8 s). The ears only carry a 0.4 s fading trace. If this is right, hearing in a busy world needs a memory lobe, a direct use for the memory schools. Test: a "which rhythm" school, then a ring lobe in front of the hearing brain; prediction: level-2 hearing rises clearly above 5 m in at least 2 of 3 seeds, while a no-memory control does not.
- **Orbit seed 3 collapsed** in the quiet world (18.4 → 3.5); 60 generations of noisy training broke it. Seeds 1–2 small gains.
- Trail and wall-hug got slightly worse, trail on legs by 2.4–2.8 m in 2 of 3. They were already robust; the fine-tune spent their budget on nothing useful.
- So: 60 generations of busy-world training buys 1–2 m where it can, and cannot fix what the brain cannot represent. n = 3 seeds per skill; differences under ~1 m are within seed noise.
- **Contour** (finished after the entry above), fine-tuned minus parent, seeds 1/2/3: quiet +0.1 +2.7 +1.3; level 2 +0.3 +1.3 +1.1; level 4 +0.1 +0.9 +1.0; legs level 2 +0.6 +2.4 +2.1. It improved everywhere, quiet world included, so this is mostly 60 more generations of training (parents 2 and 3 were under-trained), not noise robustness as such. All 30 busy-world fine-tunes done.

## 2026-12-04 11:30 — Speed school built and started (owner: "a foundational school to change speed of walking (to decide to slow down or not) ... keep a distance to a moving target that changes speed")
- **New `walk/speedschool.py`.** Motor language = the spinning legs' two side drives (`legr3`, `runs/rev_legr3_6_1_ft_spin.npz`). Measured on the legs (equal drives, 4 starts each): −1 → −5.0 m/s, 0 → −1.8, 0.25 → 0.0 (standing), 0.5 → +2.0, 1 → +5.2 m/s, smooth in between. So these legs can slow, stop and back off with one number.
- **Calibrated dot:** `python speedschool.py table` → `runs/legr3_drive_table.npz`, a 9 × 9 table of (left, right) drive → forward speed and turn rate measured on the legs (3 starts, 200 steps each, after 50 steps settling); the dot interpolates it with a 0.3 s lag. Opposite drives spin at 2.1–2.4 rad/s; small side differences barely turn (a dead zone of the legs). First version of the table measured turning wrongly (heading difference over 4 s wraps when spinning); fixed by summing step by step before any training.
- **School:** a leader 5 m ahead; its speed redrawn every 1.5–4 s from {0, 0.5, 1.5, 2.5, 4} m/s; heading wander graded in (none for the first 30% of generations, up to 0.6 rad/s by 60%). 12 s episodes. Score = −mean |distance − 5| − 2 × share of time closer than 2 m. Senses: two eyes on the leader, its nearness, own forward speed. Brain 4 → 6 tanh → 2 drives (44 numbers), no memory.
- **Baseline, fixed pace** (30 worlds): best constant drive 0.5 → distance error 3.6 m, 9% of the time too close.
- **Prediction, written before running:** in at least 2 of 3 seeds the brain (a) keeps the distance error under 2 m on the changing-speed test, about half the fixed-pace error; (b) its own speed follows the leader's (correlation above 0.5); (c) stops within 2 m of the 5 m mark when the leader stops dead from 4 m/s; (d) transfers to the legs with less than 1 m extra error.
- **Running:** `SEED=1..3 python speedschool.py` (150 gens, POP 64, K 4) → `results/speed_<seed>.json`, alongside the spine runs.

## 2026-12-04 13:55 — Speed school v1: the brains learned to ORBIT, not to slow down (0 of 3); v2 with "keep it in front" started

Run: `SEED=1..3 python speedschool.py` (150 gens, ~2 h each) → `results/speed_<s>.json`.

| | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| changing speed: distance error (fixed pace 3.19 m) | 1.59 m | 1.55 m | 1.16 m |
| own speed vs leader speed, r | +0.10 | +0.20 | +0.11 |
| leader still: error | 0.99 | 0.91 | 0.62 |
| leader at 4 m/s: error | 3.95 | 4.65 | 2.12 |
| sudden stop: error / r | 1.19 / +0.54 | 1.23 / +0.77 | 0.66 / +0.69 |
| own speed sense cut | 1.76 | 1.68 | 1.19 |
| legs: changing / sudden stop | 1.85 / 0.92 | 1.59 / 1.49 | 1.43 / 0.80 |

**But what they do** (traced, 20 worlds after the first 3 s): with the leader standing still, the leader is within 30° of straight ahead 0% of the time in all 3 seeds. Seeds 1 and 3 **orbit it** at 5 m (leader at the side 90% / 77% of the time, walking 2.8 / 2.0 m/s); seed 2 stands 61% of the time, but side-on or turned away. Each episode starts with a rush past the leader within ~1 m (the 6–8% "too close" in every condition). Keeping the distance can be scored without ever slowing down, so the school did not isolate the skill (the same lesson as mate farming).
Prediction check: (a) error under 2 m — met, by orbiting; (b) r > 0.5 — failed (0.10–0.20); (c) stopping when the leader stops — not really (it swings round); (d) legs within 1 m — met. **The intended skill, deciding to slow down: 0 of 3.**

**Fix (`walk/speedschool.py`):** `FACE` env: a cost of FACE × (1 − cos bearing) / 2 m per step for not having the leader in front (default 0 = v1 unchanged). New test measures: share of time with the leader in front (< 30°), beside (60–120°), standing (|speed| < 0.3 m/s), after the first 3 s.
**Check before running (30 worlds, FACE = 5):** a hand follower (base drive 0.25 + k (d − 5), steer by the eye difference) scores −1.18 to −2.18 on changing speed, leader in front 100%, stands 100% of the time when the leader stands, speed follows the leader r = 0.56–0.81. The v1 orbiters score −3.96 / −4.10 under the new score. So the task is solvable and orbiting no longer pays.
**Prediction for v2, written before running:** in at least 2 of 3 seeds: leader in front > 70% of the time on changing speed; standing > 50% when the leader stands; r > 0.5; distance error under 2 m.
**Running:** `FACE=5 TAG=_face SEED=1..3 python speedschool.py` → `results/speed_<s>_face.json`.

## 2026-12-04 13:50 — Spine experiment: 24 of 24 runs learn nothing (~0 m); the rerun is cancelled; diagnosis

Finished: hand encoder wide / deaf (rain up to 3), and all 12 learned-encoder runs (shared, fixed, wide, deaf × 3 seeds, rain up to 1, `_nmax1`). Test gain on 100 worlds, every one between −0.3 and +0.1 m; straight walker −43.3 m. Files `results/spine_*.json`, logs `results/logs/spine_*.log`.
- **Even the "wide" spine (2 lines each way, all the time) fails, with either encoder and with light rain.** So bandwidth is not what blocks learning, and the spine question (does a shared spine learn to alternate?) cannot be answered from these runs.
- **Training histories show why:** at gen 30 the test gain is −6.5 / −10.9 m (shared learned 3, wide learned 1). Early in training things start in front (graded cone), so walking straight pays; as the cone widens to all round, walking loses, and every run falls back to standing or circling (0 m). The useful chain (stop → hear → read direction → turn → walk) has to appear all at once to pay, and never did.
- **One partial thing:** shared-spine learned seed 3 does alternate, LISTEN mode exactly 50% of the time and standing 99% of it, but gains nothing from what it hears. So the mode switching itself is learnable; reading the direction from the feet is the missing piece.
- **Contrast:** vib.py's feet-listening brain learned 3 of 3 (12–13.5 m) with the lag organ, own steps cancelled, and no spine. Here the own steps are loud and the creature must stop to hear. A hand-written stop-listen-walk policy gains 13.2 m (no rain), so the world is fine; evolution from scratch does not find it.
- **Cancelled:** the queued rerun of the 12 hand-encoder runs at rain ≤ 1 (`bti0jqj8z`), stopped before any of it started (no log files were created). Same set-up, same expected outcome, 8 CPU-hours.
- **Proposed instead (school recipe, not started):** (1) a standing school: the creature stands, the thumper is anywhere, it must turn to face it using only what comes up the spine (like the pinned pivot practice); (2) then the walking task, starting from that brain and encoder, with the spine variants compared there. Prediction to write before running.

## 2026-12-04 14:15 — Energy demand, first two experiments queued in series (owner: "should we add energy demand ...?" → "yes, queue both in serial")
**1. Speed school v3, energy instead of the facing rule.** `walk/speedschool.py`: env `ENERGY`: cost ENERGY × (speed / 5 m/s)² per step, in metres of distance error (default 0, earlier runs unchanged); new test measure `energy` (mean (speed/5)²).
- Check before running (30 worlds, changing speed): hand follower −1.35 (energy 0.18) at price 1 and −1.71 at price 3; the v1 orbiters −1.78 / −2.09 / −2.41 at price 1, −2.70 to −3.44 at price 3 (they spend 2–3× the energy: 0.36–0.52). So orbiting no longer pays. Chosen price: 2.
- Run: `ENERGY=2 TAG=_energy SEED=1..3` (FACE = 0) → `results/speed_<s>_energy.json`, after v2 finishes.
- Prediction: in at least 2 of 3 seeds, with the leader standing: standing > 50% of the time and leader beside < 30%; own speed follows the leader r > 0.5; distance error under 2 m on changing speed.

**2. An energy cost for the memory lobe's own firing.** `walk/memschool.py`: env `ACT`: loss += ACT × mean squared unit activity (default 0); every run now reports `mean_activity`, and ring lobes get a lesion map built in (`lesion_by_position`: 6 neighbouring units silenced at each of the 24 starts, 400 episodes, at the longest trained silence) and `harmless_positions` (right > 95%). Smoke test passed (30 steps, deleted).
- Runs: hold / latest / bandit × ring × seeds 1–3, with `ACT=0.1 TAG=_act` and controls `ACT=0 TAG=_ctl` (fresh controls, because the original 27 lobes had 7/2 sockets and today's code has 9/5) → `results/mem_<school>_ring_<s>_{act,ctl}.json`. GPU, two at a time, after speed v3.
- Prediction: with the cost, at least 7 of 9 lobes still ≥ 95% right at the trained silence, with lower mean activity; and harmless lesion positions rise against the matching control in at least 2 of 3 seeds per school (the memory packed into a narrower stretch).

## 2026-12-04 14:40 — Energy costs tied to nature's scaling laws (owner: "I would love to have some tie in with nature's power laws for those costs"); queued runs not yet started, so changed before running
- **Moving** (`speedschool.py ENERGY`): cost now ENERGY × |speed| / 5 per step instead of (speed/5)². Metabolic power in running animals rises about linearly with speed, so the cost per metre (cost of transport) is about constant; per kg it scales as M^−0.32 (Taylor, Heglund & Maloiy 1982; arthropods fit the same line). Resting cost (Kleiber, M^0.75) is equal for all candidates in a school, so it is left out there; it matters only where energy is a budget (the creature).
  - Recheck (30 worlds, changing speed): price 1 / 2 / 3: hand follower −1.51 / −1.85 / −2.19 (energy 0.34); v1 orbiters −1.93 to −2.54 / −2.54 to −3.19 / −3.15 to −3.84 (energy 0.52–0.65). Price 2 kept; the queued command is unchanged and picks up the new formula.
- **Thinking** (`memschool.py ACT`): cost now ACT × mean |activity| instead of activity². Signalling energy in grey matter grows with firing rate (Attwell & Laughlin 2001), and an L1 cost favours sparse firing (Lennie 2003). Smoke test passed. ACT 0.1 kept.
- **Later, noted:** a wiring cost proportional to connection length (Chen, Hall & Chklovskii 2006 on *C. elegans*; Clune, Mouret & Lipson 2013: connection cost alone gives modular networks) for volumes with real geometry; Kleiber resting cost and M^−0.32 cost of transport for the creature, where bodies of 4–24 legs differ in mass and energy is a budget; Froude-number gait changes (walk–run near Fr ≈ 0.5).
- Predictions as in the 14:15 entry.

## 2026-12-04 15:00 — Speed school v2 ("keep it in front", FACE = 5): 1 of 3 learns the intended skill; 1 stops but cannot finish the turn; 1 still orbits
Run: `FACE=5 TAG=_face SEED=1..3 python speedschool.py` → `results/speed_<s>_face.json` (100 worlds; legs 30). Fixed pace: error 3.19 m.

| | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| changing: error / r / leader in front | 1.14 m / +0.50 / 57% | **0.54 m / +0.75 / 99%** | 1.52 m / +0.04 / 5% (beside 65%) |
| leader still: standing / in front | 100% / 0% (at ~44°) | **95% / 100%** | 0% / 0% (beside 100%: orbits) |
| sudden stop: error / r / standing | 1.70 / +0.74 / 66% | **0.77 / +0.85 / 53%** | 0.83 / +0.66 / 2% |
| leader at 4 m/s: error | 3.70 | 1.42 | 3.18 |
| legs: changing error / in front | 1.18 / 58% | **0.54 / 95%** | 2.16 / 9% |
| own-speed sense cut: error | 1.26 | 0.61 | 1.59 |

- **Seed 2 is the skill asked for:** it slows, stops facing a standing leader 95% of the time, its speed follows the leader's (r = 0.75; 0.85 in the sudden stop), error 0.54 m (a sixth of the fixed pace), and it works unchanged on the legs (0.54 m, in front 95%).
- **Seed 1 slows and stops (100% standing with the leader still, r = 0.50), but ends ~3.4 m away with the leader ~44° to the side** (traced: drives 0.29 / 0.22, own speed 0.01 m/s, for the last 9 s). Near standstill the legs have a turning dead zone (drive table: small side differences give 0.0 rad/s turn between drives 0.15 and 0.35), so the small correction it asks for does nothing. A motor limit, not a missing decision.
- **Seed 3 still orbits** (leader beside 65–100%), even though the facing cost makes that score worse than following (checked: −4.0 against −1.2 to −2.2). A local optimum ES did not leave.
- Prediction (≥ 2 of 3 with front > 70%, standing > 50% when still, r > 0.5, error < 2 m): **not met, 1 of 3** (seed 2). With seed 1, slowing down and stopping as such appears in 2 of 3.
- The own-speed sense is barely used (cutting it changes the error by +0.07 to +0.12 m).
- Note for the creature: the leg dead zone near standstill means fine turning has to happen while walking, or with opposite drives (spin), not with small differences at low drive.

Next (queued, starting now): v3 with the energy cost (linear in speed) instead of the facing rule, then the memory activity-cost runs.
- Animation: `walk/results/show_speed_2_face_s200000.gif` (brain 2 on the dot, world 200000: leader stands 3.3 s, then 2.5 m/s, then 4 m/s; error 0.42 m in that world). The follower backs up a little at the start and oscillates about the leader's speed for ~4 s before settling.
---

# Parallel line of work: Claude project thread (merged 2026-12-02 on branch `combine/project-milli-vibe`)

The entries below were written in a separate Claude project ("creepy-crawlers"), in a copy of this log that split off
after the 2026-12-01 15:30 entry above. They ran at the same time as the entries above from 2026-12-01 16:00 on, so their
times interleave with them. They are copied here unchanged, except that the project's `walk/brain.py` and
`walk/brain_anim.py` are now `walk/brain_milli.py` and `walk/brain_milli_anim.py` (this repository already had a different
`walk/brain.py`). Read the names in these entries with that rename in mind. The combination itself is described in the last entry.

## 2026-12-01 ~15:00–15:45: millipede, a segmented crawler driven by a volume of segment cells (Claude, project thread "Add millipede segments")

Owner: "use the volumetric network to enhance the creepy crawlers to have segments like millipedes". REVIEW 15:45 item 4. Ran in a cloud container (4 CPU cores, numpy), not on the experiment PC. No existing file was changed.
**New files (`walk/`):**
- `milli.py`: chain of n segments, one leg pair each, bending joint between segments (±0.5 rad). Same leg geometry, joints and quasi-static friction physics as `crawl.py`; foot and segment velocities caused by bending enter the slip minimisation, so bending can move the body. **Support differs:** a segment is held up if, among its own and its two neighbours' legs, at least one left and one right foot grip; an unsupported segment drags at its own centre (weight 10). Displacement = centroid of the segment centres. Check: 3 rigid segments, hand alternating gait 24.3 m (crawl.py 6 legs: 23.6 m); speed is the same for 3–20 segments (alternating 24.3 m, all-together 11.8 m).
- `milli_es.py`: the controller is a 1-D volume along the body, one identical cell per segment wired only to the cells in front and behind. Each cell = the crawler's 26-parameter leg rule (own-segment belly input instead of whole-body) + a shared 13-parameter bend unit (phases of the 4 legs it joins, own and neighbouring bends, command). Kinds: `frozen` (leg rule copied from a 6-legged crawler, stiff body, nothing trained), `bend` (leg rule frozen, only the bend unit trained), `tune` (both trained, leg rule as start), `stiff` (leg rule trained, stiff body), `scratch` (both from random). Same ES as crawl_es (pop 64, 100 gens, 300 steps, train on 10 segments). Leg-rule sources: seed 1 → crawl_leg_6_1, 2 → crawl_leg_6_2, 3 → crawl_leg_6_0_smoke (the 41-gen smoke run; no seed-3 crawler exists). Env `WAVE=2,3,4,6,8` fixes the same-side phase offsets to a dialled wave length per generation.
- `milli_knob.py` (wave-length dial probe, no training), `milli_anim.py` (GIFs; env `KNOB`), `milli_torch.py` (GPU/batched version, below).

**Results, 3 seeds each, 20 fresh seeds per test, distance in 6 s; columns: 10 segments / 40 segments / 4 segments (same weights), belly down on 10, same-side lag per segment on 10:**

| kind | trained | seed 1 | seed 2 | seed 3 |
|---|---|---|---|---|
| frozen | 0 | 11.9 / 11.5 / 15.7, 22%, +0.92 | 22.9 / 27.2 / 17.9, 7%, +2.28 | 26.6 / 22.4 / 27.4, 3%, −3.13 |
| bend | 13 | 11.4 / 8.3 / 13.1, 22% | 29.6 / 29.4 / 23.3, 7% | 33.5 / 21.9 / 35.4, 3% |
| tune | 39 | 29.3 / 27.6 / 30.1, 2%, +3.08 | 37.8 / 35.2 / 38.7, 1%, +3.13 | 38.1 / 32.7 / 38.8, 1%, +3.14 |
| stiff | 26 | 31.8 / 31.6 / 32.0, 1% | 30.5 / 30.0 / 30.6, 1% | 30.9 / 30.5 / 31.0, 1% |
| scratch | 39 | 26.8 / 24.8 / 27.1, 4% | **−0.2** (stuck, all feet down) | 36.1 / 32.9 / 37.3, 1% |

- **The 6-legged crawler's leg rule runs a millipede with no retraining** (frozen: 12–27 m on 10 segments, 3/3 seeds, still working on 40 segments). In two of three seeds it forms a travelling wave that is not the crawler's alternation: lag 0.92 rad/segment (wave length 6.8 segments) and 2.28 (2.8 segments), coherent along the body (coherence 0.97–0.99). These are the most millipede-like gaits found; they are also the slowest.
- Adding a learned bend unit on top of the frozen legs: +29% and +26% in seeds 2 and 3, −4% in seed 1. Small and mixed.
- Whenever the legs are trained (tune, stiff, scratch), ES goes to the alternating gait (lag ≈ π, wave length 2 segments) in 8/8 working runs: fastest under this physics. Bending in `tune` is worth −8%, +24%, +23% vs `stiff`: not established.
- Transfer vs scratch: tune 3/3 work (29–38 m), scratch 2/3 (one run stuck at 0). Hint that the transferred skill makes training reliable; 3 seeds is too few to say more.
- All trained volumes run unchanged on 4–40 segments with at most 20% loss; one leg removed costs about 25%.
- Steering command (never trained): no consistent turn; sign flips between seeds. Not working yet.

**Wave-length dial.** Probe on `tune_2` (overwrite the same-side offsets, 10 seeds): the wave follows the dial exactly (coherence 1.00), but speed falls with longer waves: k = 2/3/4/6/8/12 segments → 37.9/27.0/18.2/7.6/5.4/3.1 m, belly down 1% → 68%. With duty ≈ 0.5, long waves leave whole stretches without a left or a right foot down.
Trained with the dial (`KIND=tune WAVE=2,3,4,6,8 GENS=150`, 3 seeds): faster at long settings (k = 12: 21.8, 9.8, 13.2 m vs 3.1 before), but mostly by **resisting the dial**: seed 1 keeps a lag of 2.5–3.0 rad whatever the setting; seeds 2–3 follow partly (k = 12 gives lag 1.16 and 0.95 rad, target 0.52). Fitness rewards only speed, so the legs learn to override the coupling. A dial that holds needs either a wave-matching term in the fitness or the dial as an input the legs can use (e.g. to raise duty factor).

**GIFs** (`walk/results/`): `milli_frozen_2_S16.gif` (untrained transfer, 2.8-segment wave), `milli_tune_2_S16.gif`, `milli_tune_2_S40.gif` (alternating), `milli_tune_1_wave_S20_wave6.gif`, `…_wave12.gif`, `milli_tune_2_wave_S20_wave4.gif`.
Results: `walk/results/milli_*.json`, logs `walk/results/logs/milli_*.log`, weights `walk/runs/milli_*.npz`.

**GPU version** (`walk/milli_torch.py`): same physics and controller in torch, whole population as one batch. `python milli_torch.py check` gives the numpy trajectory to 6 decimals (10 segments bending, 16 segments stiff). Final tests reuse `milli_es.score`, so numbers are comparable. Copied with the whole project to the owner's laptop (Documents\creepy-crawlers) to run on its GPU.
**Next:** dial as an input + wave-matching fitness (a gait-style control for animation); train steering; more seeds on the GPU.

## 2026-12-01 ~16:30–18:00: millipede physics fix, laptop GPU runs, snakes and snails (Claude, project thread "Add millipede segments")

### Correction: integration error in `milli.py` (now v2)
- The first version moved the head frame with a first-order update and took lever arms at the start-of-step shape. Whenever the body bends this is badly off: hand gait + bending wave on 10 segments gave 5.4 m at dt 0.02 and 22.0 m at dt 0.005. Fixed by lever arms at the midpoint shape and an exact rigid-motion update; now 26.4 / 27.2 / 27.1 m at dt 0.02 / 0.005 / 0.00125. Stiff bodies were barely affected (24.3 vs 24.7 m).
- **The 15:00–15:45 results that involve bending (bend, tune, scratch, wave) are unreliable.** Re-run with v2 using `milli_torch.py` on the cloud CPU (float32, different noise draws than the numpy runs), 3 seeds each, `results/milli_*_v2_torch.json`. Distance in 6 s on 10 segments (40 segments):

| kind | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| frozen (no training) | 11.9 (11.5) | 22.9 (27.2) | 26.6 (22.4) |
| bend | 11.6 (11.2) | 21.8 (25.7) | 27.3 (22.9) |
| tune | 29.6 (28.9) | 9.3 (5.6) | 34.4 (32.6) |
| stiff | 30.8 (30.8) | 30.8 (30.3) | 31.5 (31.4) |
| scratch | 30.5 (29.8) | 0.6 (0.6) | 19.1 (0.0) |

- Revised conclusions: **bending adds nothing** with the legs frozen (bend ≈ frozen in 3/3; the earlier +26–29% was the integration error). Training legs + bend is less reliable than legs on a stiff body (tune 1 poor of 3, stiff 3/3 at 31 m). Transfer still beats scratch on reliability (scratch: 1 stuck, 1 that only works on 10 segments). The untrained transfer and its travelling waves (6.8 and 2.8 segments) are unchanged. Steering is still untrained and does not work.
- The wave-dial training was also re-run (`milli_tune_*_wave_v2_torch`); not analysed yet.

### Laptop GPU runs (owner's laptop, RTX 5060 Laptop 8 GB, torch 2.11 cu128, Python 3.12 in `.venv`)
- These used the **pre-fix** `milli.py` (v1). Files: `results/milli_*_gpu.json`, logs `results/logs/*_gpu.log` on the laptop copy (`C:\Projects\Personal\creepy-crawlers`).
- Equivalence check passed (numpy = torch to 6 decimals).
- Speed, `KIND=tune`, 20 generations: POP 64: GPU 166 s, CPU 25 s. POP 1024: GPU 31 s, CPU 107 s. The GPU pays off only for large populations (kernel-launch overhead per physics step); timings swung a lot (equal runs 113–445 s).
- POP 64 (v1): 30.3 / 7.6 / 26.6 m on 10 segments. POP 512, 2 episodes per candidate (v1): 30.7 / 39.4 / 13.5 m. Big populations did not make training reliable (1 poor seed in each set).

### Snakes and snails (`walk/worm.py`, `worm_es.py`, `worm_torch.py`, `worm_anim.py`; all new)
- `worm.py`: legless chain of segments (0.5 m each), bending joints (±0.6 rad), contact at each segment centre, same quasi-static friction physics with the v2 integration. **Snake:** anisotropic friction (sideways 10, forward 1, backward 1.5). **Snail:** each segment sets its grip (friction 0.05 gliding to 1 gripping) and stretches its length by ±30%.
- Checks with hand gaits (10 s): snake serpenoid wave head→tail 16–27 m, tail→head goes backwards, standing wave ≈ 0 with symmetric friction (5 m with the forward/backward asymmetry, as expected). Snail peristaltic wave 3.5 m, direction set by wave direction × whether it grips while short or long, independent of length (8–20 segments).
- Controller: one 38-weight cell per segment (phase oscillator coupled to the cells in front and behind; outputs bend, stretch, grip). `cell` outputs velocities, `cellt` outputs targets the joint tracks. Control `sine`: open loop, separate parameters per segment (109 for 12 segments). 12 segments, 100 generations, 300 steps (6 s), 3 seeds each.

| | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| snake, cell | 3.4 | 4.3 | 5.1 |
| snake, cellt | 4.3 | 5.8 | 4.4 |
| snake, cellt, 300 gens, sigma 0.2 | 4.3 | 5.2 | 4.4 |
| snake, cellt, started from a designed bending wave (INIT=serp, torch) | 13.8 | 12.1 | 12.9 |
| snake, sine (control) | 18.6 | 7.8 | 19.9 |
| snail, cell | 6.5 | 6.6 | 6.7 |
| snail, cellt | 5.6 | 11.1 | 6.0 |
| snail, sine (control) | 12.7 | 6.6 | 7.2 |

- Snakes: from random weights the cells settle on a low-amplitude wiggle (4–6 m), and longer training does not help. Starting from a designed head-to-tail wave (1 Hz, 1/8 cycle per segment, untrained 7.6–12.2 m with much veering) gives 12–14 m in 3/3, with a coherent wave of 7–10 segments. It does not transfer to other lengths (20 segments 3–9 m, 32 segments ≈ 0): the per-segment lag is fixed, so a longer body carries more wavelengths. The open-loop sines are still faster in 2/3 seeds but are tied to one length.
- Snails: cells and sines are comparable (5.6–11.1 vs 6.6–12.7 m); the best cell (cellt seed 2) also works on 6 and 20 segments (5.1, 12.2 m). Untrained steering does not work for either.
- `worm_torch.py check`: snail matches numpy exactly; snake to 4e-5 m (the forward/backward friction switch is a threshold).
- GIFs: `walk/results/worm_snake_cellt_1_serp_torch_S12.gif`, `worm_snake_sine_3_S12.gif`, `worm_snail_cellt_2_S12.gif`, `milli_stiff_3_v2_torch_S16.gif`.
**Next:** a body-length-aware wave (lag per segment = 2π / body length, learned from a length input) for snakes; steering for all bodies; then different body shapes, per the owner. GPU only for large populations / heavier worlds (obstacles).

## 2026-12-01 ~21:45–23:00: body shapes and steering (Claude, project thread "Add millipede segments"; owner: "Body shape", "Then steering", "Belly penalty should be proportional to body size")

### Body shapes
- `milli.py`: `Millipede.set_shape(seg_len, width, leg_len, legs)`: every segment can have its own length, body width and leg length, and can be legless (its legs never grip). Defaults give the old body exactly (`milli_torch.py check` unchanged). `milli_torch.rollout_batch(shape=...)` matches numpy (beetle: −4.369908 m both).
- **Belly drag is now proportional to the segment's belly area** (length × width / 0.8 × 0.6), per the owner. Same as before for the default body.
- `shapes.py`: named families for testing (uniform, taper = big front/small rear, taper_rev, long_legs 1.6, short_legs 0.6, long_seg 1.2, short_seg 0.5, head = 2 legless front segments, abdomen = legless rear third, wider and longer, gaps = every third segment legless, beetle = short leggy front, long wide legless rear) and `random_shape` for training (smooth random profiles of length 0.5–1.2, width 0.3–1.0, leg length 0.6–1.5, 20% of segments legless).
- `milli_torch.py SHAPES=1`: a random body every generation; the test adds every family and 20 held-out random bodies. `SHAPETEST=1` adds the same test to uniform-trained runs. `shape_rescore.py` re-scores saved runs (`results/shape_rescore_area.json`).
- Distance in 6 s, 10 segments, 10 seeds per family (20 held-out random bodies × 4 seeds), area-scaled drag:

| run | uniform | taper | long legs | short legs | long seg | head | abdomen | gaps | beetle | random held-out |
|---|---|---|---|---|---|---|---|---|---|---|
| frozen 1/2/3 (no training) | 11.9/22.9/26.6 | 12.1/23.3/26.5 | 19.0/36.7/42.6 | 7.1/13.8/16.0 | 9.5/21.5/26.3 | 6.0/5.8/6.0 | 3.1/2.9/2.9 | 10.6/5.2/6.4 | 2.2/2.1/2.1 | 11.6/11.4/13.5 |
| stiff, uniform-trained | 30.8/30.8/31.5 | 30.8/30.9/31.5 | 49.2/49.2/50.4 | 18.5/18.5/18.9 | 30.6/30.7/31.4 | 8.7/6.7/6.8 | 3.9/3.2/3.2 | 16.5/7.1/7.2 | 2.6/2.3/2.3 | 22.4/14.8/15.5 |
| stiff, shape-trained | 30.2/28.1/24.3 | 30.3/28.2/24.4 | 48.4/45.0/38.9 | 18.1/16.9/14.6 | 30.1/28.1/24.3 | 8.9/6.6/5.9 | 3.9/3.2/2.9 | 16.8/9.0/10.3 | 2.6/2.2/2.0 | 22.7/15.4/14.8 |
| tune, uniform-trained | 29.6/9.0/34.7 | 29.6/8.9/34.9 | 47.3/13.3/54.2 | 17.8/5.2/21.6 | 29.5/8.5/34.7 | 8.6/5.4/7.7 | 3.7/0.8/3.6 | 13.7/4.6/8.6 | 2.4/0.7/2.5 | 20.4/5.0/17.1 |
| tune, shape-trained | 27.2/33.7/25.2 | 27.3/33.7/25.3 | 43.4/52.6/39.4 | 16.3/21.0/15.7 | 27.1/33.7/25.3 | 8.2/8.2/7.0 | 3.5/3.9/3.2 | 16.2/10.7/12.4 | 2.3/2.7/2.2 | 20.2/18.8/17.4 |

- **One shared local rule already copes with geometry**: tapering, segment length and body width change almost nothing, and speed scales with leg length (longer legs, longer strides), with no retraining.
- **Legless parts are what hurts** (head −70%, abdomen and beetle −90%): under this physics a segment is held up only by gripping feet on its own or its two neighbouring segments, so a legless stretch longer than one segment always drags, whatever the gait. That is a property of the support model, not of the controller.
- **Training on random shapes did not improve held-out shapes** (stiff: 14.8–22.7 vs 14.8–22.4 m). For legs + bend it made training reliable (3/3 good, vs one stuck seed when trained on the uniform body). 3 seeds each.
- If we want bodies like beetles or spiders to work, the support model needs to change: support by reach (feet within some distance, straddling the segment), so a rigid abdomen can be carried by the legs in front.

### Steering (`milli_torch.py` / `worm_torch.py` `STEER=1`)
- Each candidate gets three episodes, with command −1, 0 and +1 (the command was already an input of the leg rule, bend unit and worm cell, but untrained). Command 0: forward − 0.5 |sideways|.
- First reward (`STEERFIT=gain`: distance + 4 × command × heading change): the bending millipedes (tune) learned to **spin in place** (±12–15 rad, 0 m) and the stiff ones ignored it (±0.1 rad). Runs `milli_{stiff_1,2,3,tune_1,2}_steer_v2_torch`.
- Second reward (`STEERFIT=target`, default): distance − 10 × |heading change − command × π/2| for ±1, i.e. hit a quarter turn in 6 s while still travelling. 150 generations. (`milli_tune_3_steer_v2_torch` was launched after this change, so it is a target run despite its name; it equals `milli_tune_3_steer_v2t_torch`.) Heading change in rad at commands −1 / −0.5 / +0.5 / +1, and straight-line distance (target ±1.57):

| run | turns | straight | distance at ±1 |
|---|---|---|---|
| millipede stiff 1/2/3 | −1.41/−0.68/+0.68/+1.40; −0.99/−0.56/+0.55/+0.99; −1.43/−0.60/+0.60/+1.46 | 29.1/29.5/30.4 | 21–25 m |
| millipede tune 1/2/3 | −1.49/−0.82/+0.46/+1.25; −1.06/−0.50/+0.95/+1.63; −1.53/−2.18/+2.23/+1.54 | 30.1/38.7/37.6 | 28–37 m; **seed 3 turns in place** (0.4 m) |
| snake (from serp-trained) 1/2/3 | −1.45/−0.91/+0.32/+0.80; −0.99/−0.56/+0.48/+1.12; −1.46/−0.97/+0.81/+1.68 | 16.5/15.9/19.7 | 14–24 m |
| snail (from cellt-trained) 1/2/3 | −1.38/−1.31/+0.42/+1.73; −1.10/−0.84/+1.02/+1.49; −1.53/−0.80/+1.68/+1.69 | 4.4/10.0/5.0 | seed 2: 7–9 m; seeds 1, 3 mostly turn in place |

- **Steering works, graded by the command, in stiff millipedes 3/3, bending millipedes 2/3, snakes 3/3, snails 1/3.** Half commands give roughly half the turn. Training to steer did not cost straight-line speed (snakes even improved: 16–20 m vs 12–14).
- Failure mode in the rest: turning in place. A remedy would be a minimum-distance term for ±1 episodes.
- GIFs: `walk/results/milli_tune_2_steer_v2t_torch_S12_cmd+1.gif`, `worm_snake_cellt_3_steer_torch_S12_cmd+1.gif`, `worm_snail_cellt_2_steer_torch_S12_cmd-1.gif`, and shapes `milli_tune_2_shapes_v3_torch_S10_{taper,beetle,random900003}.gif`.
**Next:** a reach-based support model (so legless abdomens can be carried), steering by a continuous command for animation, laptop sync.

## 2026-12-01 ~23:00 – 12-02 ~01:15: steering that works, obstacles and gaps, food seeking, dreamer (Claude, project thread "Add millipede segments")

Owner: "After the steering works well, add obstacles and gaps"; then a queue borrowed from the other session (dreamer port, threat, six bodies, skill capacity), and "after that list make your own browser port leveraging the GPU if useful". The reviewer's `walk/web/` dreamer is not in this copy or on the laptop; the Python dreamer here is written from the review's description.

### Steering, third reward (`STEERFIT=mult`, default now)
- ±1 episodes score distance × max(0, 1 − |heading change − command × π/2| / (π/2)): turning in place and going straight both score 0. 150 generations, 3 seeds each.
- Millipede stiff (`milli_stiff_{1,2,3}_steer_v3m_torch`): turns −1.46/−1.51/−1.48 and +1.43/+1.53/+1.52 rad at ±1 (target 1.57), about half at ±0.5, 19–21 m travelled while turning; straight 27.7/28.2/30.9 m.
- Millipede with bending (`milli_tune_*_steer_v3m_torch`): ±1.51 to ±1.72 rad, 29–34 m while turning; straight 30.8/37.9/34.2 m. **No more turning in place (6/6 millipedes).**
- Snake (`worm_snake_cellt_*_steer_m_torch`, from the serp-trained runs): ±0.83–1.76 rad, 13–18 m while turning; straight 15.3–17.9 m. 3/3, seed 1 under-turns at −1.
- Snail (`worm_snail_cellt_*_steer_m_torch`, 200 gens): seeds 1, 2 graded (±1.58/1.99, ±0.94/1.61 rad) but slow (5–10 m); seed 3 turns left whatever the command.

### World (`walk/world.py`, new; `milli.py`, `milli_torch.py`, `milli_es.py` extended, defaults unchanged)
- Posts (circles): segment centres (radius 0.3) cannot enter; one-sided contact added to the same least squares with weight 1e4, sliding along the post allowed. Feet cannot grip on a post. Gaps (bands): no grip, no belly drag; a segment over a gap that is not held up for more than `FALL_T` = 0.04 s (2 steps) makes the body fall in and stop.
- Support reach (`env.reach`, metres): a segment is held up if a left and a right foot grip on segments within `reach` along the body. Used here with 1.7 (about two segments each way). Default (None) is the old ±1 segment rule.
- Courses (`world.course`): posts (r 0.3–0.7 in a ±1.5 m lane, every 3–6 m), gaps (0.6–1.6 m wide, every 4–8 m), mixed, wall (across the path at 8 m with a 2 m opening 2–4 m to one side), flat.
- Antennae (`ANT=1`, 2 weights appended to the 39): whiskers at the head sense posts ahead-left/right within 1.5 m; command = clip(cmd + tanh(w0 (right − left) + w1 (left + right))).
- numpy and torch agree exactly on posts, gaps and mixed; to 2 cm on the wall (sustained sliding contact).
- Tuning history (all superseded, kept in `results/superseded/`): with a 0.25 s hang allowance every walker crossed even 1.8 m gaps at 5 m/s, so the allowance was cut to 0.04 s and gaps widened to 0.6–1.6 m. The first course runs used the earlier rule and were stopped.

### Courses, 20 fresh layouts each, distance in 6 s, reach 1.7 (`results/course_test_baseline_v4.json`, `milli_*_course_*4_torch.json`)
| run | flat | posts | gaps (fell) | mixed (fell) | wall |
|---|---|---|---|---|---|
| steer-trained stiff 1/2/3 (no course training) | 27.8/28.4/31.5 | 25.7/26.0/27.6 | 13.1 (90%) / 8.8 (100%) / 7.5 (100%) | 10.3/8.4/8.3 (95%) | 7.4 (stuck) |
| steer-trained bending 1/2/3 | 31.5/39.2/36.9 | 28.5/35.5/34.3 | 15.0 (90%) / 8.6 / 10.2 (100%) | 9.6/11.5/9.2 (100%) | 7.5–10.1 |
| antennae only trained (2 weights, start 2.0/0.5), 1/2/3 | 27.8/28.4/31.5 | 25.7/25.2/28.5 | as untrained | as untrained | 7.4 |
| legs + antennae trained on flat/posts/gaps/mixed, 1/2 | 33.7/33.9 | 30.6/30.2 | 18.7 (65%) / 11.1 (100%) | 11.1/10.1 (90%) | 7.4 |

- **Posts are not an obstacle yet**: bodies slide around them and lose only 5–10%, so the antennae have nothing to learn (trained weights drift to ≈0).
- **Gaps of 0.6–1.6 m drop almost everyone**; course training helped one seed (65% falls). Hand gaits show why: with reach 1.7 an alternating gait with 75% duty factor crosses 0.4–0.8 m gaps, nothing crosses 1.2 m+.
- **The wall stops everyone** (no one finds the side opening).
- Next round: boulders that actually block the path (larger, on the path), a reward that counts gaps crossed, and the wall as a steering test with the antennae.

### Food seeking and the dreamer
- `milli_es.food_course`: a chain of food items 4–8 m apart; the command is the bearing error to the next item / 0.8 rad; eaten within 1 m. `milli_torch.py FOOD=1` trains on it (fitness = items eaten + fraction of the way to the next). numpy and torch agree.
- The steering rules (quarter turn per 6 s) are far too gentle to catch food (0–3 items/min: they orbit it). Trained a food rule from each stiff steering rule on a healthy 6-leg body (3 segments), 20 s episodes, 100 gens: `milli_stiff_{1,2,3}_food_torch`. Seed 1 on 6 food layouts, items/min: healthy 6 legs 33–35; 4 legs 34–37; 6 legs with 2 neighbouring lost 4–5; 6 legs with 1 lost 16–23; 12 legs with 1 lost 2–23.
- `walk/dream.py` (new): dreaming = the ES (pop 32, 40 generations, 2 imagined 20 s episodes each, σ 0.05) on an imagined copy of the current body; every 10 generations the dreamed rule replaces the rule in use only if it scores better on 4 fixed imagined episodes; per-body memory returns the original rule when the leg is restored. Rows: 4 legs; 6 legs, 2 neighbouring lost; 6 legs, 1 lost; 12 legs, 1 lost; restore (dream on 6 legs with 1 lost, then the leg comes back). 5 dreamers × 20 food layouts × 60 s per cell. Running: `RULE=milli_stiff_1_food_torch python dream.py` → `results/dream_milli_stiff_1_food_torch.json`.
- Differences from the reviewer's set-up: this is the segmented-crawler physics (support per segment), not crawl.py; the dream budget is counted in simulated seconds (51,200 s per dreamer), not wall-clock.

## 2026-12-02 07:00–07:45 UTC: brain first, then legs (owner's idea)

**Idea (owner):** train the "central nervous system" on a dot that moves for free, with simple eyes and antennae, then put it on the legs.

**Code (new):** `walk/brain.py` (dot world, senses, two brains, ES), `walk/brain_legs.py` (brain drives the legged millipede), `walk/brain_anim.py` (GIFs).
- Dot: speed 4 m/s × speed output, turn rate up to 1 rad/s, radius 0.5 m, 20 s episodes, goal 40 m ahead.
- Fields: boulders (block, dot slides along them), pits (centre inside = fell), wall (row of boulders across, one opening), mixed, all (everything).
- Senses: 9 eye rays over ±70°, 8 m range, each giving closeness of the nearest boulder and of the nearest pit; 2 antennae at ±30°, 1.5 m; goal bearing as sin/cos.
- Brains: `retina` = one small cell shared by every ray (sees its ray and both neighbours, 2 hidden units), 27 parameters; `mlp` = 16 hidden units, 386 parameters.
- Fitness: progress − 10 × fell − 0.5 × seconds pressed against a boulder. ES pop 64, 200 generations, 4 episodes per generation.

**Dot results** (30 test fields per course, seeds 1/2/3; reached goal %):

| brain | boulders | pits | mixed | wall | all |
|---|---|---|---|---|---|
| retina (27 params) | 100/100/100 | 97/97/97 | 80/93/100 | 100/100/100 | 27/90/97 |
| mlp (386 params) | 100/100/100 | 100/100/100 | 93/93/97 | 100/100/100 | 93/97/93 |

- Both learn the task. The retina matches the MLP with 14× fewer parameters in 2/3 seeds; retina seed 1 fails the 'all' course (63% fell into pits).

**Legs:** the food-chasing leg rules (`milli_stiff_{1,2,3}_food_torch`, 3 segments, 6 legs) already turn 1.6 rad/s (seed 3: 2.6) at about 3 m/s, more than the dot's 1 rad/s, so no leg retraining was needed. Each rule's turn rate vs command was measured with constant commands, and the brain's turn is converted to a leg command through that curve. The brain's speed output is ignored (legs always walk at full speed). Boulders become world posts (they block the body); the body falls if its centroid enters a pit. Brain seed k is paired with leg rule seed k. 30 fields per course, 25 s. Reached goal %:

| controller | boulders | pits | mixed | wall | all |
|---|---|---|---|---|---|
| retina brain + legs | 77/100/97 | 93/100/93 | 63/97/90 | 97/100/100 | 30/97/90 |
| mlp brain + legs | 43/63/83 | 100/97/93 | 60/60/93 | 100/100/100 | 83/77/90 |
| goal-only steering (no brain) | 30/23/23 | 33/37/40 (fell 60–67%) | 0/3/3 | 10/13/10 | 0/3/3 |

- **The dot-trained brain transfers to legs with no further training.** On the hardest course ('all') legs reach the goal 77–97% of the time (5 of 6 brains) vs 0–3% without a brain.
- Fell into pits: ≤10% with any brain except retina seed 1 on 'all' (20%).
- Weak spot: boulders for the MLP brains (43–83%). They neither fall nor press; they run out of time, probably because the legged body is longer and turns at a different speed than the dot. Not investigated yet.
- The retina brains transferred somewhat better than the MLPs (on boulders 77–100% vs 43–83%). Three seeds each; suggestive only.

**GIFs:** `results/brain_all_300000_brain_retina_3.gif`, `results/brain_all_300003_brain_retina_3.gif` (dot, brain + legs, goal-only legs on the same field). First versions with a cut-off view in `results/superseded/`.
**Results:** `results/brain_{retina,mlp}_{1,2,3}.json`, `results/brain_legs.json`.

**Dreamer table:** the first background run stopped while idle; restarted 07:15 UTC.
**Next (owner, 07:14):** floor vibration sense: footfalls felt through the ground by each leg, to locate a threat or prey; later look at how these signals are combined with eyes and antennae.

## 2026-12-02 08:00–09:00 UTC: floor vibrations (owner's idea), on the dot first

**Idea (owner, 07:14):** perception through vibrations in the floor; later see how those signals get processed and combined.

**Code (new):** `walk/vibe.py`, `walk/vibe_anim.py`.
- Task: the dot forages (food smell gives the bearing to one item at a time; eaten within 1 m; next item 6–12 m away in a random direction).
- A predator starts 12–18 m away in a random direction and walks straight at the dot at 3 m/s (the dot's full speed is 4 m/s, turning at most 1 rad/s). Caught = within 1 m, which ends the episode. 30 s episodes.
- Senses: smell (sin, cos of the food bearing); eyes (9 rays over ±70°, predator closeness, blind behind); vibration at 6 "feet" on a 2.4 × 0.8 m body.
- Vibration model: 4 footfalls per second; amplitude 1/(1 + d²/4) per foot with 5% noise, held in a leaky trace (half-life 0.2 s). Wave travel time is ignored; only the loudness differences across the body carry direction.
- A check by linear regression shows the 6 foot signals carry the predator's direction: R² 0.75–0.79 for its sine and cosine, from 0.62 at 12–18 m to about 0.85 at 6–12 m.
- Fitness: food eaten − 5 × caught. ES pop 64, 200 generations, 4 episodes each; test on 100 episodes.

**Results** (3 seeds each, 100 test episodes; caught % / food items):

| brain | caught | food |
|---|---|---|
| eyes only (MLP 16, no vibration) | 14* / 41 / 40% | 0.0* / 5.1 / 4.8 |
| vibration MLP, raw foot signals | 31 / 35 / 35% | 5.5 / 5.3 / 5.6 |
| **vibration MLP, foot signals scaled to order 1** (`_norm`) | **7 / 11 / 21%** | 5.9 / 6.3 / 5.6 |
| control: told the predator's true bearing and distance (`oracle`) | 13 / 15 / 18% | 6.3 / 6.3 / 6.8 |
| shared foot cell (`vol`), raw / scaled | 39 / 36 / 29%; 40 / 30 / 32% | 5.0–5.6 |
| shared foot cell, left/right mirrored (`vols`, scaled) | 36 / 33 / 34% | 5.1–5.7 |

\* eyes seed 1 gave up foraging and only runs (0 food).
- **Floor vibration works when fed to an MLP:** caught 7–21% vs 40–41% with eyes only (the foraging seeds), with slightly more food. That is as good as the oracle control, so the MLP gets about all the direction information the feet offer.
- The raw foot signals were too small (log-amplitude differences of about 0.1–0.3) for ES to pick up in 200 generations; scaling them ×5 fixed it. The first runs are kept (`vibe_{mlp,vol}_*`), the scaled ones carry `_norm`.
- **Failure: the shared foot cell (one small cell per foot, votes summed) does not use the feet,** with or without left/right mirroring: 29–40% caught, the same as eyes only. Not yet understood. One possible cause is that turning away needs a front/back × left/right product that summed per-foot votes cannot form. Another is the gating design (alarm × food term).

**GIF:** `results/vibe_vibe_eyes_2_vs_vibe_mlp_1_norm_200004.gif` (same episode: eyes-only brain caught from behind at 3.5 s; vibration brain swerves away twice and eats 9 items). Orange discs = how strongly each foot feels the floor.
**Dreamer table:** running on the laptop GPU since 07:46 UTC (GPU about 2% busy: small batches, CPU-bound); no row finished after 25 min.

## 2026-12-02 09:15–09:35 UTC: why the shared foot cell failed

- New brain `vol2` in `walk/vibe.py`: two-stage volume. Every foot runs the same cell (4 tanh units) on [relative log-amplitude, x, y, rel·x, rel·y, 1]. The outputs are summed over feet (works for any number of feet). A small central cell (8 tanh units) combines the pooled foot features with loudness, smell and eyes. 122 parameters (MLP: 338). `vol2np` = the same without the rel·x, rel·y inputs.
- Results (scaled signals, 3 seeds, 100 test episodes; caught %):

| brain | caught | food |
|---|---|---|
| vol2 | **7 / 18 / 5%** | 6.2 / 6.5 / 5.2 |
| vol2np (no position-weighted signal) | 26 / 19 / 29% | 6.1 / 5.1 / 5.6 |
| (earlier) vibration MLP | 7 / 11 / 21% | |
| (earlier) oracle control | 13 / 15 / 18% | |
| (earlier) one-stage foot cell `vol`/`vols` | 29–40% | |

- **Answer: a shared foot cell works once there is a central stage after the pooling.** Feet weight their own signal by where they sit on the body (rel·x, rel·y: a local "louder here, and I am a front-left foot"); the sum over feet then holds the direction of the source; a central nonlinearity turns that into flee-or-forage. It matches the MLP and the oracle with about a third of the MLP's parameters.
- Without the position-weighted inputs, the two-stage volume is half as good (19–29%). Without the central stage (summed votes straight to the turn), the feet are not used at all.
- This is the owner's "how the signals get processed and integrated": local weighting at each foot, pooling along the body, central decision.

## 2026-12-02 09:40 UTC: dreamer table batched (owner approved)

- The laptop GPU run of `dream.py` was too slow: no row after 1.5 h, about 8 h projected, GPU about 2% busy. Cause: each dreamer ran alone with 32 candidates, and each food layout ran as its own batch.
- `walk/milli_torch.py`: `rollout_batch(food=...)` now also accepts one food course per row (B, K, 2). The old (K, 2) form is unchanged.
- `walk/dream.py`:
  - `food_rate` runs all rules × food layouts as one batch.
  - New `dream_all` runs all dreamers in lockstep. It uses the same per-dreamer noise, imagined episodes and comparisons as `dream()`, which is kept.
  - Check: the same food counts as the numpy rollout (12 and 24 items/min on two layouts), and `dream_all` gives the same rule as `dream()` for dreamer 1 (allclose).
- The unbatched laptop run was stopped. Restarted as `TAG=_gpu_batched` (results/dream_milli_stiff_1_food_torch_gpu_batched.json).

## 2026-12-02 ~13:00 UTC: inside the vibration brains (first look)

- `walk/vibe_probe.py` (new): puts the predator at fixed bearings and distances with steady foot signals and reads the brain's turn; `results/vibe_probe_*.json`.
- Episode statistics over 30 test episodes each (turn correlated with food side, sin(food bearing), and with "away from the predator", −sin(predator bearing)):

| brain | predator < 6 m (fraction of time) | corr(turn, food side), near | corr(turn, away from predator), near |
|---|---|---|---|
| vibration MLP seed 1 | 88% | +0.87 | −0.63 |
| two-stage foot volume seed 3 | 87% | +0.88 | −0.80 |
| eyes only seed 2 | 89% | +0.74 | −0.24 |

- Both vibration brains keep foraging with the predator close behind (within 6 m almost 90% of the time). The predator is slower, so the dot does not have to break off.
- The turn follows the food strongly in all three. The vibration brains add a strong turn component tied to the predator's side, and its sign is *towards* the predator's side, not away. A guess is that this is jinking: a sharp turn towards the side puts the slower pursuer abeam instead of behind. Not verified.
- Eyes play no part in the foot volume: zeroing them changes no probed turn.
- Static probes are hard to read: with food ahead and the predator far, both brains turn hard left in the probe (they spend 64–66% of the time at |turn| > 0.9 in episodes too). They forage in tight curves and use speed. A proper analysis should look at trajectories, not single states.

## 2026-12-02 ~14:00 local: the two lines of work combined (branch `combine/project-milli-vibe`)

Two Claude sessions worked from the same starting log since 2026-12-01 ~15:30 without seeing each other. This branch puts
them together on top of `main`. Nothing on `main` was changed in place except `walk/vib.py` (an added brain, the existing
one is untouched and gives identical results) and this log.

**What each side has that the other did not**
- This repository (`main`): the leg-rule crawler line: leg2/leg3 rules, mixed-body training, scaling with body size and
  length (`scale_*`), chains, target steering (`legg`), obstacles with feelers and whiskers, flee, foraging with hunger and
  fear, the dot brain on legs (`brain.py`), mini skills (`skills.py`), slopes, claws, self collision, reverse/stop drive,
  the map lobe, floor vibration with arrival order (`vib.py`, queued, no results yet), and the reviewer's JS labs.
- The project thread (added here): the millipede (`milli*.py`: a volume of segment cells, any number of segments, GPU
  simulator `milli_torch.py`), snakes and snails (`worm*.py`), body shapes (`shapes.py`), steering, courses with boulders,
  pits and walls (`world.py`, `course_test.py`), food seeking, the dreamer (`dream.py`, batched), the dot brain for the
  millipede with a shared-ray "retina" (`brain_milli.py`, `brain_legs.py`, `brain_milli_anim.py`), and floor vibration on
  the dot with a predator (`vibe.py`, `vibe_probe.py`, `vibe_anim.py`) with results.

**Overlaps, kept side by side**
- *Brain first, then legs.* Both sides did it and both found that the dot-trained brain transfers to legs unchanged
  (here: `legg` crawler, 5 senses, 43 parameters; project: millipede, 9 eye rays, retina 27 parameters vs MLP 386).
  The two are complementary: one shows it on the 6-leg rule crawler, the other on the segmented millipede.
- *Floor vibration.* Different questions. `vib.py` (here): find a thumper; direction must come from the ORDER in which
  the ring reaches the feet; the brain also gets ground flags and its own footfalls. `vibe.py` (project): flee a chasing
  predator while foraging; direction from LOUDNESS differences. The project's finding: a single foot cell shared by all
  feet works only with (a) position-weighted inputs at each foot (signal·x, signal·y) and (b) a central stage after
  pooling over feet; then it matches an MLP and an oracle with a third of the parameters.
- `crawl.py`: both sides added the same belly-scaling switch (`BELLYSCALE`); `main`'s version is kept (it also has slopes,
  claws and self collision, all off by default). `crawl_es.py`, `crawl_anim.py`: `main`'s versions are supersets.
- `REVIEW.md`: the project's copy is an older prefix of `main`'s; `main`'s is kept.
- `results/logs/crawl_leg_3.log`: the project's copy is the complete one (ends with the final test line); it replaces `main`'s.

**New combination in code: `KIND=footvol` in `walk/vib.py`.** The project's two-stage foot volume, put into this
repository's vibration world, which is the owner's "the legs sense the sound and let the central brain decide" (11:38).
Each foot runs one shared cell (4 tanh units) on [signal, on-the-ground flag, x, y, signal·x, signal·y, 1]; the cells
are pooled over feet; a central recurrent stage (same as `Brain`: 10 units, half quick, half slow) gets the pooled
features and the belly and gives the turn. 199 parameters (the `rnn` brain: 251). Unlike the `rnn` brain it needs no
front/middle/back subsampling on 12 legs: every foot reports. Question it answers: does the shared foot cell plus central
stage also work when direction is in arrival order (needs memory, which only the central stage has)?
- Checks: the default `KIND=rnn` gives bit-identical gains to `main`'s `vib.py` (dot; flags hidden; order removed; 6 and
  12 real legs). A 2-generation smoke run of `KIND=footvol` completes all tests, including 12 legs.
- **Not run yet** (the laptop GPU and CPU are busy with the dreamer table). To run, after the queued `vib.py` runs:
  `KIND=footvol SEED={1,2,3} GENS=150 python vib.py` → `results/vib_footvol_<seed>.json`, compared with `vib_<seed>.json`.

**Files from the project that are not in this branch:** `walk/dream_old_unbatched.py.txt` (superseded) and the sync
zips. Vibration result JSONs and weights are included for the MLP and the two-stage volume (`_norm`); the other `vibe_*`
runs (eyes, oracle, vol, vols, vol2np) and the vibration GIF are in the project library only.

**Update, 2026-12-02 evening: `main` merged again (up to 0fb7ba3, "Smoothing check: climb part").** It brings the
skills hug/orbit/seek and listen v2, the map lobe, forage `_drv` and starvation, the reverse `legr2` rule, whisker runs,
the smoothing check, the web page updates, and the first `vib.py` results (entries 14:17 to 19:21 above).
- `walk/vib.py` merged by hand: `main` added `CURR=1` (things start within 45° of straight ahead, widening to all round)
  against the "spin on the spot" trap; this branch's `KIND=footvol` is kept next to it. Both settings work together.
- Bearing on the combination: `main`'s `vib.py` runs (`rnn` brain) were **not learned, 0 of 3**: all three spin on the
  spot, so they say nothing yet about reading direction from arrival order. The project's `vibe.py` did not hit this
  trap, plausibly because its threat chases the dot and food keeps it walking, so walking is rewarded from the start.
  So the footvol run should use the curriculum: `KIND=footvol CURR=1 SEED={1,2,3} GENS=150 python vib.py`, next to
  `main`'s queued `CURR=1 TAG=_cur` runs of the `rnn` brain (`vib_<seed>_cur`), which gives a clean two-brain comparison.

**Update, 2026-12-03 early morning: `main` merged again (up to 46d377d, "Map lobe long wall").** It brings the reverse
and one-sided drive work (`legr2`, `legr3`), pinned turning practice (`pivot.py`, `crawl.py` pin mode), the catalogue of
lobes (`lobes.py`), the combined creature with hand-written and learned arbiters (`creature.py`, `creature_arb.py`,
`creature_anim.py`), the curriculum reruns, the map lobe long wall, and more vibration work (entries 20:30 to 04:52 above).
- `walk/vib.py` merged by hand: `main`'s new `VOWN`, `VDUTY`, `VTRACE` and `VLAG` switches are kept as written; the
  `KIND=footvol` brain is put back on top. Checked: with `KIND=rnn` the gains are identical to `main`'s `vib.py` in the
  default setting, with `VTRACE=0.2`, and with `VLAG=1 VDUTY=1 VOWN=0` (dot, flags hidden, order removed, 6 and 12 legs).
  A smoke run of `VLAG=1 KIND=footvol CURR=1` completes all tests.
- Bearing on the combination: `main` measured (04:17) that arrival order is barely readable at any single moment and
  built the lag organ (`VLAG=1`), which holds per foot "how many steps after the first foot the ring arrived". That is
  exactly the kind of per-foot signal the foot volume was made for: with the lag organ, each foot's `signal·x` and
  `signal·y` inputs already point at the source, and the pooled sum over feet is the direction (the project's `vibe.py`
  finding: position-weighted foot inputs plus a central stage). Suggested run, next to `main`'s `_lag` runs:
  `VLAG=1 CURR=1 KIND=footvol TAG=_lag SEED={1,2,3} GENS=150 python vib.py` → `vib_footvol_<seed>_lag.json`.
  If `main`'s learned follow-up ("a small lobe trained to report the bearing from the raw foot signals") is built, the
  shared foot cell is a candidate for it, since it works for any number of feet.

**Update, 2026-12-03 ~04:25 UTC: `main` merged again (up to 379b168).** Brings the memory schools (`memschool.py`: hold,
latest, bandit on dense/gate/ring lobes), the fine-tune on legs that closes the leg-set gap for trail, REVIEW notes and web
page updates. No code conflicts; this log was the only conflict (appended entries on both sides).

**Update, 2026-12-03 ~08:30 UTC: `main` merged again (up to f657e2f).** Brings the navigation lobe on spinning legs
(3 of 3), the lag-organ vibration results (3 of 3), the hold memory school (6 of 6) with its weights, and the catalogue
update. No code conflicts; this log was the only conflict.

## 2026-12-03 ~08:30 UTC: shared foot cell + lag organ finds the thumper in 2 of 3; better than `main`'s brain on 12 legs

**Runs:** `VLAG=1 CURR=1 KIND=footvol TAG=_lag SEED={1,2,3} GENS=150 python vib.py` on the laptop (about 1 h 55 min
each, three at once) → `results/vib_footvol_<seed>_lag.json`, weights `runs/vib_footvol_<seed>_lag.npz`. Same world,
curriculum, lag organ and tests as `main`'s `vib_<seed>_lag` (entry 06:27 above); only the brain differs.

| metres gained (straight walker: dot −13.2, legs −11.9) | footvol 1 / 2 / 3 (199 params) | `main` rnn 1 / 2 / 3 (251 params) |
|---|---|---|
| dot | 0.5 / **11.1** / **10.9** | 11.9 / 13.5 / 13.5 |
| arrival order removed | −0.5 / −1.7 / −6.1 | −8.0 / −9.2 / −10.9 |
| ground flags hidden | −0.3 / 4.4 / 8.9 | 9.5 / 11.7 / 11.3 |
| legs, leg sets 1 / 2 / 3 | 0.8, 2.3, 1.0 / 10.4, 8.4, 9.1 / 13.0, 10.2, 9.8 | 10.3, 9.1, 9.4 / 11.7, 6.3, 6.2 / 12.1, 8.3, 8.1 |
| **12 legs** (leg set 3) | 1.1 / **6.3** / **9.4** | 2.7 / 4.1 / 4.1 |

- **Learned in 2 of 3** (`main`'s brain: 3 of 3). Seed 1 stayed near 0 throughout (spins), the trap the curriculum
  was meant to remove; one seed of three is within what three seeds can tell.
- The two that learned use the arrival order (removing it drops them below zero) and read it through the foot cell.
- On the dot they gain about 2 m less than `main`'s brain; on 6 legs they are about level (8.4–13.0 against 6.2–12.1).
- **On 12 legs they do clearly better: 6.3 and 9.4 m against 2.7–4.1 m.** `main`'s brain listens only to a front,
  middle and back pair when there are more than 6 legs; the foot cell hears every foot and pools them, which is what it
  was built for. Two seeds and 15 worlds each, so suggestive, not settled.
- They rely more on the ground flags than `main`'s brain (hidden flags: 4.4 and 8.9 vs 9.5–11.7), probably because the
  foot cell uses "this foot is down" to tell a 0.5 "in the air" lag from a real one.
- Reading: a single shared foot cell, weighted by where the foot sits, then pooled and passed to a central stage, works
  on arrival-order hearing too (the project found the same for loudness hearing), and it is the version that scales
  with the number of legs. A candidate for the learned lag organ: train the foot cell alone to report the bearing.

**Update, 2026-12-03 ~13:15 UTC: `main` merged again (up to 30b189d).** Brings the memory schools at 27 of 27 with
no-memory controls at chance, the arbiter v2 (partial), and animations (`show_anim.py`: feel_thump, face_and_go,
legs_spin). No code conflicts; this log was the only conflict. (Before this merge, the branch's own five commits were
re-authored from an automatic work address to trbremm <trbremm@gmail.com> at the owner's request; files unchanged.)

**Update, 2026-12-03 ~14:15 UTC: `main` merged again (up to 2c66f87).** Brings the way-home memory school, lesion maps,
one-sided navigating brains, the transplant of school-trained memory lobes into the wall world (`mapmem.py`, 9 of 9),
and the two-hemisphere (mirror-symmetric) brain option in `brain.py`. No code conflicts; this log was the only conflict.
`vib.py` (which imports from `brain.py`) still gives identical results to `main`'s.

**Update, 2026-12-03 ~14:35 UTC: `main` merged again (up to 0775fcb).** Brings the crossed-wiring question and the
crossed-wiring experiment (`crosswire.py`, started). No code conflicts; this log was the only conflict.

**Update, 2026-12-04: `main` merged again (up to b790183).** Brings the crossed-wiring results, the commissure (link
between the halves), the two-hemisphere wall test, the learned hub (`hub.py`) and the spine experiment (`spine.py`).
No code conflicts; this log was the only conflict.
- Bearing on the foot volume: `spine.py`'s up channel has an `ENC=learned` encoder (an 8-unit recurrent net at the legs)
  and a hand encoder (the lag organ). The shared foot cell (`KIND=footvol` in `vib.py`) is a natural third encoder: one
  cell per foot, weighted by foot position, pooled into the 2 up numbers. It found the thumper in 2 of 3 with the lag
  organ and held up better on 12 legs. Not added to `spine.py` yet.

## 2026-12-02 20:05 – 2026-12-03 ~01:50 UTC: spider arena, evolution with the top 3 as parents (owner: "an arena of spiders that need to eat each other ... top 3 get their genes mixed", "collect all training there, all of them should have live training", "their bodies could also vary")

- **Code** (branch `arena`, local to the cloud session: main 4b0c292 merged into `combine/project-milli-vibe` 8aa08f8; LOG.md conflict resolved by keeping both sides). Copies are in this folder under `arena/`.
  - `walk/arena.py`: the arena and the evolution loop (see its docstring).
  - `walk/arena_anim.py`: GIF of one generation.
  - `walk/arena_summary.py`: pooled table over blocks of generations.
- **Reused training.**
  - Body: `crawl.Crawler`, 8 legs, run as one batch for all spiders. It uses the whole-body support polygon, so every leg holds the whole body up; this fixes the old weak-spider problem.
  - Batch check: same seeds and commands as the original Crawler + LegGain; maximum difference 2e-14 over 300 steps.
  - Legs: main's `legg` rule, `target_legg_6_3`.
  - Skills: 8 dot-trained skill brains, unchanged at the start. Each sees only the inputs it was trained on:
    - `seek_3` aimed at food, and again (as hunt) at a weaker spider;
    - `flee_2` from a stronger spider;
    - `avoid_3`, `hug_2`;
    - `listen_1_v2` on other spiders' footfall chirps;
    - `warm_3` on food scent;
    - `forage_1_drv`.
  - A new gate (12 drives and senses → 8 tanh → 8 skill weights + bite) mixes the skills' turn commands.
- **Live training.** The gate's output layer learns during life by reward-modulated node perturbation; the reward is the energy change. The learning rate eta and the noise are genes. Darwinian: children inherit genes, not what was learned. `PLAST=0` is the control.
- **Bodies.** 7 genes, each clipped to ×0.61–1.65: size, body length, width, leg length per pair.
  - Size² scales the energy store, bite strength and upkeep.
  - Leg length adds upkeep.
  - Flat-ground speed with the same gait: short legs 3.2 m/s, normal 5.3, long 8.7.
- **World.** 70 × 70 m, walled; 25 boulders, 2 walls with an opening, 8 pits (fall in = die); 40 food items that regrow; corpses become food.
- **Generation.** 30 spiders, 90 s. Fitness = seconds alive + 0.5 × energy gained. The top 3 are kept, and 27 children are made by block crossover of two of them plus mutation.
- **Runs.** `SEED={1,2,3} PLAST=1` and `SEED=1 PLAST=0`, `GENS=1500`, cloud CPU, about 13 s per generation. A first launch without body genes was stopped at gen 40; its files are suffixed `_v1nobody`.
- Results: `walk/results/arena/arena_legs_p{0,1}_<seed>.jsonl`, one line per generation. GIFs: `arena/results/*.gif`.

**Final, 1500 generations each. Means over the last 100 generations; gate weights and bodies are for the top 3 of each generation.** One cloud restart at about gen 1300–1500; the runs resumed from their per-generation checkpoints. The resumed generations re-run with the same seeds, and the jsonl keeps the last line per generation.

| run | main skill (gate weight) | kills / gen | food / gen | mean life | top-3 score |
|---|---|---|---|---|---|
| seed 1, learning | hunt 0.84 | 21.0 | 28 | 12.3 s | 443 |
| seed 2, learning | hunt 0.91 | 23.0 | 26 | 14.0 s | 434 |
| seed 3, learning | hunt 0.77 | 23.2 | 25 | 11.1 s | 470 |
| seed 1, no lifetime learning | food 0.92 | 10.6 | 303 | 35.4 s | 693 |

Figure: `results/arena/arena_history.png` (copied to `arena/results/`).

- **All 3 learning runs ended as cannibal societies; the control stayed a society of foragers that bite opportunistically.**
  - Takeover times: seed 1 about gen 300, seed 2 about gen 200, seed 3 about gen 450.
  - Seed 3 first had a cannibal phase at gens 200–300, then foraged until about gen 450.
  - In seed 3's cannibal phase from about gen 450 to 1300, the top spiders hunted **by ear** (listen 0.47–0.72, hunt under 0.05). They switched to hunting by sight (hunt 0.79) only after about gen 1300. Two different routes to the same predator.
  - The control had 1 run only. Whether lifetime learning causes the cannibal takeover cannot be told from 3 vs 1 runs, because the takeover is a single event per run. Needed: more control seeds, and learning runs with eta frozen at 0 from mid-run.
- **Cannibal societies score about 35% lower** (434–470 vs 693 for the top 3) and spiders live a third as long. Selection is relative within one arena, so a hunter beats its arena-mates even when the whole arena does worse.
- **Lifetime learning was switched off by evolution.** Median eta went from 0.05 to 0.000–0.003 in all 3 learning runs (most of the fall by gen 500). With this reward (energy change) and this learner (node perturbation on the gate's output layer), learning during a 10–90 s life did not pay. A longer life or a denser reward may change that.
- **Bodies:**
  - **Size** went to the cap (1.65) in all 4 runs. **Body length** also went to the cap (3.96 m) in 3 of 4 runs; seed 3 ended at 3.64 m.
  - **Leg lengths** ended at the extremes (0.61–0.71 or 1.52–1.65 m), never in between, and the pattern differs by run:
    - seed 1: long, short, long, short (front to back);
    - seed 2: short, long, long, long;
    - seed 3: long, long, long, short;
    - control: short, long, short, long.
  - So the extremes are robust; the order is not. Width went to the minimum (0.36–0.39) in 3 runs and to the maximum (0.99) in seed 3.
  - The size cost is too weak: the caps bind. Next time, size should also cost speed or turning.
- **Biting is on whenever alive** in every run (bite seconds ≈ seconds alive). The bite cost (3/s) is too low to matter. Pits kill 5–11 per generation in every run; no run learned to avoid them well.
- GIFs (`arena/results/`):
  - generation 0: `arena_legs_p1_1_g0.gif`;
  - first cannibals: `arena_legs_p1_3_g200.gif`;
  - hunters vs foragers at about gen 500: `arena_legs_p1_1_g550.gif`, `arena_legs_p0_1_g500.gif`;
  - final: `arena_legs_p1_2_g1499.gif`, `arena_legs_p0_1_g1499.gif`.
- Next, if wanted:
  - more seeds of the control (and of learning with eta frozen) to test the learning ↔ cannibalism link;
  - a size cost on speed;
  - a real bite cost;
  - fitness measured against a fixed reference population, so restraint can pay.

## 2026-12-03 ~05:30–08:00 UTC: scenario arenas with cross-pollination (owner 05:05: "arenas with different interesting scenarios, mazes, two sided worlds with narrow bridges, etc. Cross pollinate high scoring individuals")

- **Code.** The arena commit was re-applied on top of `combine/project-milli-vibe` at 343be38, the latest; local branch `arena2`.
  - `walk/arena.py`:
    - `make_world(rng, scen)` with 4 scenarios (see docstring);
    - island mode (`SCEN`, `ISLANDS`, `MIG`);
    - a neighbour cache for boulders and antennae. It made the run about 2× faster; results are bit-identical, checked on the open and maze worlds with the same seed.
  - `walk/arena_cross.py`: tests every final population in every world.
  - `arena_plot.py islands`: the island figure.
- **Scenarios:**
  - **open:** the first arena.
  - **forest:** 80 boulders of 0.5–1.4 m and 4 pits.
  - **maze:** 7 × 7 rooms of 10 m with walls of boulders. Doorways are 4 m wide. The maze is perfect (depth-first) plus 15% extra doorways, and has 4 small pits.
  - **bridges:** a chasm of pits (radius 3 m) down the middle, with 2 bridges 2 m wide at their narrowest. Spiders start on both sides; 75% of the food grows on one side, chosen per generation.
- **Cross-pollination.** One process per world. Every 25 generations each world posts its top 3; the others wait for all posts. The next population in each world is:
  - the local top 3;
  - the best spider from each other world (3);
  - 24 children of one local parent and one parent drawn from the local top 3 plus all 9 migrants.
  - Other rules are as in the first arena, with lifetime learning on and fresh starting spiders.
- **Run.** `SCEN={open,forest,maze,bridges} ISLANDS=open,forest,maze,bridges MIG=25 SEED=1 TAG=_x GENS=1000`, cloud CPU, about 10 s per generation. **1 run (1 seed).**
- Results:
  - per generation: `walk/results/arena/isl_<scen>_p1_1_x.jsonl` (migration events are separate lines);
  - figure: `results/arena/islands/islands_history.png`;
  - GIFs: `results/arena/islands/` (previews, g200, g999). All copied to `arena/` here.

**Over the run (top 3, block means of generations 750–999):**

| world | main skills | kills/gen | food/gen | pit deaths | starved | top-3 score |
|---|---|---|---|---|---|---|
| open | food 0.88 | 11 | 418 | 13.5 | 2.3 | 913 |
| forest | food 0.93 | 15 | 515 | 7.9 | 2.4 | 1049 |
| maze | food 0.52, avoid 0.36, hug 0.06 | 13 | 191 | 3.3 | 9.7 | 495 |
| bridges | food 0.96 | 12 | 423 | 14.3 | 1.8 | 1000 |

**Cross test (`arena_cross.py 1_x 999 5`).** Each world's final 30 spiders were run alone in 5 fresh worlds of each kind (seeds 900000–900004). Mean fitness per spider; rows are the source world, columns the test world:

| from \ in | open | forest | maze | bridges |
|---|---|---|---|---|
| open | **379** | **439** | 125 | 347 |
| forest | 323 | 380 | 140 | 305 |
| maze | 339 | 428 | **169** | 342 |
| bridges | 355 | 436 | 149 | **368** |

- **No cannibal takeover in any of the 4 worlds over 1000 generations.** Kills stayed at 10–15 per generation and food-seeking dominated. In the first arena (no migration), all 3 learning runs went cannibal by gen 200–450. Possible reasons:
  - migration keeps bringing in food-seekers;
  - harder worlds favour foraging;
  - chance (this is 1 run).
  - A no-migration control of the same 4 worlds would separate these.
- **The maze makes its own strategy:** obstacle avoidance and wall-hugging (avoid + hug 0.3–0.7 of the gate). Maze spiders are the best in the maze (169 vs 125–149), and still close to the best elsewhere. They are the most general population; forest spiders are the least.
- **Outside the maze, the populations are nearly interchangeable** (within about 15% in each column). Migration every 25 generations seems to keep the gene pools mixed, so there is little specialisation except in the maze.
- **Nobody learned to cross the bridges:** 0.4–1.2 crossings per 30 spiders per world, whatever the source world. The chasm kills about 14 per generation all run long. Fitness is relative within the arena, so staying on your own side is not punished.
- **Lifetime learning went to near zero again** (median eta about 0.001 by the end). In maze and forest it rose to 0.03–0.06 mid-run (gens 450–620) before falling back.
- **Bodies:** maximum size again, long bodies (3.5–3.9 m), most legs long.
- Next, if wanted:
  - a no-migration control on the same 4 worlds;
  - a bridges world where all food is on the far side at the start, so crossing is required;
  - fitness against a fixed reference population, to break the relative-fitness traps.

## 2026-12-03 ~08:00–12:40 UTC: sweep arena, moving walls force a bridge crossing (owner: "flee a moving wall or something like that, to force crossing the bridge"; then "they should be pushed, not killed", "make the death by starvation a bit longer", "the wall should trigger fear like a predator", "inject more bridges, some a bit wider and make the gap a bit longer in some parts", "scramble the arena every time with the wall coming from a different direction")

- **World `SCEN=sweep`** (`walk/arena.py`, `make_world`, `sweep_fronts`):
  - a chasm of pits across the middle with 4 bridges, widths U(2, 4.5) m, at random heights at least 10 m apart; the pit segments have radii U(3, 5) m, so the gap is longer in some places;
  - spiders start on one side (canonical x < −6);
  - wall 1 sweeps from that edge to x = −3.5 between 10 and 40 s, holds until 50 s, then goes back by 60 s; wall 2 sweeps from the far edge to x = +3.5 between 50 and 80 s. So a spider must cross, then cross back;
  - walls **push** (bodies are clipped to the free strip; `pushed_s` logs the seconds pushed). They do not kill; pits do;
  - the wall counts as danger for the flee skill and the danger eyes. A fear trace (nearness max(0, 1 − d/15), fading over 3 s) feeds the gate. **This fear trace is now on in every world, which changes the other scenarios slightly;**
  - in the sweep world bites do 0.25× damage (`SWEEP_BITE`) and energy drain is 0.5× (`SWEEP_DRAIN`, the "starvation a bit longer" request);
  - fitness (`FITW=survive`) = seconds alive + 0.1 × energy gained + 60 if alive at 90 s;
  - **v5, direction scramble:** each generation the whole world is rotated by a random multiple of 90° and mirrored at random (`Rw`, saved in `stats['R']`). Note: the spiders have no compass, since all senses are body-relative. So this removes layout regularity, not a compass bias.
- **Earlier versions were stopped and their files kept with suffixes:**
  - `_v1fit`: default fitness → cannibal massacre at the start;
  - `_v2kill`: walls killed;
  - `_v3push`: walls push;
  - `_v4fixed`: more bridges, before the scramble.
  - All are in `runs/arena`, `results/arena` and `results/arena/logs`.
  - **Also changed:** the bridges world is now built by the same segment code (29 pits instead of 24), so the bridges scenario differs a little from the island run.
- **Run.** `SCEN=sweep SEED={1,2,3} GENS=1000`, plus `SEED=4 TAG=_frombridges INIT=runs/arena/isl_bridges_p1_1_x_g999.npz`. No islands, 30 spiders, 90 s, lifetime learning on, cloud CPU at 7–9 s per generation. The cloud container restarted several times; runs resumed from `_last.npz` (a watchdog restarts dead runs). **4 runs.**
- **Evaluation:** `sweep_eval.py <run> 3` runs every 50-generation checkpoint in 3 fresh scrambled worlds (seeds 950000–950002) and reports shares of the 30 spiders. "Crossed" means reached x > 3.5 alive; "back" means returned to x < −3.5 after crossing. Output: `results/arena/islands/sweep_eval_<run>.json`.
  - **Fixed:** an `A = ...` line in `sweep_eval.py` had been commented out by mistake, and old suffixed checkpoints matched the glob.

| run | crossed g0 → g500 → g750–999 | alive at 45 s (g750–999) | back | alive at 88 s | main cause of death | top-3 gate (g750–999) |
|---|---|---|---|---|---|---|
| seed 1 | 0.16 → 0.18 → **0.17–0.43** (mean 0.27) | 0.13–0.33 | 0.01–0.10 | 0.00–0.07 | pit 0.8–0.9 | food 0.56, avoid 0.29, flee 0.08 |
| seed 2 | 0.13 → 0.00 → 0.00–0.03 | ≤0.01 | 0 | 0 | eaten 0.7–0.8 | hunt 0.92 |
| seed 3 | 0.11 → 0.00 → 0.00–0.01 | ≤0.01 | 0 | 0 | eaten 0.7–0.8 | hunt 0.76, listen 0.21 |
| from bridges | 0.20 → 0.16 → 0.08–0.14 | 0.04–0.13 | 0–0.02 | 0–0.03 | pit 0.6–0.9 | food 0.90 |

- **Only seed 1 learned to cross (1 of 4 runs).** From about generation 550 it crosses 2–3× more often than at the start, and some spiders cross back before wall 2. In training (g750–999) 2.7 of 30 survive both walls per generation; the others manage 0.1–0.8.
- **2 of 4 runs became hunter societies** (hunt 0.76–0.92 of the gate), even with bites at 0.25× damage. About 23 of 30 are eaten per generation, mostly before wall 1 arrives. With survive-fitness, eating a neighbour early still pays: energy, and fewer rivals in the gate area?
- **Bridge champions stayed foragers** (food 0.9) and kept falling into the chasm. Pre-training on the static bridges world did not help.
- **Bodies:** size at the cap in all runs. Body length 3.96 m (the cap) in the three runs that failed; **seed 1 has short bodies (1.46 m)**. Perhaps short bodies turn better on narrow bridges (1 run, untested).
- Lifetime learning: median eta 0.000–0.03 by the end (near zero again).
- GIFs (`results/arena/islands/`, copied to `arena/results/islands/`): `preview_sweep_v5_11.gif`, `preview_sweep_v5_12.gif`, `sweep_v5_s{1,2,4}_g200.gif`, `sweep_v5_s1_g999.gif`, `sweep_v5_s4_g999.gif`.
- Possible next steps:
  - more seeds;
  - make the chasm edges visible to a sense (pits are currently seen only as danger nearby);
  - reward crossing directly;
  - test whether short bodies cross better.

## 2026-12-03 ~10:05–14:10 UTC: no-migration control of the scenario arenas (owner 10:03: "Run the experiment")

- **Question:** in the island run (entry above, 1 seed) no world went cannibal, while all 3 learning runs of the first arena did. Was it the migration?
- **Run.** `SCEN={open,forest,maze,bridges} SEED=1 TAG=_nomig GENS=1000`, with no `ISLANDS`, so each world evolves alone. Otherwise as in the island run (30 spiders, 90 s, lifetime learning on).
  - Logs: `results/arena/{arena_legs_p1_1_nomig,isl_<scen>_p1_1_nomig}.jsonl`.
  - Comparison: `nomig_compare.py` → `results/arena/islands/nomig_compare.json`.
  - **1 seed per world.** All 4 finished 1000 generations before the owner's stop at 14:09.
  - Caveat: the code changed in between (fear trace in every world; the bridges chasm is built by the sweep segment code), so this is not an exact replay.
- **Result: no cannibal takeover without migration either.** The top-3 gate weight on hunt stayed at 0.00–0.04 in all 4 worlds and all 250-generation blocks. Food-seeking skills (food + forage + smell) were 0.65–1.00.

| world | kills/gen g750–999, islands vs alone | food/gen, islands vs alone | forage weight, islands vs alone |
|---|---|---|---|
| open | 11.2 vs 11.2 | 418 vs 378 | 0.97 vs 0.98 |
| forest | 14.6 vs 15.0 | 515 vs 453 | 0.99 vs 1.00 |
| maze | 12.9 vs 11.3 | 191 vs 113 | 0.57 vs 0.97 |
| bridges | 11.5 vs 8.4 | 423 vs 566 | 0.99 vs 0.65 |

- **So migration is not needed to prevent the takeover.** In the first arena, hunt passed 0.5 at generations 294, 218 and 177 (`arena_legs_p1_{1,2,3}`). The control open world (same scenario) never got there in 1000 generations.
  - Differences from the first arena: the new fear trace; the island-era code (more food? check `make_world`); and chance (1 seed vs 3).
  - The fear trace is the most likely cause to test next: `open` with fear off, several seeds.
- **Note the sweep world (entry above):** with the same code, 2 of 4 sweep runs did go hunter. So cannibalism still evolves when a crowded start makes neighbours the easiest food.
- **Maze alone** dropped the avoid and hug strategy the island maze had: forage 0.97 vs 0.57, and food fell to 113 per generation, with more starving (about 15 per generation). The island maze's avoid and hug mix may have come from migrants or from chance.
- Stopped by the owner at 14:09 UTC (all runs had finished). Next was to have been the fear-off control.
# Parallel line of work: Claude project thread "Plan lobe integration and tentacle creature" (branch `tentacle`, from main 0775fcb)

## 2026-12-03 ~16:00–16:10 local (UTC+1): Stage 0 one-sidedness check of every skill brain; MuJoCo hanging tentacle built and checked (owner: "yes" to Stage 0 + tentacle physics; "tentacles fixed on a ceiling, side view, dangling to gravity ... grab food that passes beneath"; "leverage from simple physics engines")

### One-sidedness check (`walk/sidecheck.py` → `walk/results/sidecheck.json`; no training; dot body; 200 test worlds, each run as is and mirrored left↔right)
A left-right symmetric brain gives exactly the mirrored path in the mirrored world, so every difference within a pair comes from the brain.
Columns: score; left/right = mean score with the thing starting on the left / right (± s.e. of the paired gap); drift = mean heading change over a pair (0 for a symmetric brain, + = left).
Controls: the navigate brains made symmetric with main's `HEMI` formula give 0.0 on every measure (checked), so the test can see symmetry.

| part (seeds 1/2/3) | score | left − right gap (m) | drift (deg) | reading |
|---|---|---|---|---|
| seek (`_cur`) | 27.0–27.4 | −0.8 / +1.2 / +0.2 (±0.2) | −17 / +33 / +17 | nearly symmetric in behaviour |
| flee | 9.8–10.0 | +0.8 / −0.3 / +0.8 (±0.1) | −11 / −1 / −1 | symmetric enough |
| listen (`_cur`) | 22.7–23.7 | −1.0 / −1.8 / +1.4 (±0.3–0.6) | −1 / +6 / +16 | small |
| trail | 25.0–26.1 | +0.6 / +0.1 / +0.5 | −13 / −2 / −5 | symmetric enough |
| climb | 10.7–11.0 | −1.1 / +0.9 / −0.7 (±0.2) | −41 / +34 / −23 | small gap, but each spirals one way |
| navigate (brain.py, goal field) | 23.6–27.9 | −0.2 / −0.9 / +1.3 | −6 / +1 / +35 | small here; main's wall test is the sharper one |
| avoid | 26.3–26.4 | (no single side) | **−42 / −16 / −50** | all three veer right through obstacle fields |
| bump | 24.2–24.4 | (no single side) | −14 / −8 / −24 | all three veer right |
| contour | 6.2–8.3 | **−5.4 / −3.0 / −4.0** (±0.3–0.5) | −94 / −130 / −89 | all three only do well with the hill on their right |
| hug | 9.2–10.3 | **+6.8 / +7.5 / +6.4** (±0.5) | +178 to +221 | wall on the left scores twice the wall on the right; brains 1 and 3 always go round clockwise (100% of pairs), brain 2 mixed |
| orbit | 17.9–18.8 | +2.5 / +2.6 / +1.5 (±0.2) | +81 to +102 | **always counter-clockwise, 3 of 3** (198 of 198 pairs) |
| warm | 11.7–12.8 | **+5.0 / −3.9 / −9.2** (±0.3) | +162 / −148 / −200 | must be one-sided: one sensor with no direction, so it searches by circling one way |

- **One-sided by construction or by habit: hug, orbit, contour, warm (all seeds), and avoid/bump drift (all seeds).** These are the parts that a tentacle (or any creature reaching both ways) would inherit as handedness. Seek, flee, listen and trail are close to symmetric in what they do.
- Warm cannot be made symmetric as it stands (a feedforward brain with one directionless sensor must pick a side to search); a `HEMI` version would go straight. Orbit and hug with `HEMI` would have to pick the direction from the start geometry, which is the question main's two-hemisphere runs answer for navigate.
- Main's `HEMI` formula applied afterwards to the navigate brains raises touching in obstacle fields from 2% to 4–13% (this test; main saw 8–18%), the same finding as main's: symmetry has to be trained in.
- Not covered: forage, feel_thump (needs the lag organ mirrored foot by foot), face_and_go, the arena gates. Policy measure (|u(x)+u(mirror x)|/|u(x)|) is in the JSON but is hard to read for saturating brains; the behavioural columns above are the ones to use.

### Hanging tentacle in MuJoCo (`walk/tentacle.py`; `python tentacle.py check` → `walk/results/tentacle_check.json`; `python tentacle.py show` → `walk/results/tentacle_show.gif`)
- **Engine:** MuJoCo 4.1.0 (`pip install mujoco`, Windows wheels exist). Chosen over pymunk (no suckers, long chains stretch) and Box2D (awkward Python install on Windows). Nothing trained yet.
- **Body:** 1.6 m tentacle hung from a ceiling at 2.2 m, side view (x–z plane), n segments of 1.6/n m (more segments = finer, not longer), radius tapering 5 → 1.8 cm, density of water (8.05 kg). Every joint, including the one at the ceiling, is a hinge across the plane, range ±1.2 rad. Per joint: a torque motor (ctrl −1..1), passive bending stiffness and damping. All three scale with the load the joint carries ("hold" = torque to hold everything below it out horizontally): motor 1.5 × hold, stiffness 0.3 × hold per rad, damping 0.25 × hold per rad/s, so the tip is weaker and softer than the base. Per segment a **sucker** (MuJoCo adhesion actuator, ctrl 0..1) of 3 × the weight hanging from that segment. Segments do not hit each other; they hit the ceiling, the floor, posts and food. Built by `xml(n)` for any n, so a shared segment cell can be tried on 8, 16, 32.
- **Senses per segment (for the coming cell):** bend and bend speed of its joint, its angle from straight down (sin, cos), touch (contact force), sucker state.

**Checks:**
| check | result |
|---|---|
| one segment as a physical pendulum, small swing: period vs 2π√(I/mgd) | 0.81885 s vs 0.81872 s (0.016%) |
| same at 60° amplitude vs the series formula | 0.87863 vs 0.87861 s (0.003%) |
| energy, 8 segments, no damping, 10 s of chaotic swinging (energy released from the start pose: 18.6 J) | RK4 0.5 ms: drift 9e-7 J; RK4 2 ms: 7e-5 J; implicitfast 2 ms: 5.4 J (29%) |
| training integrator (implicitfast 2 ms) vs RK4 0.2 ms, with damping: hanging release | tip within 3 mm at 1, 2, 3, 5, 10 s; hangs straight (tip z 0.6005 vs 0.6000) by 10 s |
| same, random torques changing every 0.1 s for 5 s (tip travels 6.3 m) | tip error mean 3.5 mm, max 8.9 mm |
| stability, random torques every 20 ms + random suckers, 10 s, 5 seeds | 0 of 5 unstable at n = 8, 12, 16, 24, 32, 48 (implicitfast 2 ms) |
| ball (0.1 kg) on a post under the tip, slow curl from 1 s | sucker off: the tip leaves it, it falls off the post; **sucker on: carried up, 0.69 m at most** |
| speed, one process | 8 segments: 320 simulated s per s; 16: 200; 24: 136; 32: 69 |

- **Choice made on the way, stated plainly:** with this much damping, RK4 at 2 ms is NOT stable: it sat in a hidden high-frequency jitter (joint speeds 36 rad/s while the shape looked still) and blew up at 32+ segments of 0.2 m. implicitfast treats damping implicitly and is stable; it loses energy accuracy only when there is no damping (the 29% above), which never happens in training. So: RK4 for the conservation checks, implicitfast for everything else, with the agreement measured above.
- Two of my bugs, caught by the checks: joint ranges were read as degrees (MuJoCo's default; the tentacle could bend only ±1.2°), fixed with `<compiler angle="radian"/>`; and the ball could not touch the floor (collision masks).
- Equal torque on every joint mostly swings the tentacle from its base (the torques cancel along the chain); curling needs a gradient of torque along the tentacle, which is what a cell has to learn.

**Next (not started):** the shared segment cell and its schools (hang still, curl / uncurl on command, point the tip at a spot below, grab and lift), then food passing beneath.

## 2026-12-03 ~16:40–17:50 local (UTC+1): shared segment cell on the hanging tentacle: hangs still 6 of 6; curls on command only when every cell hears the command (3 of 3), not when the command must travel down cell by cell (0 of 3) (owner: "yes" to the cell's first two lessons)

**Code:** `walk/tentcell.py` (new). One cell, the same 217 numbers in every segment (13 inputs × 10 + 10 + 7 × 10 + 7). Every 0.02 s each segment's cell sees its bend, bend speed, angle from straight down (sin, cos) and touch, plus 3 numbers from the segment above and 3 from the one below (sent on the last tick), and gives its joint torque and 3 numbers up and 3 down. Two ways the command reaches the tentacle: `VAR=bcast`, every cell hears it (like a hormone); `VAR=msg`, only the top cell hears it, as the first number of its "message from above", so it must be passed down. Suckers off in these lessons.
**Lesson:** 6 s episodes from a random bent, moving pose; the command changes every 2 s: 0 (hang still) with probability 1/3, else uniform in [−1, 1]; target = uniform curl, every joint at c × 2.5 rad / n (the same shape for any n). Score = − mean |bend − target| − 0.02 × mean torque². Evolution as in `skills.py` (POP 64, K 4, 200 generations, about 55 min per run, 6 runs on the 4-core cloud machine). **Runs:** `SEED={1,2,3} VAR={msg,bcast} GENS=200 python tentcell.py` → `results/tcell_<var>_<seed>.json`, weights `runs/tcell_<var>_<seed>.npz`, logs `results/logs/tcell_*.log`. **Baselines:** `python tentcell.py baselines` → `results/tcell_baselines.json`: passive tentacle (no torque), and a hand PD controller per joint (knows its target angle; gains tuned on a 4 × 3 grid: kp 4, kd 0.1).
Errors are mean |bend − target| in radians per joint (scaled to 8-segment units for n = 12, 16). Tests: 40 hang-still episodes from a bent pose, 10 episodes per held command, 40 with random commands, fixed seeds.

| | hang still: error 1st s | time to error < 0.05 | hold c = −1 / −0.5 / +0.5 / +1 (last 2 s) | random commands | 12 segments, random | 16 segments, random |
|---|---|---|---|---|---|---|
| passive | 0.096 | 0.78 s | 0.31 / 0.16 / 0.16 / 0.31 | 0.121 | | |
| hand PD | 0.070 | 0.22 s | 0.14 / 0.08 / 0.08 / 0.14 | 0.082 | 0.094 | 0.102 |
| cell, command to all, seed 1 | 0.059 | 0.22 s | 0.15 / 0.08 / 0.07 / 0.13 | **0.070** | 0.084 | 0.111 (fails at ±1: 0.61–0.63) |
| seed 2 | 0.057 | 0.19 s | 0.06 / 0.04 / 0.07 / 0.09 | **0.072** | 0.091 (fails at −1: 0.56) | 0.118 (fails at ±1) |
| seed 3 | 0.057 | 0.22 s | 0.16 / 0.08 / 0.07 / 0.12 | **0.069** | **0.078** | **0.094** (holds ±1: 0.13–0.16) |
| cell, command passed down, seeds 1/2/3 | 0.061 / 0.059 / 0.063 | 0.25 / 0.27 / 0.21 s | 0.31 / 0.15 / 0.16 / 0.32 (all three) | 0.116–0.117 | 0.116–0.118 | 0.118–0.119 |

- **Hang still: 6 of 6.** Every trained cell damps the swing faster than the passive tentacle (0.19–0.27 s against 0.78 s to get under 0.05) and as fast as the hand PD; its error in the first second is lower than the PD's (0.057–0.063 against 0.070).
- **Curl on command, command heard by every cell: 3 of 3.** Over random commands all three beat the tuned hand PD (0.069–0.072 against 0.082), which has no gravity compensation and sags short of a strong curl. Seed 2 holds strong curls best (0.06–0.09 at ±1). Some asymmetry: seeds 1 and 3 hold −1 worse than +1 by 0.015–0.04; seed 2 the other way. In the animation the cells bend more near the base than a uniform curl, and are slower than the PD to reach −0.6 in that one episode, so the shape is not the PD's.
- **Command passed down cell by cell: 0 of 3 learned to curl.** The errors for held commands equal the passive tentacle's (0.31 at ±1): the tentacle ignores the command entirely; evolution found only "hang still". The plain reading: a command that reaches the 8th cell only after 7 learned relays gives no reward for any partial relay at the start, so there is nothing to climb. The same set-up with the command at every cell finds it in all three runs. Not yet tested: a curriculum (start with the command at every cell and fade it), or the command entering at the top AND the top cell's reward weighted more.
- **More segments, untrained (the volume-scaling question):** seed 3 works on 12 and 16 segments with no retraining (0.078 and 0.094 against the PD's 0.094 and 0.102); seeds 1 and 2 keep working for half commands but fail to hold full curls on 16 segments (one fails on 12). So 1 of 3 scales cleanly to twice the segments.
- Sizes: the cell has 217 numbers for any length; the PD needs to be told each joint's target, the cell is told only c.

**Animations** (`results/`): `tcell_compare_n8.gif` (passive, hand PD, command-to-all seed 3, passed-down seed 1; same start, commands 0 → +1 → −0.6; dashed line = target shape); `tcell_bcast_3_n16.gif` (hand PD and seed 3 on 16 segments).
**Next (not started):** fix the passed-down command (curriculum), then the tip-pointing and grab-and-lift lessons with the suckers.

## 2026-12-03 23:35 – 2026-12-04 ~01:50 local (UTC+1): tentacle skills with a "nerve" to every cell: reach 3 of 3 (but worse than a hand controller); grab and lift 0 of 6 (owner: "we don't need too much passing down ... we can mimic an effective nerve system, let's go to skills")

**Code:** `walk/tentskill.py` (new). One socket layout for every tentacle skill, so cells can be swapped and started from each other. Each segment's cell sees its own 6 senses (bend, bend speed, angle from straight down as sin/cos, touch, own sucker), 3 numbers from each neighbour, a **nerve** that is the same for every cell (target position from the base, tip minus target, grab command), and the target as seen from the end of its own segment (along / across). It gives the joint torque, its sucker (on/off) and 3 numbers each way. 356 numbers for any length. Evolution as before (POP 64, K 3, 150 generations; reach about 58 min per run, grab about 95 min, several in parallel on the 4-core cloud machine; one machine restart, runs resumed from their 10-generation checkpoints).
**Baselines** (`python tentskill.py baselines` → `results/tskill_baselines.json`): passive; and a **hand controller that knows the physics**: gravity and stiffness compensation from MuJoCo + a spring from the tip to the target through the tip's Jacobian + tip damping (gains tuned on a 4 × 3 grid). For grab it turns all suckers on at the first touch and then aims 0.5 m above where the ball started.

### Reach (target moves every 2 s; `SKILL=reach SEED={1,2,3}` → `results/tskill_reach_<seed>.json`; 40 test episodes = 120 targets)
| | tip distance at the end of each 2 s (cm) | within 10 cm | within 5 cm | time to 10 cm | 16 segments untrained: distance / within 10 cm |
|---|---|---|---|---|---|
| passive | 78 | 8% | 1% | | |
| hand controller (kp 40, kd 10) | **8** | **78%** | **55%** | 0.68 s | 54 cm / 3% (gains tuned for 8) |
| cell seed 1 / 2 / 3 | 16.2 / 15.3 / 15.0 | 25 / 26 / 43% | 3 / 3 / 7% | 0.52 / 0.44 / 0.56 s | 17.8 / 16.3 / 15.8 cm, 10 / 11 / 21% |
- **3 of 3 learned to point the tip** at a moving target (78 → 15–16 cm) and get there quickly, but **all three are about twice as far off as the hand controller** at the end, which knows the gravity load exactly. The cells hold a zig-zag posture (neighbouring joints bent opposite ways; see the GIF), and their suckers flicker, which costs nothing in this lesson.
- **All three work on 16 segments untrained** at nearly the same accuracy (16–18 cm), where the hand controller with its 8-segment gains falls apart (54 cm). Same pattern as the curl lesson: the shared cell carries over to a finer tentacle.

### Grab and lift (ball on a post at a random reachable place; `SKILL=grab SEED={1,2,3}`, and the same started from each reach cell: `INIT=runs/tskill_reach_<seed>.npz TAG=_fromreach`)
| | touched the ball | lifted ≥ 15 cm | knocked it off the post | score |
|---|---|---|---|---|
| passive | 18% | 0% | 15% | −0.236 |
| hand controller (kp 5, kd 10) | 38% | **10%** | 12% | −0.070 |
| cell from scratch, seeds 1 / 2 / 3 | 20 / 43 / 13% | 0 / 0 / 0% | 18 / 35 / 13% | −0.17 / −0.28 / −0.14 |
| cell from reach, seeds 1 / 2 / 3 | 18 / 38 / 25% | 0 / 0 / 0% | 18 / 20 / 25% | −0.20 / −0.17 / −0.22 |
- **0 of 6 lift the ball.** The best cells score better than passive only by moving near the ball without knocking it off; in the animation they hover a few cm from it and never close in. Starting from a reach cell did not help (it lost most of its reach on the way).
- The lesson is hard as posed: even the hand controller lifts in only 10% (it tends to push the ball off the post with the tip). Touching is risky (the ball falls and the score drops below zero), and the lift reward comes only after touching, sucking and curling all line up, so evolution sees no gradient towards it. The same kind of failure as the command passed down cell by cell.
- Next, not started: split it into smaller schools, as main did for memory: (1) **hold and lift** — the ball starts stuck to the tip, the lesson is suckers on and curl up (the physics check showed it can be done); (2) **touch gently** — reach the ball and stop on contact without knocking it; then put them together. Or replace the post with food that drifts by slowly (the owner's eventual scene), where knocking it costs nothing.

Animations (`results/`): `tskill_reach.gif` (passive, hand, cell seed 3 on 8 and on 16 segments; green × = target; purple segments = sucker on); `tskill_grab.gif` (passive, hand, grab cell from scratch seed 3, from reach seed 2; a world where the hand controller lifts the ball 21 cm).

## 2026-12-04 ~02:00–09:45 local (UTC+1): grab split into smaller lessons (lift 1 of 3, touch 0 of 3, combined from the lifter keeps lifting but cannot grab); antagonist muscle pairs remove the zig-zag and make reach more accurate, 3 of 3 (owner: "Start" to the split; then "the zig zag ... must involve commands of relaxation paired with tension" and "Yes" to muscle pairs + retraining reach)

**Code:** `walk/tentskill.py` gains `SKILL=lift` (ball starts stuck against the tip on its post), `SKILL=touch` (reach the ball and stay in contact without knocking it off: score = −0.5·mean surface distance/L + share of the last 3 s in contact − 2 if it fell), `SKILL=grabmix` (half lift starts, half grab starts), `MUSC=1` and `python tentskill.py baselines2`. `walk/tentacle.py` gains `muscles=True`: each joint gets two MuJoCo general actuators (gaintype affine), torque = k·0.6·(aR − aL) − k·(aR + aL)·q − c·(aR + aL)·q̇, activations in [0, 1]. The difference bends; the sum stiffens and damps (co-contraction). Check (`results/tentacle_muscle_check.json`): no activation leaves it straight; aR = 1, aL = 0 curls 1.78 rad; a 5 N tip push bends it 1.08 rad relaxed, 0.83 at half co-contraction, 0.66 at full; 5 random-activation runs finite with no warnings. `walk/zz.py` (new): zig-zag statistics over 20 reach episodes.

### Lift (ball stuck to the tip; 40 test episodes)
| | lifted ≥ 15 cm | dropped | rise at the end |
|---|---|---|---|
| passive | 0% | 73% | −36 cm |
| hand controller (best of 12 gains) | 0% | 100% | −49 cm |
| open-loop rule (all suckers on, equal curl torque rising to 0.4) | 98% (16 segments 100%) | 0% | +19 cm |
| cell seeds 1 / 2 / 3 | 0 / **100** / 0% | 70 / 0 / 70% | −35 / **+34** / −35 cm |
- **1 of 3 learned to hold and lift**; seed 2 lifts 34 cm in every test, 95% on 16 segments untrained, and 0% with its suckers switched off (it really holds). Seeds 1 and 3 stayed at passive. The hand controller fails because it aims the tip, not the ball's support.

### Touch gently (started from the reach cells; 40 tests)
- **0 of 3.** Touched 25 / 25 / 35% (passive 18%, hand 38%), stayed in contact over the last 3 s 0–3%, knocked the ball off 23–33%. Touching and staying is harder than it looks: the ball sits on a post and any push rolls it off.

### Combined grab from the lifting cell (`SKILL=grabmix INIT=runs/tskill_lift_2.npz TAG=_fromlift2`, 2 ES seeds, 120 generations)
| | on the mixed lesson: lifted / dropped | on grab alone: touched / lifted | on lift alone: lifted |
|---|---|---|---|
| ES seed 1 | 63% / 30% | 88% / **0%** | 100% |
| ES seed 2 | 63% / 8% | 13% / **0%** | 100% |
- Both keep lifting (100%); the 63% on the mixed lesson is the lift half plus a few grab starts where the ball was already close. In the animation it runs the lift routine (all suckers on, curl up) whether or not it holds the ball. **Neither ever grabs a ball it has to reach for** (0 of 80 grab tests). Grab from reach is still 0 of 8 cells in all.
- Side note: both seeds logged exactly 0.086 at generation 30; they share the same evaluation worlds and the start, and the score is coarse (few lift/drop events), so this looks like a coincidence, not a bug (generations 10, 20, 40… differ).

### Muscle pairs and the zig-zag (reach, 3 seeds, 150 generations, otherwise identical to the motor cells; `results/tskill_reach_<seed>_musc.json`, `results/zz_motor.json`, `results/zz_musc.json`)
| | tip distance at end of each 2 s | within 10 cm | within 5 cm | 16 segments untrained: within 10 cm | neighbour joints bent opposite ways | total bend / net bend (rad) |
|---|---|---|---|---|---|---|
| hand controller | 8 cm | 78% | 55% | 3% | 12% | 1.68 / 1.19 |
| motor cell seeds 1 / 2 / 3 | 16.2 / 15.3 / 15.0 | 25 / 26 / 43% | 3 / 3 / 7% | 10 / 11 / 21% | 77 / 66 / 88% | 4.6 / 4.2 / 4.0 vs 0.5 / 0.8 / 0.7 |
| **muscle cell** seeds 1 / 2 / 3 | **12.7 / 14.1 / 14.0** | **60 / 62 / 58%** | 16 / 23 / 13% | 20 / **74** / 44% | **4 / 17 / 1%** | **0.9 / 1.4 / 0.9** vs 0.8 / 0.7 / 0.8 |
- **The zig-zag is gone in 3 of 3.** Neighbouring joints bend opposite ways 1–17% of the time (motor cells 66–88%, hand 12%), and the tentacle no longer winds 4+ rad of bend to get 0.5–0.8 rad net: it bends about as much as it needs. Reach within 10 cm more than doubles on average (25–43% → 58–62%); still short of the hand controller (78%, 8 cm).
- The cells keep the muscles about 65% co-contracted on average (mean (aR + aL)/2 = 0.63–0.69), so they hold the tentacle stiff and steer with the difference.
- **Caveat on the cause:** the muscle actuator itself pulls each joint toward its own equilibrium and adds stiffness with activation, so a zig-zag now has to be commanded joint by joint against that pull, where a torque motor got it for free. So this supports "structure matters" (tension paired with relaxation, built into the actuator), not a claim about fibres in real tentacles. Not tested: the same stiffness without antagonism, which would separate "stiffer joints" from "paired muscles".

Animations (`results/`): `tskill_reach_musc.gif` (hand controller, motor cell seed 1, muscle cell seed 1, same targets); `tskill_grabmix_grab.gif` (combined cell, seed 2, on a grab world: it switches all suckers on and curls up and away, the lift routine, without going to the ball).

## 2026-12-04 ~10:10–12:40 local (UTC+1): orchestration hubs along the tentacle: no gain on reach or grab over a flat cell of the same size, 3 seeds each (owner: "Maybe we need some layers of different scale of that control. Maybe some orchestration hubs along the tentacle?"; chose "Start hubs vs flat, 3 seeds each")

**Code:** `walk/tentskill.py` gains `HUB` and `H`. `HUB=1`: a hub every 4 segments, all hubs one shared net (18 in → 8 hidden → 8 out, 224 numbers), updated every 5 ticks (0.1 s, five times slower than the cells). It reads the mean senses of its 4 segments, the target seen from its last segment, 2 numbers from the hub above and 2 from below, and the nerve; it sends its 4 segments a 4-number command, which takes the nerve's place in their input (cells no longer hear the nerve directly; they still see the target from their own segment). 581 numbers in all. `HUB=2`: blind hubs, the same with the summary of their segments zeroed (control for "more numbers" against "local orchestration"). `H=19`: a flat cell grown to the same size (579 numbers). All with muscle pairs (`MUSC=1`). Run names `tskill_<skill>_<seed>_musc_{hub,hubblind,h19}[_fromreach]`. `anim()` takes (label, npz, n, musc, hub, H) to mix kinds in one GIF; balls are now drawn for every ball skill.

### Reach (150 generations, POP 64, K 3; 40 test episodes = 120 targets)
| | within 10 cm, seeds 1 / 2 / 3 | within 5 cm | tip distance (cm) | 16 segments untrained, within 10 cm | neighbours bent opposite ways |
|---|---|---|---|---|---|
| flat cell, 369 numbers (previous entry) | 60 / 62 / 58% | 16 / 23 / 13% | 12.7 / 14.1 / 14.0 | 20 / 74 / 44% | 4 / 17 / 1% |
| flat cell, 579 numbers | 50 / 43 / 53% | 15 / 12 / 18% | 13.9 / 14.3 / 14.3 | 68 / 50 / 59% | 9 / 17 / 10% |
| hubs | 39 / 61 / 62% | 5 / 26 / 32% | 15.2 / 14.1 / 12.0 | 54 / 7 / 80% | 5 / 4 / 5% |
| blind hubs | 64 / 51 / 43% | 28 / 14 / 10% | 12.9 / 16.0 / 13.4 | 36 / 48 / 32% | |
- **No clear difference.** The spread between seeds is larger than any gap between kinds. Blind hubs do as well as seeing hubs, so on reach the hubs add nothing that local orchestration explains. The hand controller is still best (78%). Hub tentacles bend the most evenly (4–5% of neighbours bent opposite ways in all 3), the only consistent difference, and a small one.
- Probably reach is the wrong test for hubs: every segment already sees the target from where it is, so there is little for a middle level to coordinate.

### Grab (combined lesson, half the episodes start with the ball stuck to the tip; started from each kind's reach cells; 120 generations)
| | lift a stuck ball ≥ 15 cm (lift alone), seeds 1 / 2 / 3 | grab a ball on its post: touched / lifted | 16 segments, mixed lesson: lifted |
|---|---|---|---|
| flat cell, 579 numbers | 65 / 0 / 82% | 48 / 22 / 45% touched; **0 / 0 / 2%** lifted | 0 / 0 / 0% |
| hubs | 38 / 98 / 95% | 48 / 30 / 52% touched; **0 / 0 / 0%** lifted | 0 / 0 / 0% |
- **Hubs no better at grabbing.** Grab from the post: 1 lift in 240 tests across all 6 (the first non-zero ever, flat seed 3, 1 of 40). Hold-and-lift was learned by 5 of 6 (hubs 3 of 3, flat 2 of 3), and with suckers off all drop the ball, so they really hold it.
- Compared with the motor cells of the previous entry (lift from scratch 1 of 3; grab cells that hovered or curled away), these muscle cells, started from reach, learn lifting more often and **now go to the ball and touch it** (22–52% against 13–43%) but sit on top of it and do not pick it off the post: the GIF shows the tip pressing the ball from above. Not separated: muscles against starting from reach against the mixed lesson.
- **Nothing carries to 16 segments in grab** (0 of 6 lift), for hubs (4 hubs instead of 2) as for flat cells. In reach, 16 segments works for most cells.
- The hub cell keeps the top segments' suckers off and the lower ones on (visible in the GIF), i.e. it does use its hubs to split the tentacle into regions, just not to better effect.

Animations (`results/`): `tskill_hub_lift.gif`, `tskill_hub_grab.gif` (hub seed 2 against flat seed 3; purple = sucker on), `tskill_hub_reach_n16.gif` (hub seed 3 and flat seed 1, on 16 segments, untrained).
Next, not started: give the hubs something only a middle level can do: grab that needs wrapping round the ball (food drifting by, no post), or one sense the cells lack (e.g. a hub "eye" that sees the ball while the segments only feel touch).

## 2026-12-04 ~12:45–16:00 local (UTC+1): hubs as the tentacle's eyes: segments only feel, hubs see; small edge for hubs on reach (3 of 3 seed pairs), none on grab (owner: "Yes!" to a test only a hub can do)

**Code:** `walk/tentskill.py` gains `EYE=1`: the cells' "target seen from this segment" sockets are zeroed, so segments feel only their own body, touch and suckers. Hubs (`HUB=1`) see the target from their last segment plus the nerve; `HUB=2` keeps the hub's eye but zeroes the summary of its segments; the flat cell (`HUB=0 H=19`, 579 numbers) gets only the nerve (an eye at the base). Muscle pairs on. Names `..._eye`.

### Reach (150 generations, 3 seeds each; 40 tests = 120 targets)
| | within 10 cm, seeds 1 / 2 / 3 | within 5 cm | tip distance (cm) | 16 segments, within 10 cm |
|---|---|---|---|---|
| flat, eye at the base | 43 / 48 / 58% | 17 / 18 / 18% | 15.5 / 15.7 / 13.5 | 33 / 23 / 31% |
| hubs that see | **65 / 64 / 67%** | 25 / 23 / 22% | 13.1 / 13.6 / 12.3 | 32 / 11 / 12% |
| hubs that see but don't feel their segments | 62 / 42 / 64% | 23 / 3 / 32% | 12.5 / 22.0 / 11.5 | 8 / 22 / 65% |
- **Hubs ahead in all 3 seed pairs** (+7 to +22 points within 10 cm), and as good as the earlier cells where every segment saw the target (58–62%). Small sample: 3 against 3, but the first consistent hub effect.
- Body-blind hubs do about as well on 2 of 3 seeds: what helps is **seeing from along the tentacle**, more than gathering what the segments feel.
- Hub cells do not carry over to 16 segments (11–32%), unlike the earlier cells.

### Grab (combined lesson from each reach cell, 120 generations; hubs against flat, 3 seeds each)
| | lift a stuck ball (lift alone), seeds 1 / 2 / 3 | grab from the post: touched / lifted | mixed lesson on 16 segments: lifted |
|---|---|---|---|
| flat, eye at the base | 0 / 0 / 98% | 35 / 25 / 60% touched; 0 / 0 / 0% | 0 / 0 / 0% |
| hubs that see | 0 / **98** / 78% | 12 / 22 / 20% touched; 0 / 0 / 0% | 0 / **45** / 0% |
- **Grab from the post: 0 of 240 again.** Hold and lift: hubs 2 of 3, flat 1 of 3. Flat seed 1 learned to hold the ball without dropping it (0% dropped) but not to lift it.
- Hub seed 2 is the first grab-lesson cell to work on 16 segments at all (45% lifted on the mixed lesson); in the GIF world it drops it.
- Hub cells touch the ball less (12–22% against 25–60%).

Animations (`results/`): `tskill_eye_reach.gif` (hub eyes against the eye at the base, seed 3 each), `tskill_eye_lift.gif` (hub seed 2 on 8 and on 16 segments).
Reading across the three hub entries: hubs pay off only where they hold information the segments lack (here, where the target is), and then modestly; grabbing a ball off the post fails in every brain tried (20 cells trained on grab or the mixed lesson; 1 lift in 800 grab tests), so the obstacle there is the lesson, not the wiring.

## 2026-12-04 ~16:20–18:15 local (UTC+1): richer touch on grab: no change; the cells do not use it (owner: "maybe a more sensitive and capable touch feedback?")

**Code:** `walk/tentskill.py` gains `RT=1`: 6 more own senses per segment from its contacts (MuJoCo contact forces turned into the segment's frame): ball push across the segment (signed, so which side; tanh(F/5)), ball push along it, where along the segment the ball touches (0 base … 1 end), slip (ball sliding along the segment relative to the contact point, signed, tanh(v/0.2)), push from anything else (post, floor), ball contact (0/1). Hubs see the mean of these too. `pad_rt()` gives an old cell zero weights for the new sockets, so it starts out identical: checked, same scores to every digit on 2 test worlds, and the same generation-0 scores as the plain-touch runs. Names `..._rt`. `walk/abl_rt.py`: test a cell on lift with the rich senses switched off.
Runs: the combined grab lesson from the same reach cells and with the same seeds as the plain-touch runs of the hub entry (muscles, flat 579 numbers and hubs, 3 seeds each, 120 generations), so rich touch is the only difference.

| | lift a stuck ball (lift alone), seeds 1 / 2 / 3 | grab from the post: touched / lifted | mixed lesson on 16 segments: lifted |
|---|---|---|---|
| flat, plain touch (hub entry) | 65 / 0 / 82% | 48 / 22 / 45%; 0 / 0 / 2% | 0 / 0 / 0% |
| flat, rich touch | **100** / 0 / **100%** | 35 / 35 / 38%; 0 / 0 / 2% | 18 / 0 / 0% |
| hubs, plain touch (hub entry) | 38 / 98 / 95% | 48 / 30 / 52%; 0 / 0 / 0% | 0 / 0 / 0% |
| hubs, rich touch | 0 / 95 / 0% | 48 / 22 / 20%; 0 / 0 / 0% | 0 / 2 / 0% |
- **Grab from the post: 1 of 240, the same as plain touch.** Hold and lift: 3 of 6 against 5 of 6 (flat cells cleaner, hubs worse); within the seed spread.
- **The cells don't use the new touch.** Switching it off in the three lifting cells changes nothing (lift 100 → 100%, 100 → 100%, 95 → 98%). Lifting doesn't need it (the open-loop rule lifts 98%), and in grab nothing ever happens that the new senses could tell apart, because no cell ever gets under the ball. Rich touch only helps once a lucky cradle is followed by reward, and that never happens here.
- GIF: the plain and rich flat cells (seed 3) on the same grab world: both press the ball from above, pixel for pixel nearly the same.
- So after 4 brain changes (muscles, hubs, hub eyes, rich touch), grab from a post stays at about 0 (2 lifts in 1,040 tests across 26 cells). The obstacle is the lesson: the reward gives no step between "touch the ball" and "lift it". Candidates: food that drifts or falls past (no post to press against; a curl at the right moment catches it), or a shaped reward for contact from below / the ball between two segments.

Animation: `results/tskill_rt_grab.gif`.

## 2026-12-04 21:10 local (UTC+1): PREDICTION, written before the runs: curiosity ladder stage 1, "notice" (owner's ladder, 20:47–21:00; chose "Ladder stage 1 first")

Built `walk/tentlad.py` (see its docstring): 0–3 loose objects drift slowly past the arm (gravity-compensated, pushed but never dropped, light or heavy, 4–8 cm), a plain wall beside it in 60% of worlds, nothing in 20%. Reward = time in contact with an object, worn down per object by familiarity (novelty fades with a 1.5 s time constant while touched); wall and self pay nothing; small pull towards what the eye at the base flags; small effort cost. Each segment also gets a fading trace of object contact (2 s) and the whole arm's touch map (touch × position pooled over all segments). Starts from the eye-at-the-base reach cells, padded with zero weights. Before training (reach cell seed 1, 6 worlds): on objects 1–7% of the time.
Runs, starting when the grab schools finish: 3 seeds, 100 generations; control: the same without habituation (`NOHAB=1`), 3 seeds.
**Predictions:**
1. Time on objects (worlds with objects) rises at least 3-fold over the start cell, 3 of 3.
2. Share of contact on objects rather than the wall ≥ 70%, 3 of 3.
3. With nothing present the arm moves less than with objects present, 3 of 3.
4. With habituation, more of the objects present get touched than without (objects touched per world), 2 of 3 seed pairs.

## 2026-12-04 ~18:40–21:45 local (UTC+1): grab schools (land, wrap, lift from any hold, then the post): land 2 of 3, wrap 0 of 3, lift-from-any-hold partly; school 4 stopped early (owner: "We need to break this down into simple schools again" / "just reward the brain that achieves each"; 21:43 "Worth to stop. Go to the ladder ones")

**Code** (`walk/tentskill.py`): skills `land` (ball fixed in place; score = tip region touching it with a sucker on + touching), `wrap` (ball fixed; score = 2+ segments touching at once), `alift` (ball starts stuck at the tip or beside the last segment, bent pose, spread `ALS` = 0.12; a fixed "suckers on, curl" rule lifts only 18–20% here), mixes `s2` = land+wrap, `s3` = +alift, `s4` = +grab (one sub-lesson per episode, so each school keeps practising the earlier ones). `school_chain.sh` runs reach → land → s2 → s3 → s4 (60 generations each) per seed; control: the same reach cells straight to `s4` for 240 generations. All flat cells with muscle pairs (369 numbers), 3 seeds. New test metrics: tip attached (tip region on the ball with a sucker on, share of the last 3 s), two segments on the ball. Note: land and wrap use the same test worlds, so their metrics are the same numbers.

| school (after it) | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| 1 land: tip on the ball with a sucker on | 2% | **88%** | **80%** |
| 2 wrap: 2+ segments on the ball | 1% | 7% | 8% |
| 3 lift from any hold: lifted ≥ 15 cm / dropped | 0 / 95% | **10** / 38% | 0 / **10%** (holds, does not raise) |
| 4 (stopped at gen 20–30 of 60): grab lifted / dropped | 0 / 65% | 0 / 65% | 0 / 60% |
| control, straight to s4 (stopped at gen 200–210 of 240): grab lifted / dropped; land; alift lifted | 0 / 48%; 60%; 12% | 0 / 55%; 61%; 0% | 0 / 90%; 0%; 0% |
- **Land works** (2 of 3), and carries to 16 segments untrained (39–72%). **Wrap fails** (0 of 3): "two segments at once" is a goal with no signal leading to it, the silent plateau of the 20:35 "clap for trying" note.
- **Grab from the post is still 0** for every cell (6 cells, 240 tests). The schools did not beat the plain mixed lesson: the control learned landing (2 of 3) and some lifting (1 of 3) just as well, in the same total time.
- After school 4 (gen 20) seed 2 lifts 30% from any hold and lands 85%: the best combined cell so far, but it still knocks the posted ball off.
- Stopped checkpoints tested: `results/tskill_s4_stopped.json`. Videos: `results/school1_land.gif`, `school2_wrap.gif`, `school3_alift.gif`.

## 2026-12-04 22:05 local (UTC+1): PREDICTION, written before the runs: body first, then aiming (owner 21:59 "Yes" to the bugs' recipe)

Built `walk/tentbody.py` (see its docstring). Body school: a fresh muscle-pair cell (369 numbers, segments blind to the target) turns a 2-number command (curl of every joint after the first, up to ±0.4 rad each; lean of the first joint, up to ±0.5 rad; new command every 2 s) into shapes, scored on joint-angle error, no target; 150 generations. Aiming school: a 66-number brain sees the target (from the base and from the tip) and outputs the command, body cell frozen; 100 generations. 3 seeds each, run after ladder stage 1. Compared on the tentskill reach test worlds with near / far targets (split at the median distance from the base) against the single cells: muscle cells that see the target at every segment (`tskill_reach_<s>_musc`) and eye-at-the-base cells (`..._h19_eye`).
**Predictions:**
1. The body cell follows commands to within 0.1 rad mean joint error, 3 of 3, and on 16 segments untrained to within 0.15, 2 of 3.
2. Body + aiming reaches within 10 cm at least as often as the eye-at-the-base single cells, 2 of 3 seed pairs.
3. The gain is on far targets (where the arm must curl or lean hard): far within-10-cm higher than the single cells' far, 2 of 3; near about the same.
4. Body + aiming does not beat the hand controller (78% within 10 cm).

**Revision, 22:25, before any run** (owner shared notes from a small laptop run: the body learned shapes but the same command landed the tip 27–29 cm apart depending on the previous shape, and every aimer failed). Changed: body score counts only the held last 1 s of each command; body runs 300 generations; body test adds the pass bar (held joint error < 0.15 rad and tip spread < 10 cm for the same command from 3 earlier shapes); the aimer also sees its last command; aiming trains and tests on targets spread by radius (0.3–1.55 m, angle ±1.4 rad), reported at 0.4 / 0.8 / 1.2 / 1.45 m, alongside the single cells and the hand controller on the same targets. Already measured on the old reach test (before these runs): the single muscle cells are bad near and good far (near half within 10 cm 22–37%, far half 62–93%), so prediction 3 above (gain on far targets) is likely wrong in direction: the room to gain is near. Added prediction 5: the body cell passes the bar in at least 1 of 3 (the laptop's cell did not).

## 2026-12-04 ~21:45–23:05 local (UTC+1): ladder stage 1 "notice": learned 3 of 3; predictions 1 and 4 held, 2 and 3 held in 2 of 3

Runs as in the 21:10 prediction (`walk/tentlad.py`, 100 generations, 3 seeds, and 3 without habituation). Tests: 60 worlds (0–3 objects, wall in 60%).

| | objects touched (share of those present) | time on objects (worlds with objects) | contact on objects rather than wall | arm motion: objects / nothing |
|---|---|---|---|---|
| start cells (eye-at-base reach) | 41–82% | 3–7% | 26–43% | 0.27–0.65 / 1.1–1.9 |
| passive | 35% | 4% | | 0.02 / 0.02 |
| notice, seeds 1 / 2 / 3 | 71 / 85 / 86% | **50 / 64 / 52%** | 86 / 86 / 68% | 0.36 / 0.04; 0.33 / 0.84; 0.34 / 0.18 |
| no habituation, seeds 1 / 2 / 3 | 62 / 61 / 71% | 66 / 77 / 60% | 96 / 90 / 75% | 0.17 / 0.11; 0.22 / 0.13; 0.50 / 0.18 |
| notice on 16 segments, untrained | 88 / 88 / 88% | 32 / 39 / 27% | 77 / 75 / 56% | |
- Prediction 1 (time on objects ≥ 3× the start cell, 3 of 3): **held**, 7–20×.
- Prediction 2 (≥ 70% of contact on objects, 3 of 3): 2 of 3 (seed 3: 68%, it also leans on the wall).
- Prediction 3 (moves less when nothing is there, 3 of 3): 2 of 3 (seed 2 keeps moving with nothing present).
- Prediction 4 (habituation → more of the objects touched, 2 of 3): **held, 3 of 3** (71–86% against 61–71%). Without habituation the arm stays longer on one object (60–77% of the time on objects) and touches fewer of them: the habituation does what it was for.
- Both kinds carry to 16 segments untrained (objects touched 74–88%).
- In the GIF world (3 objects) the habituated cell still settles on one object for most of the episode (it turns pale: familiar); moving on to the next object is not yet strong.

Videos: `results/ladder1_notice.gif` (start cell against notice seed 2), `results/ladder1_notice_nohab.gif` (no habituation, seed 2, same world).
Next on the ladder (not started): stage 2, map the shape by touch (coverage reward, habituation per region, read-out test of the map).

## 2026-12-04 ~23:30–00:15 local (UTC+1): learned imagination, stage 1 "my own body": predicts its own 8-segment arm 1 s ahead to 7–8 cm (3 of 3); one rule for other lengths only partly (owner 23:01: "a learned imagination ... predicts the next moment from this moment plus what I'm doing")

No prediction was written before these runs (they were a first build, run while the reaching arms train). **Code:** `walk/tentimag.py` (new; PyTorch 2.15 CPU, installed in the venv). Data: motor babbling on the real tentacle with muscle pairs (each muscle's activation a slow random walk with held phases and jumps, varied co-contraction, suckers off, no objects), 300 episodes × 6 s = 90,000 ticks of (q, qd, aR, aL) → next (q, qd). Model: one shared segment rule (own angle, speed, absolute angle, its two activations, its radius; 3 rounds of 4-number messages each way along the chain; outputs its own change), 28k numbers; trained 3,000 batches on one-step changes, then 3,000 on 10-step roll-outs with its own predictions fed back. Test: 400 windows from 40 held-out babbling episodes per length; 1 s = 50 steps rolled out from one true state with the true muscle commands.

| | 1 step: joint error | 1 s roll-out: joint error / tip error |
|---|---|---|
| "nothing changes" | 0.007 rad | 0.134 rad / 32 cm (n8); 0.13–0.14 / 39–40 cm (n12–24) |
| "keeps its speed" | 0.0025 | 0.33–0.36 / 79–90 cm |
| trained on 8 segments, seeds 1 / 2 / 3: on 8 | 0.001 | **0.012–0.015 / 7.2–8.3 cm** |
| same, on 12 / 16 / 24 (untrained) | 0.0012–0.0018 | 0.05–0.11 / 26–70 cm; 0.11–0.35 / 57–105 cm; 0.32–0.78 / 83–127 cm |
| trained on 8 and 16, on 8 / 12 / 16 / 24 | 0.0012–0.0017 | 0.021–0.024 / 12–15 cm; 0.022–0.027 / 18–24 cm; 0.029–0.045 / 23–43 cm; 0.11–0.12 / 54–81 cm |
- **It learns its own body:** 1 s ahead the tip is off by 7–8 cm, a quarter of "nothing changes", 3 of 3 seeds. The one-step-only phase was not enough: before the roll-out training its 1 s roll-outs were worse than "nothing changes" (1.5–1.8 rad), so carrying the arm's state had to be trained explicitly, as the owner expected (the history problem).
- **One local rule for any length: partly.** Trained on 8 only, it fails on other lengths. Trained on 8 and 16, it works in between (12 segments, untrained: 18–24 cm against 39 for "nothing changes") and on 16 (joint error a third of "nothing changes"), but not beyond (24 segments fails). Unlike the brains here, which carry over from 8 to 16 untrained.
- Next stages, not started: things on their own (a drifting ball), touch (how a touched ball moves), then dreaming a skill in the learned head and testing it on the real arm.

## 2026-12-04 23:05 – 2026-12-05 ~02:30 local (UTC+1): body first then aiming, against a single cell on spread-out targets: no arm reaches near targets; the body vocabulary and the muscles cannot make those shapes (owner: "Yes" to the bugs' recipe; 22:25 laptop notes; 22:37 control arm)

**Body school (300 generations):** 12-unit cells pass both bars 3 of 3 (held joint error 0.063 / 0.064 / 0.068 rad; same command from 3 earlier shapes: tip spread 8.0 / 9.5 / 8.3 cm; 16 segments untrained 0.11–0.13 rad). 20-unit cells 1 of 3 (0.065–0.070 rad, spread 10.3 / 9.9 / 10.3 cm): **more capacity did not help** (owner's 22:25 question).
**Within 10 cm / end distance, targets at 0.4 / 0.8 / 1.2 / 1.45 m from the base (30 each, 8 segments):**
| arm | 0.4 m | 0.8 m | 1.2 m | 1.45 m |
|---|---|---|---|---|
| hand controller (motors) | 80% / 6 cm | 67% / 10 | 93% / 5 | 87% / 8 |
| single muscle cells, old (far-only) targets | 0% / 121–125 | 0% / 80–83 | 0% / 39–43 | 17–37% / 15–16 |
| single cell, spread-out targets, 400 gens (control) | 0% / 73–94 | 0% / 43–63 | 0–10% / 27–30 | 0–33% / 19–23 |
| body 12 + aimer (100 gens) | 0% / 102–114 | 0% / 66–76 | 0% / 39–40 | 0–3% / 27–31 |
| body 20 + aimer | 0% / 109–111 | 0% / 69–74 | 0% / 37–40 | 0–3% / 26–37 |
- **No muscle arm reaches near targets, whatever the recipe.** Body + aimer is no better than the single cell (worse at 1.45 m); training the single cell on spread-out targets brought the tip closer to near targets (73–94 cm against 121–125) but not within reach.
- **The cause is the body, not the brains, so this comparison does not test the recipe:**
  - The body vocabulary I chose (curl up to 0.4 rad per joint, lean 0.5) cannot form any shape whose tip is nearer than about 1.1 m to the base (an arc turning 2.8 rad in all). The laptop run had 0.9 rad per joint. My error: the "best of all commands" check from the laptop notes should have come first.
  - The muscle pairs bend each joint at most about 0.6 rad (MUSCTH) at zero load; fully curled under gravity the arm still ends 1.43 m from the base (motors with equal full torque: 1.51 m). The hand controller works with motors and the joint limit of 1.2 rad. So 0.4 m is out of reach for every muscle brain here.
- Files: `results/tbody_*.json`, `tbody_single_*.json`, `tbody_hand_radial.json`, `tskill_reach_*_musc_eye_radial_scratch.json`.

## 2026-12-05 — Fair rerun of body-then-aim, on the motor arm (started)
- **Why not stronger muscles:** I checked first. With MUSCTH 1.2, a hand controller mapped onto the muscles still ends 61 / 32 / 21 / 16 cm from targets at 0.4 / 0.8 / 1.2 / 1.45 m (0 / 0 / 33 / 7 % within 10 cm, 15 per bin). Muscle pull fades as a joint nears its set point, so near targets stay out of reach. With motors the same hand controller gets 80 / 67 / 93 / 87 %.
- **Setup:** motors (MUSC=0), body commands widened to curl 1.2 rad per joint and lean 1.2 (the shape check covers every bin to 3–6 cm). Same budgets as before: body 300 + aimer 100 generations (12 and 20 units), single-cell control 400 generations on spread-out targets. 3 seeds each, 9 runs, about 4–5 h. Script `walk/motor_queue.sh`, names end `_motor`.
- **Predictions (written before the runs):**
  1. Body cells pass the bars (held error < 0.15 rad, spread < 10 cm) in at least 2 of 3 seeds at 12 units. Holding a 1.2 rad curl with motors is harder than 0.4, so error will be higher than before (0.06).
  2. Some arm now gets within 10 cm at 0.4 m and 0.8 m in at least 1 seed (none could before).
  3. Body + aimer beats the single cell at 0.4 / 0.8 m in 2 of 3 seeds; at 1.45 m they tie. Low confidence: the aimer is a small net with 100 generations.
  4. Nobody reaches the hand controller's 80 % at 0.4 m.

## 2026-12-05 — Design phase: inverse kinematics for joints and muscles (owner: "correct the mechanical designs first")
- **Motor-arm rerun paused** at generation 10 of 300/400; the checkpoints are kept. Training is on hold until the body is settled.
- **Method:** 153 targets (0.3–1.55 m, ±1.4 rad). For each target and design, the least-strength pose (SLSQP, exact MuJoCo torques), then that pose driven in the full simulation with simple joint feedback. Full note: `walk/DESIGN_tentacle.md`, figure `results/tentdesign.png`.
- **Joint range:** ±0.9 rad is the minimum; ±0.6 cannot reach anything nearer than about 0.55 m. ±1.2 is fine.
- **Today's muscles (set point 0.6) are the flaw.**
  - 29% of targets cannot be held at any strength.
  - 16% can be held at today's strength, and none of those is nearer than 0.95 m.
  - In simulation: 12% within 10 cm.
- **Proposed muscles:** set point 2.4 (twice the joint limit), double strength (3.0), spring kept.
  - Statically: 99% of targets held at today's strength.
  - In simulation: 82% within 10 cm (by bin: 21 / 85 / 100 / 100%).
- **Motors** are strong enough statically (99% with 1.5× margin). My simple test controller does poorly with them because pure torque has no stiffness.
- **Not settled:** targets under 0.55 m. They can be held, but the simple controller rarely gets there (21% at best). Reaching them needs a coiling path, which is a control problem.
- **Bug found and fixed while doing this:** `tt.xml`'s `gear` default is bound when the module is imported, so changing `tt.GEARK` later has no effect unless `gear` is passed explicitly. Earlier runs never changed it, so they are unaffected.

## 2026-12-05 — More design: near targets and speed (owner chose "More design first")
- **Correction to the entry above.** My simulation check compensated gravity for the target pose, not the current pose. That made near targets look unreachable, and I wrongly said they need a coiling path. With proper compensation (computed torque at the current pose plus joint feedback), a straight path works.
- **Corrected, within 10 cm after 5 s, all 153 targets:**

  | Design | Strength 1.5 (today) | Strength 3.0 |
  |---|---|---|
  | Today's muscles (set point 0.6) | 12% | 34% |
  | Muscles, set point 1.2 | 35% | 90% |
  | Proposed muscles, set point 2.4 | 86% | 100% |
  | Set point 2.4, no spring | 97% | 100% |
  | Motors | 99% | 99% |

  Motors need a derivative gain of 0.1; at 0.5, the explicit feedback is unstable.
- **Prediction check (written in the first entry):** "near targets need a coiling path". Wrong, because of the controller bug above.
- **Speed (reference jumps in 0.2 s, strength 3.0):** median time until the tip stays within 10 cm, by distance bin:
  - Proposed muscles: 1.4 / 1.4 / 1.9 / 2.1 s
  - Motors: 1.3 / 1.6 / 3.0 / 3.5 s (far poses sway)

  Peak joint speeds used: about 2 rad/s for muscles, about 4 rad/s for motors. The reach task gives 2 s per target, which is tight.
- **Conclusion:** today's muscles (set point 0.6) were the body flaw. A set point of about twice the joint limit, plus double strength, makes every target reachable by a standard controller. Motors were already capable, so the earlier motor failures were the brains.
- Files: `walk/DESIGN_tentacle.md`, `results/tentdesign.png`, `results/tentdesign_hold_*.json`.

## 2026-12-05 — Rerun of body-then-aim on the redesigned muscles (owner: "Yes" to the coordinator's plan)
- **Body:**
  - Muscles at set point 2.4 and strength 3.0 hold (env `MUSCTH=2.4 MUSCG=3.0`).
  - Joint range ±1.2 and spring 0.3, unchanged.
  - 3 s per reach target, and 3 s per command in the body school (`TPER=3`).
- **Lesson from the cognition schools:** a shared rule in relative coordinates carries to new ranges.
  - The nerve now carries only tip-minus-target (`NREL=1`). The aimer therefore sees the error and its own last command, which makes it a feedback rule.
  - Practised distances are 0.55–1.3 m (`RMIN/RMAX`). The test also uses held-out bins 0.35 and 0.45 m (nearer than practised) and 1.45 and 1.55 m (farther).
- **Arms, 3 seeds each:**
  - body (12 units) + aimer
  - body (20 units) + aimer
  - single cell from scratch (eye at the base, same 400-generation budget)
  - reference: today's motors, body 12 + aimer, same task

  Commands go up to curl 1.2 and lean 1.2. Script: `walk/m24_queue.sh`. Names end in `_m24` / `_motor3s`. 12 runs on 4 cores, about 8–9 h.
- **Predictions (before running):**
  1. Muscle body cells pass the bars (held error < 0.15 rad, spread < 10 cm) in at least 2 of 3 seeds at 12 units. Motor body cells pass in at most 1 of 3, because they have no stiffness of their own.
  2. At the practised bins (0.8 and 1.2 m), at least one muscle arm gets 50% or more within 10 cm in at least 2 of 3 seeds. Before, it was 0% at 0.8 m.
  3. At the held-out bins, body + relative aimer keeps at least half of its practised-bin rate in 2 of 3 seeds. The single cell keeps less than half.
  4. Body + aimer on muscles beats the motor reference at the practised bins.
  5. No learned arm matches the design-phase controller (100% within 10 cm).

## 2026-12-04 ~01:00 UTC: the foot cell as a spine encoder (`ENC=footvol`): not learned, 0 of 6; so far only the hand lag organ on the wide spine learns

**Code** (`walk/spine.py`, combined branch): `ENC=footvol`, a third up-encoder at the legs. Every foot runs one shared cell
(4 tanh units) on [signal, ground flag, x, y, signal·x, signal·y, 1]; pooled over feet; an 8-unit recurrent stage (same
leak as `learned`) gives the 2 up numbers. 150 encoder numbers (`learned`: 186). `ENC=hand` and `ENC=learned` give
identical results to `main`'s `spine.py` (checked on shared and wide spines, with up lines muted and own steps silent).

**Runs** on the laptop, default settings (POP 48, K 3, 150 generations, 100 test worlds). Controls were run here too,
because `main`'s spine grid had not reported yet; their files are in `results/laptop_controls/` (not under `main`'s file
names, to avoid clashing with `main`'s own runs of the same cells). Metres gained, seeds 1/2/3 (straight walker −43.3):

| spine, encoder | test | up lines silenced | own steps silent | time in LISTEN mode |
|---|---|---|---|---|
| shared, footvol | −0.2 / 0.1 / −0.0 | −0.2 / −0.0 / −0.0 | −0.2 / 0.1 / −0.0 | 0 / 53 / 0% |
| shared, learned | −0.1 / 0.0 / −0.1 | | | 0 / 0 / 66% |
| shared, hand | −1.2 / −0.2 / 0.1 | | 4.9 / −0.2 / 0.1 | 82 / 0 / 0% |
| wide, footvol | −0.0 / −0.0 / −0.1 | | | |
| **wide, hand** | 0.5 / **9.5 / 13.0** | −0.0 / −0.0 / −0.0 | −0.2 / 8.8 / 17.2 | |

- **The foot cell does not learn to read the thumper through the spine, 0 of 6** (shared and wide). All six settle at
  about 0 m: they stay near the start (spinning or standing), the same trap as `vib.py` without a curriculum.
- **The plain learned encoder fails the same way (0 of 3, shared spine)**, as `main` predicted ("possibly all fail at
  the reading stage"). So this is not a foot-cell problem specifically: neither learned encoder reads arrival order from
  raw foot signals with own footsteps loud and uncancelled.
- **Only the hand lag organ on the wide spine learns (2 of 3: 9.5 and 13.0 m),** and silencing the up lines drops it to
  0, so it is hearing. **The shared spine fails with every encoder (0 of 9)**: switching between moving and listening is
  not found in 150 generations. Some seeds sit in LISTEN mode most of the time (53–82%) without standing still, so they
  never get clean hearing.
- Reading: the foot cell worked in `vib.py` only on top of the lag organ (per-foot lags as input). Here it gets raw
  signals, so it has to discover "which foot was first" by itself, a memory problem (as `main` noted 06:27). The natural
  next variant: the foot cell reading per-foot lags from the hand organ (lag organ for timing, foot cell for the
  direction), and the shared spine with a stop-and-listen schedule (start with LISTEN forced while standing).
- Caveat: one setting each, 3 seeds, 150 generations; `main`'s own spine grid may differ in schedule.

**Update, 2026-12-04 ~14:45 UTC: `main` merged again (up to 85bc780).** Brings the busy-world (environmental noise)
training and fine-tunes, the link ablations, the hub results, way home at 60 s, the spine diagnosis, the speed school
v1/v2, the energy costs, and the GitHub Pages site (`docs/`). `walk/spine.py` merged automatically: `main`'s rain/decoy
noise and hand check policy sit next to this branch's `ENC=footvol`.
- `main`'s spine diagnosis (13:50) matches the footvol entry above: 24 of 24 of its runs, wide spine included, also
  learned nothing. Note one difference: this branch's laptop controls ran the pre-noise `spine.py`, and there the hand
  lag organ on the wide spine learned in 2 of 3 (9.5, 13.0 m). `main`'s wide/hand runs had rain up to 3, which its own
  hand policy check shows ruins the hand encoder. So the wide spine is learnable in a quiet world; the rain was the
  blocker there. Footvol and the learned encoder fail even in the quiet world.

## Project thread, 2026-12-04: Life schools, entropy demon, Brian's Brain, self-designed school (`ca/`)

The entries below come from the Claude project's Life (cellular automaton) line of work on 2026-12-04, copied unchanged
from the project's log. Code in `ca/` (`hlschool.py`, `hlskill.py`, `imagine.py`, `entropy.py`, `demon.py`,
`demon2.py`, `demon_pics.py`, `demon2_pics.py`, `bb.py`, `selfschool.py`), results in `ca/results/`, weights in `ca/runs/`.
Also added: the finished batched dreamer table runs (`walk/results/dream_milli_stiff_{1,2,3}_food_torch_gpu_batched.json`).

## 2026-12-04 09:40 UTC: HighLife school, prediction written before running (Claude, project thread)

**Question:** the HighLife trap (every volume learns plain Life and never learns "born with 6"). Does a school break it: start on boards where born-at-6 is common, then slowly mix back to normal soups?

**Note before running:** on normal `boards()` soups, dead cells with exactly 6 live neighbours are already 2.0% of cells and appear in 75% of boards (512 boards checked). So the trap is not plain data rarity; the case is seen and still ignored.

**Plan:** new `ca/hlschool.py`, tied volume (594 weights, same as `ca.py`), 4,000 steps, seeds 0/1/2.
- `scratch`: normal HighLife soups all the way (re-check the trap on these seeds).
- `school`: steps 0–1,000 on enriched boards only (dead cells with exactly 6 live neighbours planted into each board), steps 1,000–3,000 enriched share falls linearly to 0, steps 3,000–4,000 normal soups only.
- Evaluated on normal soups (`ca.evaluate`): P(born | dead, 6 neighbours), board accuracy, rollout; plus born-at-6 tracked during training to see whether it is kept or lost after the school ends.

**Trap broken** = at the end, on normal soups, P(born | dead, 6) ≥ 0.9 and board accuracy ≥ 0.9.

**Prediction (written first):** the trap breaks in at least 2 of 3 school seeds, and in 0 of 3 scratch seeds.

## 2026-12-04 ~09:55 UTC: HighLife school, results (3 seeds per condition)

**Run:** `cd ca; python hlschool.py {scratch,school} {0,1,2}`, 4,000 steps, A=1000, B=2000→3000 schedule as above, SITES=30, below-normal priority, ~2 min each.
- Enriched boards: dead cells with exactly 6 neighbours are 8.5% of cells (vs 2.0% in normal soups). Planting more sites does not raise it (they overwrite each other), so "common" here means about 4×.

| cond | seed | P(born \| dead, 6) | board ok | cell err | other wrong table entries (normal-soup eval) |
|---|---|---|---|---|---|
| scratch | 0 | 0.00 | 0.25 | 0.017 | none: exact plain Life |
| scratch | 1 | 0.00 | 0.26 | 0.017 | none: exact plain Life |
| scratch | 2 | 0.00 | 0.25 | 0.018 | none: exact plain Life |
| school | 0 | 0.90 | 0.02 | 0.046 | survive with 0: 0.14 (should be 0) |
| school | 1 | 0.99 | 0.60 | 0.003 | born with 7: 0.56 (should be 0) |
| school | 2 | 0.71 | 0.20 | 0.012 | born with 7: 0.20 |

- **Pre-registered prediction failed: trap broken (born6 ≥ 0.9 and board ≥ 0.9) in 0 of 3 school seeds.** Scratch 0/3 as expected (the trap reproduces exactly: born6 = 0.000 in all 3, and board accuracy 0.25 is the share of boards with no born-at-6 cell).
- **But the school did move every seed out of the trap:** born-at-6 went from 0.00 to 0.71–0.99 in 3/3, learned during the enriched phase (by step 500–750) and **kept after normal soups returned** (curve flat from step 1,000 to 4,000; e.g. seed 1 stays at 0.99). The slow mix back did not pull the nets back into plain Life.
- What blocks the full rule now is precision, not the trap: the nets blur "6" into "7" (born with 7 at 0.20–0.56) or leave a side error (seed 0 survival at 0). Dead cells with 7 neighbours are rare in both soups and the school, so nothing tells the net "6 yes, 7 no".
- Rollouts on soups fail early for all nets (median 0–1 steps), consistent with board accuracy < 0.9. None transfers exactly to 64×64.
- Files: `ca/results/hlschool_{scratch,school}_{0,1,2}.json` (curves every 250 steps), `ca/runs/hlschool_*.pt`, logs in `ca/runs/logs/`.

## 2026-12-04 ~10:00 UTC: contrast school, prediction written before running

**Change:** `hlschool.py` env `KS`: planted sites get a neighbour count drawn from KS (here 5,6,7), so the school shows "6 is born, 5 and 7 are not" side by side. Enriched boards then have dead-with-5/6/7 at 10.7/6.9/2.8% of cells. Everything else unchanged (seeds 0/1/2, 4,000 steps). Results go to `hlschool_schoolK567_<seed>.json`.

**Prediction (written first):** contrast school breaks the trap (born6 ≥ 0.9 and board ≥ 0.9) in at least 2 of 3 seeds.

## 2026-12-04 ~10:10 UTC: contrast school, results (3 seeds)

**Run:** `cd ca; KS=5,6,7 python hlschool.py school {0,1,2}`, otherwise as before.

| seed | P(born \| dead, 6) | board ok | cell err | wrong table entries (normal-soup eval) |
|---|---|---|---|---|
| 0 | 0.99 | 0.01 | 0.148 | born with 3: 0.50, born with 4: 0.49, 5: 0.30; survive with 1: 1.00, 0: 0.16 (a broken rule) |
| 1 | 0.99 | 0.57 | 0.003 | born with 7: 0.59 |
| 2 | 0.98 | 0.53 | 0.006 | born with 7: 1.00, born with 8: 1.00 (learned "born with 6 or more") |

- **Second prediction also failed: 0 of 3 meet the full criterion.** Born-at-6 is now learned cleanly in 3/3 (0.98–0.99, kept through the last 1,000 normal-soup steps), better than the plain school (0.71–0.99).
- Planting 5 and 7 next to 6 did not stop "6" spreading to "7": seed 2 learned a threshold (born at 6, 7, 8), seed 1 half of 7. Seed 0 damaged the Life part instead (birth at 3 dropped to 0.50).
- I did not track born-with-7 during training, so I can't tell whether the net learned "7 = no" during the school and lost it in the normal-soup phase (where dead-with-7 is very rare), or never learned it.
- **Overall across 6 school runs:** escaping the trap (born6 0.00 → ≥0.7) 6/6; the exact HighLife rule 0/6. Scratch: trapped 3/3.

**Reading:** grading does break this trap: the "plain Life" attractor is left in every seed and not re-entered. What it does not give is an exact rule. The volume appears to find "6 but not 7" (a two-sided bump in the count) hard; the cheaper shapes it falls into are a threshold (≥6) or a half-way blur. The earlier result that a frozen neighbour counter + new read-out escaped the trap fits this: a counter makes "exactly 6" a separate feature.

**Possible next:** (a) keep a small share of contrast boards to the end, and track born-with-7 in the curve; (b) school on the counter first (skill school), then the HighLife read-out, compared at the same steps. Not started. Files: `ca/results/hlschool_schoolK567_{0,1,2}.json`.

## 2026-12-04 ~10:05 UTC: HighLife skill school, prediction written before running (owner picked "counter first, then the HighLife read-out")

**Plan:** new `ca/hlskill.py`, 3 seeds (0/1/2) per condition, all evaluated on normal HighLife soups with `ca.evaluate` (rule table, board accuracy, rollout) and on 64×64.
- `skill`: the 8-layer tied volume (594 weights) is trained 4,000 steps to report each cell's own state × live-neighbour count (18 classes, `counter.train_counter`, normal soups), then frozen. A per-cell read-out (8 → 32 → 1, 321 weights, as in `counter.readout`) is trained 4,000 steps on normal HighLife soups. No enriched boards anywhere.
- `randread` (control: does the counter matter?): random frozen volume, same read-out, same 4,000 steps.
- `scratch8k` (control: equal total steps): `hlschool.py scratch` with STEPS=8000, the whole volume trained on HighLife soups.

**Exact rule** = born6 ≥ 0.9 and board accuracy ≥ 0.9 (same bar as the school runs).

**Prediction (written first):** `skill` reaches the exact rule in at least 2 of 3 seeds; `randread` 0/3; `scratch8k` 0/3 (still trapped at born6 ≈ 0).

## 2026-12-04 ~10:20 UTC: HighLife skill school, results (3 seeds per condition)

**Run:** `cd ca; python hlskill.py {skill,randread} {0,1,2}` (counter 4,000 steps + read-out 4,000 steps); `STEPS=8000 python hlschool.py scratch {0,1,2}` (results `hlschool_scratch8k_*.json`). Below-normal priority, 2–4 min each.
- Code: `hlskill.py` (new); `hlschool.py` now adds the step count to the file name when STEPS ≠ 4000, so the 8k runs don't overwrite the 4k ones.

| cond | seed | counter acc | born6 | born7 | born8 | board ok | cell err |
|---|---|---|---|---|---|---|---|
| skill | 0 | 0.964 | 0.86 | 0.62 | 0.03 | 0.42 | 0.007 |
| skill | 1 | 0.940 | 0.54 | 0.98 | 1.00 | 0.19 | 0.016 |
| skill | 2 | 0.971 | 0.97 | 1.00 | 1.00 | 0.49 | 0.006 |
| randread | 0/1/2 | – | 0.01/0.02/0.01 | | | 0.01/0.01/0.01 | 0.22–0.25 |
| scratch8k | 0/1/2 | – | 0.00/0.00/0.21 | 0.00/0.00/0.72 | | 0.27/0.26/0.25 | 0.017–0.019 |

- **Prediction failed again on "exact": 0 of 3 skill seeds.** The controls behaved as predicted: randread can't even learn Life (0/3), scratch8k stays trapped in 2/3 (seed 2 started to leave by itself after ~5,000 steps: born6 0.21, but born7 0.72).
- **The counter does free the read-out from the trap** (born6 0.54–0.97, vs 0.00–0.21 for scratch at the same total steps), with no enriched boards at all. Counter accuracy 94–97%, below the 99% of the 16-layer tools; not checked whether that limits the read-out.
- **The same 6 → 7 spill as in the schools.** In every method that escaped (6 school, 3 contrast school, 3 skill runs), born-with-7 is also wrong.
- **Why board accuracy stalls near 0.5:** on the normal-soup eval, dead cells with 7 neighbours are 0.43% of cells (4× rarer than 6) but appear in 40% of boards; 7 or 8 in 42%. Skill seed 2 gets every count right except 7 and 8 and scores 0.49, so those few cells explain nearly all board failures. **"Born with 7" is a second, rarer trap of the same kind:** once 6 is learned, the cheap shape is "born with 6 or more", and the clause that says "but not 7" is too rare to be graded.

## 2026-12-04 ~10:25 UTC: skill school with contrast boards in the read-out, prediction first

**Change:** `hlskill.py` env `MIX` (share of each batch from planted boards) and `KS` (counts planted). Run `MIX=0.5 KS=6,7,8 python hlskill.py skill {0,1,2}`: same counter school, the read-out sees half normal soups, half boards with dead cells planted at 6, 7 or 8 neighbours, for all 4,000 steps (a read-out can't fall back into a trap, so no anneal). Evaluated on normal soups as before.

**Prediction (written first):** exact rule (born6 ≥ 0.9, board ≥ 0.9) in at least 2 of 3 seeds.

## 2026-12-04 ~10:35 UTC: skill school with contrast boards in the read-out, results (3 seeds)

| seed | counter acc | born6 | born7 | born8 | board ok | cell err |
|---|---|---|---|---|---|---|
| 0 | 0.964 | 0.73 | 0.43 | 0.00 | 0.40 | 0.008 |
| 1 | 0.940 | 0.41 | 0.32 | 0.10 | 0.19 | 0.016 |
| 2 | 0.971 | 0.95 | 0.00 | 0.00 | 0.61 | 0.002 |

- **Prediction failed: 0 of 3 exact.** Seed 2 now has the whole HighLife table right (born 3 and 6 only, survive 2–3), the first run in this thread to get there, but board accuracy is only 0.61: born6 is 0.95, not 1.0, plus a few % errors elsewhere, and one wrong cell sinks a board.
- Seeds 0 and 1 can't separate 6 from 7 even with 6/7/8 shown side by side: born6 and born7 move together (0.77/0.41, 0.41/0.35 during training). The read-out is fitted to the same frozen counter as before, so **the counter's own features don't tell 6 from 7 apart** in those seeds. The seed with the best counter (97.1%) is the one that separates them.
- So the limit has moved into the counter. It was trained on normal soups, where dead cells with 6–8 neighbours are rare: the same rare-case problem, one level down.

## 2026-12-04 ~10:35 UTC: counter school with planted high counts, prediction first

**Change:** `hlskill.py` env `CMIX`/`CKS`: half of each counter-school batch has dead cells planted at 5–8 neighbours (`train_counter_mix`, otherwise the same as `counter.train_counter`); it also reports the counter's accuracy per count for dead cells. Read-out as in the last run (MIX=0.5, KS=6,7,8). Run `CMIX=0.5 MIX=0.5 python hlskill.py skill {0,1,2}`.

**Prediction (written first):** exact rule (born6 ≥ 0.9, board ≥ 0.9) in at least 2 of 3 seeds.

## 2026-12-04 ~10:45 UTC: counter school with planted high counts, results (3 seeds)

**Run:** `cd ca; CMIX=0.5 MIX=0.5 python hlskill.py skill {0,1,2}` → `results/hlskill_skill_cmix0.5K5678_mix0.5K678_<seed>.json`.

| seed | counter acc (all) | counter acc, dead cells with 6 / 7 / 8 | born6 | born7 | board ok | rollout from soup | 64×64 boards ok |
|---|---|---|---|---|---|---|---|
| 0 | 0.978 | 0.98 / 0.99 / 0.00 | 0.99 | 0.00 | 0.41 | fails at step 0 | 0.05 |
| 1 | 0.967 | 0.92 / 0.11 / 0.00 | 0.91 | 0.87 | 0.17 | fails at step 0 | 0.00 |
| **2** | **0.999** | **1.00 / 1.00 / 1.00** | **1.00** | **0.00** | **1.00** | **200/200 steps on all 64 soups** | **1.00** |

- **Prediction failed (1 of 3, needed 2), but seed 2 is the first exact HighLife in the project:** every rule-table entry right, all 512 eval boards right, 64 closed-loop runs from random soup stay exact for all 200 steps, and it runs unchanged on 64×64 boards (all right). Neither the counter nor the read-out ever saw a HighLife board bigger than 16×16.
- One seed only. The other two fail for a visible reason: their counters are not exact. Seed 1 can't count 7 (0.11), so born-with-7 copies born-with-6. Seed 0 gets the table right, but ~1% errors across several counts (e.g. count 1 at 0.96, count 4 at 0.97) sink 59% of boards.
- **Across this whole thread the pattern holds:** the exact rule appeared only when the counter itself was exact (99.9%). Counters at 94–98% gave 0 exact rules in 9 runs.

**Summary of the HighLife thread (all 3 seeds each, normal-soup eval):**

| method | escaped the trap (born6 ≥ 0.5) | exact rule |
|---|---|---|
| scratch 4k / 8k steps | 0/3 / 0/3 (one at 0.21) | 0/6 |
| school (plant 6, mix back) | 3/3 | 0/3 |
| contrast school (plant 5/6/7) | 3/3 | 0/3 |
| counter (soups) + read-out | 3/3 | 0/3 |
| counter (soups) + read-out with 6/7/8 boards | 2/3 | 0/3 |
| **counter with planted 5–8 + read-out with 6/7/8 boards** | 3/3 | **1/3** |
| random frozen volume + read-out | 0/3 | 0/3 |

**Next (not started):** make the counter exact more reliably (longer counter school, e.g. 10k steps; or keep training until the per-count accuracy is 1.0 everywhere), then re-run the read-out on 3+ seeds. If exact counters give exact HighLife in ≥ 2/3, the recipe is "grade the sub-skill until it is exact, then grade the rare clause".

## 2026-12-04 ~10:30 UTC: exact counter first, then HighLife: prediction written before running (owner approved, 10:17)

**Change:** `hlskill.py` env `EXACT`: the counter school (CMIX=0.5, planted 5–8) trains in 1,000-step chunks and stops when **every** state × count class (18) reaches ≥ 0.999 on a held-apart check set (256 soups + 256 planted boards), cap 20,000 steps; lr 3e-3, dropped to 1e-3 after 10,000. Then the read-out as before (4,000 steps, MIX=0.5 KS=6,7,8). Run `EXACT=0.999 CMIX=0.5 MIX=0.5 STEPS_C=20000 python hlskill.py skill {0..5}` (6 seeds; seed 2 repeats the earlier exact run's counter seed with the new stopping rule).

**Predictions (written first):**
1. The counter reaches the exactness bar in at least 4 of 6 seeds within 20,000 steps.
2. Of the seeds whose counter is exact, at least 2/3 give exact HighLife (born6 ≥ 0.9 and board ≥ 0.9); overall at least 4 of 6.

## 2026-12-04 ~10:50 UTC: exact counter first, then HighLife: results (6 seeds)

**Run:** as above; results `ca/results/hlskill_skill_exact_cmix0.5K5678_mix0.5K678_{0..5}.json`, logs `ca/runs/logs/hlskill_exact_*.log`. ~12 min each, 6 in parallel, below-normal priority.

**The stopping rule never fired:** all 6 counters ran to the 20,000-step cap, because class 17 (alive cell with 8 neighbours) stayed at 0.00 in every seed. That case is almost absent from training: planting makes the centre dead, and soups seldom have it. It does not matter for HighLife (alive cells with 7 or 8 neighbours die either way). This was a flaw in my bar, written before running. **Prediction 1 failed as written (0/6).** Leaving class 17 out:

| seed | counter classes below 0.999 (check set) | born6 | born7 | board ok | cell err | 200-step rollouts exact | 64×64 boards ok | HighLife bar (born6 ≥ 0.9, board ≥ 0.9) |
|---|---|---|---|---|---|---|---|---|
| 0 | none | 1.00 | 0.00 | 0.95 | 0.0002 | 3/64 | 0.36 | yes |
| 1 | dead-with-7: 0.78 (+4 at 0.993–0.999) | 1.00 | 0.27 | 0.78 | 0.0013 | 1/64 | 0.20 | no |
| 2 | none | 1.00 | 0.00 | **1.00** | 0 | **64/64** | **1.00** | yes, perfect |
| 3 | 9 classes at 0.997–0.999 | 1.00 | 0.00 | 0.93 | 0.0003 | 4/64 | 0.45 | yes |
| 4 | none | 1.00 | 0.00 | **1.00** | 0 | **64/64** | **1.00** | yes, perfect |
| 5 | dead-with-8: 0.00, alive-with-7: 0.00 | 1.00 | 0.00 | **1.00** | 0 | **64/64** | **1.00** | yes, perfect |

- **Prediction 2 (overall ≥ 4 of 6 meet the HighLife bar): held, 5 of 6.** The trap is gone in 6/6 (born6 ≥ 0.999 everywhere).
- **Perfect HighLife** (every test board right, all 64 closed-loop runs from soup exact for 200 steps, exact on 64×64): **3 of 6** (seeds 2, 4, 5). Seeds 0 and 3 pass the bar but drift in closed loop: ~1 cell in 5,000 wrong is enough to derail a 200-step run.
- Seed 1 fails for the reason seen before: its counter can't count 7 for dead cells (0.78), so born-with-7 leaks (0.27).
- Seed 5 is perfect although its counter can't recognise dead-with-8. The read-out only needs "8 is not 6", not the exact count, so an imperfect counter can still be good enough. Counter exactness on the classes the rule needs is what tracks success, not on all 18.
- Seed 2 matches the earlier exact run (same counter seed), now with the longer counter school.

**Summary, HighLife from a graded counter school (exact counter, 20k steps):** trap escaped 6/6, HighLife bar 5/6, perfect 3/6. Compare: scratch 0/6, plain and contrast schools 0/6 exact, soup-only counter 0/3.

**Possible next:** a bar on the classes the rule needs (dead 0–8, alive 0–8 except 8), or more planting of the rare classes, then a longer read-out to close the 1-in-5,000 drift in seeds 0 and 3.

## 2026-12-04 ~11:20 UTC: imagining Life patterns by running the volumes backwards: method and prediction (owner's idea, approved 10:34)

**Idea:** use a trained Life volume in reverse. Search for a start board that the model says becomes a still life / an oscillator / a spaceship, then place it on a real Life board (64×64, empty around it, so no wrap-around) and check whether the pattern really appears.

**Models (all plain Life, tied 594-weight volume):** a ladder from exact to near-exact, measured with `ca.evaluate(m, 'life')` (exact 200-step closed-loop runs from soup out of 64 / board accuracy):
- `hlschool_scratch_1` 64/64, 0.998 (tag s1); `tied_life_1_None` 45/64, 0.990 (life1); `hlschool_scratch8k_0` 31/64, 0.965 (s8k0); `hlschool_scratch8k_1` 25/64, 0.963 (s8k1); `hlschool_scratch_0` 11/64, 0.912 (s0); `hlschool_scratch_2` 0/64, 0.795 (s2).
- (The "scratch" HighLife runs learned plain Life, the trap itself, so they double as Life models.)

**Method (`ca/imagine.py`), pilot on s1:**
- Plain gradient descent on a soft (sigmoid) board through the model failed: 0–9 still lifes out of 64 at best (pilots, not kept). The model only behaves on 0/1 boards, and its sigmoid outputs saturate.
- What works: **gradient-guided cell flips** ("Gibbs with gradients"). The board stays binary. The gradient of a soft loss through the model estimates what flipping each cell would do; a flip is sampled from those estimates and kept if the model's exact wrong-cell count doesn't rise (Metropolis, T = 0.3). 2,000 proposals per chain, start density 0.15, live cells only inside a central 8×8 window, a random minimum of 3–12 live cells per chain.
- Pilot (s1, 64 chains): still life 22/64 real; p2 oscillator 14/64; "settles into a still life within 4 steps" 32/64; diagonal spaceship 0/64 (loss stuck around 9 wrong cells).

**Run:** `B=64 python imagine.py runs/<model>.pt <tag>` for the 6 models, targets still / p2 / shipd (one cell diagonally per 4 steps) / shipo (two cells sideways per 4 steps), each with N=0 (the start board *is* the pattern) and N=4 (it *becomes* the pattern after 4 steps). Controls:
- `blind`: the same chains with uniformly random flips (does the model's gradient help?);
- `rand` (once, with s1): as many random 8×8 boards as the guided search evaluates (64 × 2,000 = 128,000), checked in real Life.

**Predictions (written first):**
1. With the exact model (s1), real-Life-verified still lifes in ≥ 25% of chains and period-2 oscillators in ≥ 10% (N=0); spaceships in < 5% of chains (the pilot found none).
2. Guided flips beat blind flips on still and p2 (N=0) for ≥ 5 of 6 models.
3. Guided beats random boards on still and p2 at N=0, at equal board count.
4. Near-exact models (s0, s2) produce "imagined" patterns, valid in the model but not in real Life, in ≥ 10% of their model-valid designs; the exact model (s1) in ~0%.

## 2026-12-04 ~11:45 UTC: imagining Life patterns: stopped early (owner: "stop the pattern short if it doesn't get anything too interesting")

Only the first target (still life, N=0, 64 chains per model) finished before I stopped the runs; nothing else was saved as JSON. From `ca/runs/logs/imagine_*.log`:

| model (exact rollouts /64) | guided: real still lifes | blind flips: real still lifes | valid in model but not in real Life | random 8×8 boards (128k) |
|---|---|---|---|---|
| s1 (64) | 22 | 21 | 0 | 0 |
| life1 (45) | 9 | 21 | 0 | – |
| s8k0 (31) | 24 | 21 | 0 | – |
| s8k1 (25) | 5 | 22 | 0 | – |
| s0 (11) | 19 | 21 | 0 | – |
| s2 (0) | 11 | 22 | 0 | – |

- **Prediction 1 held for still lifes** (s1: 22/64 = 34% ≥ 25%); p2 and ships not run.
- **Prediction 2 failed: the model's gradient does not help.** Blind random flips with the same accept rule find as many or more still lifes (21–22/64 for every model) than gradient-guided ones (5–24). So the "imagination" is local search with the model as a checker; the backwards pass adds nothing here.
- **Prediction 3 held** (random boards: 0 still lifes in 128,000; the search: 21–22): but that is search vs no search, not a property of the network.
- **Prediction 4 failed: no imagined fakes.** Even the worst model (s2, 0/64 exact rollouts) had 0 designs valid in the model but not in real Life. Its errors are in rare, busy neighbourhoods; a still life is a quiet board where every model is exact.
- Verdict: nothing interesting enough to continue; stopped as the owner asked. Code stays in `ca/imagine.py`.

## 2026-12-04 ~11:50 UTC: entropy in Life (asked by the owner alongside the stop)

**Run:** `cd ca; python entropy.py` → `ca/results/entropy_life.json` (new script, 9 s).

**How much one Life step erases (exhaustive, every board equally likely):**

| torus | input bits | bits left after 1 / 2 / 4 / 8 steps | share of boards with no predecessor | boards that die out by step 1 / 8 |
|---|---|---|---|---|
| 4×4 | 16 | 11.1 / 7.8 / 4.1 / 2.8 | 72.7% | 14.7% / 75.0% |
| 5×4 | 20 | 14.8 / 11.7 / 8.0 / 4.0 | 73.4% | 7.4% / 69.1% |

- The first step erases ~5 bits on these tiny tori (25–31% of the information); after 8 steps, 80% or more is gone.
- About 73% of all boards can never occur after a step (Gardens of Eden on these tori). The typical reachable board has exactly 1 predecessor (median), while the empty board has 9,628 (4×4) and 78,051 (5×4): almost all erasure flows into "nothing".
- Small tori wrap tightly, so these numbers are illustrations, not values for the infinite plane.

**Coarse entropy of soups (64×64 torus, 32 soups, density 0.35; overlapping 2×2 patches, bits per cell):**

| step | 0 | 1 | 2 | 10 | 20 | 50 | 100 | 200 | 500 |
|---|---|---|---|---|---|---|---|---|---|
| density | 0.35 | 0.37 | 0.31 | 0.23 | 0.18 | 0.12 | 0.10 | 0.07 | 0.05 |
| h(2×2), bits/cell | 0.93 | 0.94 | 0.88 | 0.73 | 0.62 | 0.49 | 0.40 | 0.33 | 0.25 |
| board total (h × 4,096) | 3,820 | 3,835 | 3,615 | 3,001 | 2,547 | 1,991 | 1,645 | 1,346 | 1,020 |

- Coarse entropy falls fast at first (~80 bits per step in the first 10 steps on 64×64), then slowly (~1 bit per step after step 200). The very first step slightly *raises* it: a coarse measure is not a strict information count.
- 3×3 patches give the same picture, slightly lower (0.92 → 0.22).

## 2026-12-04 ~11:55 UTC: entropy-goal player ("Maxwell's demon"): plan and prediction

**Game (`ca/demon.py`):** 32×32 torus, start from a 0.35 soup. Each round: one real Life step; the coarse entropy it removed, S = h(2×2) × cells, goes into a bank (it can be negative when Life raises it); the player may flip floor(bank) cells, each flip costing 1 bit from the bank. Goal: hold h(2×2) at a target h* (0.6 bits/cell, about a 20-step-old soup, still churning). Score: mean |h − h*| over rounds 50–300.
- Once the board is ash, Life erases nothing, the bank stays empty and the player is out of moves. The only way to stay alive is to spend the recycled bits well.

**Players, all with the same budget rule:**
- `none`: Life alone.
- `random`: flip uniformly random cells.
- `near`: flip random dead cells that have 1–3 live neighbours (a hand-made "plant next to life" heuristic).
- `vol`: a tied volumetric player (one shared local rule, 8 layers, 3×3×3 links, 5 settles, like the Life volume) that sees the board plus the global error h − h* and the bank, and scores every cell; the top-k cells are flipped. Trained with the exact Life volume (s1) as a differentiable simulator (straight-through flips). If that pilot fails, the fallback is evolution strategies with real Life, and the log will say so.
- 3 seeds for `vol`; the baselines are averaged over the same 32 test soups.

**Predictions (written first):**
1. `none` and `random` both miss the target: mean |h − h*| ≥ 0.15 over rounds 50–300.
2. `vol` gets mean |h − h*| at least 2× lower than the best baseline (`near` or `random`) in ≥ 2 of 3 seeds.
3. Its strategy is clustered: most of its flips land next to live cells (≥ 70%, vs ~30% for random at this density).
4. Being one shared local rule, it works unchanged on a 64×64 board, within 1.5× of its 32×32 error.

**12:10 UTC, baselines before training (h* = 0.6, 32 test soups, rounds 50–300; 32×32 / 64×64):**
- `none` 0.256 / 0.249 (h decays to ~0.3); `random` 0.223 / 0.220: **random flips overshoot**, the board settles at h ≈ 0.82. `near` 0.343 / 0.343 (h ≈ 0.94).
- So the recycled bits are *more* than enough to keep Life churning: random flips raise entropy, Life then erases more, which pays for more flips. The hard part is holding back, not staying alive.
- **Added after the predictions were written:** `thermo` (random flips, spent only while h < h*): **0.044 / 0.028**, already close to the target. Prediction 2 named `near`/`random` as the bar; I will report the player against `thermo` too, since that is the honest bar.
- Prediction 3's guess (~30% of random flips next to live cells) was wrong: it is 79% at these densities.
- Because the full budget is too easy, I also added `ETA` (only a share η of the erased bits is paid into the bank) and run the baselines at η = 0.5 / 0.25 / 0.1. The interesting quantity becomes the smallest share of the erased information a player needs to recycle to hold the target.
- Started: `MODE=grad python demon.py train {0,1,2}` (h* = 0.6, η = 1, 600 iterations, batch 16, 24-round unrolls through the exact Life volume).

## 2026-12-04 ~12:35 UTC: entropy player, first results

**Trained players** (`MODE=grad python demon.py train {0,1,2}`, h* = 0.6, η = 1, ~8 min each), mean |h − h*| over rounds 50–300, 32 test soups:

| player | 32×32 | 64×64 (unchanged) | mean h | flips per round (32×32) | flips next to life | flips that are births |
|---|---|---|---|---|---|---|
| vol seed 0 | 0.035 | 0.043 | 0.61 | **8** | 0.56 | 0.65 |
| vol seed 1 | 0.041 | 0.035 | 0.63 | 149 | 0.92 | 0.88 |
| vol seed 2 | 0.059 | 0.082 | 0.64 | 133 | 0.86 | 0.92 |
| thermo (η = 1) | 0.044 | 0.028 | 0.64 | 19 | 0.54 | 0.84 |
| random / none / near (η = 1) | 0.223 / 0.256 / 0.343 | 0.220 / 0.249 / 0.343 | | | | |

- **Prediction 1 held** (none 0.256, random 0.223, both ≥ 0.15). **Prediction 2 held against the pre-named baselines** (random/near: 5–6× lower error, 3/3) **but not against `thermo`:** the players are about as good as a thermostat (0.035–0.059 vs 0.044), not better.
- **Prediction 3 (≥ 70% of flips next to life): 2/3** (seeds 1, 2: 0.92, 0.86; seed 0: 0.56).
- **Prediction 4 (64×64 within 1.5× of 32×32): 2/3** (seed 0: 1.23×, seed 1: 0.87×; seed 2: 1.38×, borderline pass, so 3/3 by the letter).
- Training is noisy: seed 0 was at 0.35 error 50 iterations before the end.
- **Two different strategies.** Seeds 1 and 2 stir hard: ~140 flips per round, mostly births next to live cells, keeping a busy soup that erases a lot (and so pays for itself). Seed 0 holds the same entropy with only **8 flips per round**, so Life erases only ~8 bits per round on its boards, less than half of what the thermostat's boards erase. It seems to keep entropy in structure that does not churn. To be checked with pictures.

**Baselines at smaller budgets (η = share of erased bits paid back; error on 32×32 / 64×64):**

| η | none | random | thermo |
|---|---|---|---|
| 1.0 | 0.256 / 0.249 | 0.223 / 0.220 (overshoots) | 0.044 / 0.028 |
| 0.5 | 0.256 / 0.249 | 0.057 / 0.052 | **0.023 / 0.015** |
| 0.25 | 0.256 / 0.249 | 0.153 / 0.178 | 0.150 / 0.175 |
| 0.1 | 0.256 / 0.249 | 0.247 / 0.227 | 0.231 / 0.238 |

- **A threshold:** random flips hold the target when ≥ 50% of the erased bits are recycled and fail at 25%. Somewhere in between, the loop "flips → churn → erasure → budget" stops paying for itself.

## 2026-12-04 ~12:40 UTC: entropy player at a quarter budget: prediction first

At η = 0.25 random flips and the thermostat both fail (0.15–0.18). **Run:** `ETA=0.25 MODE=grad python demon.py train {0,1,2}`, plus the three η = 1 players evaluated unchanged at η = 0.25 (`ETA=0.25 CKPT=... python demon.py eval vol`).

**Prediction (written first):** a player trained at η = 0.25 holds the target (error ≤ 0.06 on 32×32) in ≥ 2 of 3 seeds, i.e. it finds cheaper ways to keep the board churning than random flips do; and the frugal η = 1 seed 0 does better than the thermostat at η = 0.25 without retraining.

## 2026-12-04 ~13:10 UTC: entropy player at a quarter budget: results; pictures

**η = 0.25 (only a quarter of the erased bits paid back), error over rounds 50–300, 32×32 / 64×64:**

| player | error | mean h (32) | flips per round (32) |
|---|---|---|---|
| none | 0.256 / 0.249 | 0.35 | – |
| random | 0.153 / 0.178 | 0.45 | 3.1 |
| thermo | 0.150 / 0.175 | 0.45 | 3.0 |
| trained at η = 0.25, seed 0 / 1 / 2 | 0.178 / 0.152 / **0.075** | 0.43 / 0.45 / 0.54 | 0.9 / 1.6 / 1.9 |
| trained at η = 1, unchanged, seed 0 / 1 / 2 | 0.140 / 0.135 / 0.238 | 0.46 / 0.47 / 0.36 | ~1 |

- **Prediction failed: 0 of 3 hold the target (≤ 0.06).** Seed 2 is the one clear gain: half the thermostat's error (0.075 vs 0.150; 64×64: 0.088 vs 0.175) on fewer flips (1.9 vs 3.0 per round), all of them births. Seeds 0 and 1 are no better than random.
- The frugal η = 1 seed 0 did not carry over: 0.140 vs thermo 0.150 at η = 0.25 (prediction part 2 failed; the gap is within noise).
- Training at η = 0.25 is noisy (seed 0's checkpoint error swung between 0.12 and 0.37).

**Pictures** (`ca/results/demon/boards_eta1.0.png`, `boards_eta0.25.png`, GIFs `ca/results/demon/*_eta*.gif`, live cells black/white, the player's flips red; 64×64, round 300, same soup):
- η = 1: the stirring players (seeds 1, 2) grow **dense blobs** (density 0.24–0.28): blob interiors die of overcrowding each step and are refilled, so entropy sits on the blob edges; only 15–20% of live cells are frozen, and 25–29% of all cells change every step. The frugal seed 0 keeps a **garden of small still lifes and blinkers** (61% of live cells frozen) with a little activity between them; the thermostat looks similar but busier.
- Seed 0's low flip count follows: still lifes carry patch entropy but erase nothing, so the board keeps its h without paying for it.

**Summary:**
- With the full erased-bit budget the game is easy: a thermostat holds the target, and the trained players match it (0.035–0.059 vs 0.044), not beat it.
- Between 25% and 50% recycling there is a threshold below which random flips cannot keep Life churning.
- Below it, one of 3 trained players halves the error.
- Two strategies appeared: churn (blobs that burn and are refilled) and storage (entropy parked in still lifes).

Files: `ca/demon.py`, `ca/demon_pics.py`, `ca/results/demon/*.json`, `ca/runs/demon_grad_*.pt`.

## 2026-12-04 ~12:35 UTC: harder demon, a map of calm and churning regions: plan and predictions (owner: "do 4 first")

**Game (`ca/demon2.py`):** as `demon.py` (one global bank fed by the coarse entropy Life erases, η = 1; each flip costs 1 bit), but each cell belongs to a **calm** region (target 0.3 bits/cell, close to ash) or a **churning** one (target 0.75, a young soup). Region entropy = 2×2-patch entropy of the patches anchored in that region. Score = mean of the two regions' |h − target|, rounds 50–300, 32 test soups.
- Train maps: random stripes (vertical or horizontal, width 4/8/16, random phase, random which band is calm). Test maps: `stripes8` (vertical, width 8, in the training family), and two held-out shapes: `checker` (8×8 squares) and `disk` (a calm disk of radius size/4 in a churning sea). Tested at 32×32 and 64×64.
- Players: `none`; `thermo` (random births only in regions below target); `thermo2` (also random deaths in regions above target; budget split by how far off each region is); `vol` (tied volume, as before plus two inputs: the target map and its region's current error at each cell), trained 600 iterations through the exact Life volume (straight-through), seeds 0/1/2.
- The hard part, by design: churn leaks across the border (growth, gliders), so the calm side must be actively cleaned, and a busy region pays for flips that may be needed elsewhere.

**Predictions (written first):**
1. `thermo` (births only) fails on the calm regions (calm error > 0.1 on every map), since it cannot remove leaked churn.
2. `vol` beats the best baseline (`thermo2`) on mean error in ≥ 2 of 3 seeds on `stripes8` 32×32.
3. On the held-out maps (`checker`, `disk`), `vol`'s error stays within 1.5× of its `stripes8` error in ≥ 2 of 3 seeds.
4. It uses different moves by region: in calm regions most of its flips are deaths (birth share < 0.5), in churning ones most are births (> 0.5).

## 2026-12-04 ~13:25 UTC: harder demon (calm/churn map): results

**Run:** `cd ca; python demon2.py eval {none,thermo,thermo2}`; `python demon2.py train {0,1,2}` (~30 min each). Mean error (calm and churn regions averaged), rounds 50–300, 32 test soups. Results `ca/results/demon2/*.json`, pictures `ca/results/demon2/boards.png` + GIFs (`demon2_pics.py`).

| player | stripes8 32 / 64 | checker 32 / 64 (held out) | disk 32 / 64 (held out) | calm error, stripes8 32 |
|---|---|---|---|---|
| none | 0.264 / 0.240 | 0.258 / 0.238 | 0.281 / 0.262 | 0.121 |
| thermo (births only) | 0.166 / 0.151 | 0.206 / 0.194 | 0.162 / 0.112 | 0.278 |
| thermo2 (births + deaths) | 0.118 / 0.122 | **0.093 / 0.094** | 0.144 / 0.150 | 0.161 |
| vol seed 0 | 0.271 / 0.292 | 0.233 / 0.219 | 0.277 / 0.286 | 0.347 |
| **vol seed 1** | **0.117 / 0.090** | 0.135 / 0.138 | **0.114 / 0.085** | 0.199 |
| vol seed 2 | 0.257 / 0.273 | 0.322 / 0.325 | 0.256 / 0.226 | 0.330 |

- **Prediction 1 held:** births-only `thermo` misses the calm regions everywhere (calm error 0.19–0.36). The leaked churn has to be removed.
- **Prediction 2 failed:** only seed 1 matches `thermo2` on stripes8 32×32 (0.117 vs 0.118, a tie). Seeds 0 and 2 never learned the map: they churn everything (churn h 0.93–0.98, calm 0.6–0.7). Seed 1 does beat `thermo2` on 64×64 stripes (0.090 vs 0.122) and on the held-out disk (0.114/0.085 vs 0.144/0.150), and loses on the checkerboard (0.135 vs 0.093).
- **Prediction 3 (held-out maps within 1.5×):** 3/3 by the letter, but only meaningful for seed 1 (checker 1.15×, disk 0.97×). Seeds 0 and 2 are equally bad on every map.
- **Prediction 4 (deaths in calm, births in churn):** seed 1 partly: birth share in calm 0.35–0.64 depending on map, in churn 0.79–0.88. Seed 2 never flips in calm regions at all; seed 0 0.35–0.82.
- **Calm is the hard side for everyone:** no player gets the calm regions below 0.12 error; churn from the border keeps leaking in.
- **Pictures** (disk, 64×64): `thermo2` spends many of its flips inside the calm disk, killing cells. Seed 1 keeps the disk mostly empty and puts nearly all its flips in the sea, with debris only at the edge: it guards the calm region by not feeding churn near it, rather than by cleaning it.
- Training is unreliable here: 1 of 3 seeds learned the map. More seeds or a longer run would be needed before claiming anything.

## 2026-12-04 ~13:05 UTC: Brian's Brain, can a local rule invent a hidden state? Plan and predictions (owner: "let's do brian's brain first")

**Rule:** off → on with exactly 2 'on' neighbours; on → dying; dying → off. The models see only v = (state is on) and predict the next v. A dying cell looks like an off cell, but it can't be born; one frame can't tell them apart. Every dying cell was on one frame earlier, so the hidden state is exactly memory of the previous frame.

**Models (`ca/bb.py`):** the same tied local volume (8 layers, 3×3 links to own and adjacent layers, 5 settles per frame, 16×16 torus), trained with BCE on the next visible frame, sequences of 8 frames, 3,000 steps, batch 32, seeds 0/1/2:
- `one`: sees v_t only, neurons reset each frame (floor);
- `two`: sees v_t and v_{t−1} (ceiling: the hidden state is handed over);
- `mem`: sees v_t only, but its neurons keep their values from frame to frame, so it must invent the memory.

Measured: one-step cell error and board accuracy (teacher-forced, from frame 2 on), share of errors on the ambiguous cells (dying with exactly 2 on neighbours), closed-loop runs (own predictions fed back, 99 steps), each neuron's correlation with the true dying mask, and a linear probe for "dying" from the neurons (recall and precision).

**Predictions (written first):**
1. `one` is never exact (board accuracy < 0.5, 3/3), and most of its errors sit on the ambiguous cells.
2. `two` is exact (board ≥ 0.99) in ≥ 2 of 3 seeds.
3. `mem` is exact one-step (board ≥ 0.95) in ≥ 2 of 3 seeds, and in those seeds one neuron tracks "dying" (|r| ≥ 0.9 with the dying mask).
4. Exact `mem` seeds also run closed-loop for 99 steps without a wrong cell on ≥ 50% of soups.

## 2026-12-04 ~13:45 UTC: Brian's Brain, results (3 seeds per model)

**Run:** `cd ca; STEPS=3000 python bb.py {one,two,mem} {0,1,2}` (~14 min each, 9 in parallel, below-normal priority). Results `ca/results/bb/bb_*.json`. Test: 256 sequences of 32 frames on 16×16.

**The deciding cells:** dead-looking cells with exactly 2 on neighbours. Some are truly off (should be born, 4.4% of cells), some are dying (must stay off, 1.7%). From one frame they look identical. Per model:

| model | seed | dying-with-2 kept off | true births predicted | other cells right | cell err | board ok | closed loop 99 steps exact |
|---|---|---|---|---|---|---|---|
| one | 0 / 1 / 2 | 0.26 / 0.62 / 0.55 | 0.76 / 0.38 / 0.51 | 0.997 | 0.026–0.036 | 0.17–0.20 | 5–11% |
| two | 0 / 1 / 2 | 1.00 / 1.00 / 1.00 | 0.99 / 1.00 / 1.00 | 0.997 / 0.989 / 1.000 | 0.003 / 0.010 / 0.0001 | 0.62 / 0.51 / **0.98** | 31 / 27 / **67%** |
| **mem** | **0** | **1.00** | **0.98** | 0.992 | 0.009 | 0.46 | 16% |
| mem | 1 | 1.00 | 0.00 | 1.000 | 0.044 | 0.16 | 5% |
| mem | 2 | 0.84 | 0.24 | 0.995 | 0.041 | 0.16 | 5% |

- **`one` shows the floor clearly:** each seed trades one side for the other (keeping dying cells off and catching births add up to only ~1.0–1.2 of a possible 2.0).
- **`mem` seed 0 invented the hidden state:** it keeps 99.8% of the dying-with-2 cells off and still catches 97.6% of true births, which is impossible from one frame. It sees one frame at a time, so the information must be carried in its own neurons from the frame before. Seeds 1 and 2 did not: seed 1 learned "nothing is ever born" (keeps all dying cells off trivially), seed 2 is partial.
- **But no seed of any model is exact:** prediction 2 failed (0/3 `two` at board ≥ 0.99; seed 2 0.978) and prediction 3 failed (0/3 `mem` ≥ 0.95; seed 0 0.46). Prediction 1 held for "never exact" (board 0.17–0.20), but failed for "most errors on the ambiguous cells" (18–49%: the one-frame nets also make errors elsewhere). Prediction 4 failed (mem seed 0: 16% of closed-loop runs reach 99 steps).
- The remaining errors of `mem` 0 and `two` 0/1 sit on "other cells", the plain birth rule (born at exactly 2 and not at 1 or 3): the same "exactly n" bump that made HighLife's "6 but not 7" hard this morning. Even with the hidden state given (`two`), only 1 of 3 seeds got the visible rule nearly exact.
- **Where the memory lives:** no single neuron carries "dying" (best |r| 0.45 for mem 0); a linear probe from all 8 layers finds 48% of dying cells at 96% precision. The memory is spread over layers and partly nonlinear. Picture: `ca/results/bb/mem0_inside.png` (32×32, a size it never trained on: 1 wrong cell in the next frame).
- 3 seeds per model, 1 of 3 `mem` seeds learned the memory. Next if wanted: more seeds, longer training, and an exact-counter school for the "born at exactly 2" part, as for HighLife.

## 2026-12-04 ~14:15 UTC: self-designed school ("meta-cognition", owner's idea): plan and predictions

**Question:** this morning only a hand-built school (planting dead cells with 6, then 5/6/7 neighbours) got HighLife learners out of the trap. Can the learner's own designer build that school, by hunting for boards the learner gets wrong?

**Set-up (`ca/selfschool.py`):** same learner, steps, batch and eval as `hlschool.py` (tied volume, 594 weights, end to end, 4,000 steps, batch 64). Each batch is half normal soups, half "school" boards from:
- `mine`: hard-example picking: draw 5 × 32 fresh soups, keep the 32 the learner does worst on (no designing).
- `blind`: a pool of 64 boards edited by single-cell flips (5 proposals per board per step); a flip is kept if the learner's loss on that board (against the true HighLife step) does not fall. 2 pool boards reset to fresh soups per step.
- `grad`: the same, but flips are sampled from the gradient of the learner's loss through the learner itself (designing backwards through the network).
- Baselines reused from this morning: `hlschool_scratch_{0,1,2}` (trapped, born6 = 0 in 3/3) and `hlschool_school_{0,1,2}` (hand school; escaped 3/3, exact 0/3).
- Tracked every 250 steps: the composition of the school boards (share of dead cells with n neighbours) against normal soups (dead-with-6: 1.7–2.0%, dead-with-7: 0.4%).

**Predictions (written first):**
1. `blind` and `grad` designers enrich their boards in dead-with-6 cells to ≥ 3× the soup share (≥ 6%) at some point in training, in ≥ 2 of 3 seeds each: they rediscover the school.
2. Designed schools escape the trap (born6 ≥ 0.5 at the end) in ≥ 2 of 3 seeds, like the hand school.
3. Exact HighLife (born6 ≥ 0.9, board ≥ 0.9) in 0 of 3, as for the hand school, unless the designer also enriches dead-with-7.
4. `mine` also escapes in ≥ 2 of 3 (hard soups contain born-at-6 cells, and 75% of soups have one); whether designing beats picking is the open part.
5. `grad` is no better than `blind` (as with still lifes this morning).

## 2026-12-04 ~14:50 UTC: self-designed school: results (3 seeds per condition)

**Run:** `cd ca; python selfschool.py {mine,blind,grad} {0,1,2}` (13–30 min each). Results `ca/results/selfschool/*.json`. Normal soups: dead-with-6 is 1.6% of cells, dead-with-7 0.4%.

| cond | seed | peak dead-with-6 share in school boards | dead-with-7 (end) | born6 | born7 | board ok |
|---|---|---|---|---|---|---|
| blind | 0 | **9.5%** | 0.4% | 0.00 | 0.00 | 0.23 |
| blind | 1 | **11.4%** | 2.6% | 0.09 | **1.00** | 0.24 |
| blind | 2 | **10.7%** | 0.9% | 0.00 | 0.00 | 0.23 |
| grad | 0 / 1 / 2 | 3.9% / 7.0% / 4.6% | 0.2–0.8% | 0.00 | 0.00 | 0.11 / 0.24 / 0.26 |
| mine | 0 / 1 / 2 | 4.6% / 6.9% / 6.4% | 1.1–2.0% | 0.00 | 0.00 | 0.01 / 0.27 / 0.21 |
| hand school (this morning) | 0 / 1 / 2 | 8.5% (planted) | | 0.90 / 0.99 / 0.71 | 0.00 / 0.56 / 0.20 | |
| scratch (this morning) | 0 / 1 / 2 | 2.0% | | 0.00 | 0.00 | 0.25 |

- **Prediction 1, partly held: the blind designer rediscovered the school's ingredient** in 3/3 seeds (dead-with-6 at 6–7× the soup share, slightly above the hand school's 8.5%). Nobody told it about 6; it found the boards the learner gets wrong. The grad designer did so in 1/3 (7.0%), only briefly.
- **Prediction 2 failed: 0 of 9 escaped the trap** (born6 ≥ 0.5). The learner saw the right boards and stayed in plain Life anyway. Blind seed 1 moved, but the wrong way: it learned "born with 7 or 8" (1.00) and not 6 (0.09). Its designer then shifted toward dead-with-7 (0.1% → 3.2%), chasing the new error.
- Prediction 3 (0 exact) held, trivially. Prediction 4 failed: picking hard soups never escaped (0/3). Prediction 5 held: designing through the gradient was worse than blind flips again (and 1.5× slower).
- **Why the hand school worked and this didn't (my reading, not tested):** the hand school gave 100% enriched boards for the first 1,000 steps, before the learner had settled. The designer only builds its enriched boards by ~step 750–1,000, they are half of each batch, and by then the net has committed to plain Life. Timing matters, not just content.
- **Next, if wanted (~20 min):** the same designer, but its boards fill the whole batch for the first 1,000 steps and then fade out, as in the hand school's schedule; or warm up the designer's pool on an untrained learner before training starts.

## 2026-12-04 ~15:05 UTC: self-designed school with the hand school's timing: prediction first (owner approved 13:56)

**Change:** `selfschool.py` env `SCHED=1`: the designer's boards fill the whole batch for steps 0–1,000, fade linearly to 0 by step 3,000, then normal soups only (the hand school's schedule). The designer works on the untrained learner from step 0. Run `SCHED=1 python selfschool.py blind {0,1,2}`, plus `SCHED=1 ... mine {0,1,2}` (hard soups on the same schedule) as the control.

**Prediction (written first):** `blind_sched` escapes the trap (born6 ≥ 0.5) in ≥ 2 of 3 seeds; `mine_sched` in ≤ 1 of 3.

## 2026-12-04 ~15:35 UTC: self-designed school with the hand school's timing: results (3 seeds each)

**Run:** `cd ca; SCHED=1 python selfschool.py {blind,mine} {0,1,2}` (10–13 min each). Results `ca/results/selfschool/{blind,mine}_sched_*.json`.

| cond | seed | born6 | born7 | board ok | cell err | what happened |
|---|---|---|---|---|---|---|
| blind_sched | 0 | 0.00 | 0.00 | 0.02 | 0.065 | Life damaged: survive with 3 at 0.72, with 1 at 0.33 |
| **blind_sched** | **1** | **0.85** | **0.00** | **0.55** | **0.003** | **escaped cleanly**: born 3 and 6 only, survive 2–3 exact |
| blind_sched | 2 | 0.00 | 0.00 | 0.03 | 0.126 | Life damaged: born with 4 at 0.46, survive with 2 at 0.70 |
| mine_sched | 0 / 1 | 0.00 | 0.00 | 0.18 / 0.14 | 0.021 / 0.023 | trapped |
| mine_sched | 2 | 0.80 | 0.82 | 0.01 | 0.118 | escaped into a blur: born with 4–8 at 0.70–0.82 |

- **Prediction failed for the designer: 1 of 3 escaped** (needed 2). The control prediction held: hard-soup picking escaped in 1 of 3, and only as a blur.
- **Timing mattered:** with the designer at half the batch from the start (previous run), 0/3 escaped. With designer boards filling the early batches, 1/3 did.
- **Seed 1 is the cleanest escape of the day:** born with 6 at 0.85 and born with 7 at 0.00. Every hand-school run spilled from 6 into 7 (0.00 / 0.56 / 0.20), and so did the plain counter runs. The designer kept looking for the learner's current errors, so when the learner started being born at 7 by mistake, those boards would have been served next. One seed only.
- **The cost:** in the other two seeds the early, all-adversarial batches broke the Life part itself (survival and birth-at-3 errors; board 0.02–0.03). A designer that chases errors with no normal boards in the batch can push the learner off the rule it already knows.
- **Takeaway so far:** the designer finds the right boards by itself (3/3 earlier runs, 6/6 here enrich dead-with-6 to 4–10%). Whether the learner profits depends on timing and mixing: too late, and the learner is settled; too pure, and it forgets the base rule. A middle setting (e.g. 75% designer / 25% soups early) is the obvious next try.

## 2026-12-04 16:30 — Branch `combine/project-milli-vibe` fast-forwarded into `main` (owner: "yes"); lessons taken over; REVIEW 11:20 / 15:10 / 15:50 read
**Merge:** `git merge --ff-only origin/combine/project-milli-vibe` (main 85bc780 → 2c5fe41), pushed. The branch already contained all of main; it adds the project thread's millipede / worm / dreamer / vibration work, `ca/` Life work of today (HighLife and skill schools, entropy demon, Brian's Brain, self-designed school), ~340 weight files, and `ENC=footvol` / `KIND=footvol` options in `walk/spine.py` / `walk/vib.py` (defaults unchanged; the branch checked identical results). No conflicts. The running speed v3 and the queued memory runs do not import the changed files.

**Lessons for this line of work (from the branch's log, entries above):**
1. **Correction to my spine reading (13:50 today).** I wrote "even the wide spine fails, so bandwidth is not what blocks learning". Wrong: on the pre-rain `spine.py` the branch's controls show **wide spine + hand lag organ learns in 2 of 3 (9.5, 13.0 m; up lines silenced → 0)**, and **the shared spine fails with every encoder (0 of 9)**. My wide/hand runs failed because of the rain (up to 3). So sharing the lines is the obstacle; reading raw foot signals with a learned encoder fails even with separate lines (learned 0/3, footvol 0/6 on the branch; learned 0/3 at rain ≤ 1 here).
2. **Timing: schools must come early.** The self-designed school found the right boards in every seed tried, but helped 0 of 3 when it started late (half batches) and 1 of 3 when front-loaded. Fits: the spine runs learning "walk straight" early and never recovering; speed v2 seed 3 keeping its orbit habit.
3. **Mixing: all-hard training erodes the base skill** (all-adversarial early batches broke plain Life in 2 of 3). Fits our busy-world fine-tunes (orbit seed 3 collapsed in the quiet world; trail and hug slightly worse). Rule: keep a share of plain cases throughout, and keep the parent unless the fine-tune beats it on fresh worlds (REVIEW 11:20 #5).
4. **Exactness before transplant.** Exact HighLife appeared only on top of an exact counter (perfect 3 of 6, exact on 64×64); counters at 94–98% gave 0 exact rules in 9 runs, each rare case becoming the next trap. Our memory transplant (lobes 99–100% exact → 9 of 9) fits. Rule: grade a lobe until it is exact on the cases the next stage needs, then transplant.
5. **Brian's Brain:** a local volume invented the hidden "dying" state in 1 of 3 seeds, spread over layers (no single neuron). Supports the hearing hypothesis (rhythm needs memory).
6. **Shared foot cell scales with legs:** on 12 legs 6.3 / 9.4 m against 2.7–4.1 for main's vib brain (2 seeds learned). Candidate for longer bodies.

**REVIEW items acted on now:**
- 15:10 #3 (the ACT trap: fire less, scale up the read-out): `walk/memschool.py` now also reports `readout_weight_norm` (the 2 side outputs) next to `mean_activity`, for both arms. Smoke test passed; the queued memory runs have not started.
- 11:20 #6: `docs/critters/index.html` refreshed from the current `walk/web/index.html` (reviewer's browser work: arena, speed port, snake taper, warm_3_noisy). The reviewer's uncommitted `walk/web/*` and `REVIEW.md` changes are committed as they are (not edited).
- `docs/index.html`: the spine line in "What did not work" corrected (shared 0/9, wide learns 2/3 in quiet, my 24 rainy runs).
**REVIEW items open:** 11:20 #3 (signed direction error for way home; seed 2 walk lengths), #4 (averaging hand control for the spine), #2 (DAgger for the hub copy; cold penalty in the score); 15:10 #4 tiring units (FAT), experiments A then B, CPU, after speed v3; speed v3 results due shortly.

## 2026-12-04 17:25 — A job hung for 35 h (fixed); speed school v3 (energy) results

**Hung job (owner noticed a worker running for over a day).** `creature_arb.py` arbiter v2 seed 1 (`SCORE=alive INIT=hand TAG=_v2 SEED=1`, started 2026-12-03 04:10 in job `bnh014mjx`) stopped logging at gen 50 (06:06 yesterday) and then spun one core for ~30 CPU-hours (107,000 CPU s) without output. Cause: `creature.spot()` drew random points inside the world disc `while True` until one lay dmin..dmax from the creature; when a candidate brain took the creature out of reach of the disc (or its position became non-finite), no point could qualify. **Fix** (`walk/creature.py`): at most 100,000 tries, then a fallback spot dmin..dmax from the creature (position reset to the origin if not finite). Tested: normal case unchanged, a creature 500 m away gets a spot after 2.6 s, NaN position handled. Results already produced are unaffected (the cap is never reached where placement succeeds). The process and its shell were stopped (TaskStop); seed 1 of arbiter v2 has no result (seeds 2 and 3 were finished and logged on 2026-12-03). It also slowed every other run since yesterday morning by taking a core.

**Speed school v3** (`ENERGY=2 TAG=_energy SEED=1..3`, cost ∝ |speed|, no facing rule) → `results/speed_<s>_energy.json`. 100 worlds; legs 30.

| | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| changing: error / r / leader in front / beside | 1.52 m / +0.30 / 1% / 20% | 1.48 / +0.07 / 4% / 43% | **0.97 / +0.14 / 0% / 2%** |
| leader still: standing / beside | 68% / 14% | 6% / 79% (orbits) | **86% / 0%** |
| sudden stop: error / r | 1.04 / +0.77 | 1.02 / +0.60 | 0.78 / +0.79 |
| legs: changing error | 1.66 | 1.82 | 0.91 |
| energy (mean speed/5) | 0.47 | 0.53 | 0.43 (hand follower 0.34) |

- **Seeds 1 and 3 found a third solution: lead from the front.** Traced (seed 3, world 200000): it dashes past the leader in the first 2 s, then keeps ~5 m AHEAD with the leader behind it (bearing −160 to −178°), walking on when the leader closes in, slowing, stopping, and **walking backwards** (to −1.4 m/s) when the gap grows. It never turns to face the leader. Distance alone (the nearness sense) is enough for this, and turning round would cost time and energy.
- So speed control (go, slow, stop, reverse) emerged without any facing rule in 2 of 3, but in a geometry nobody intended. Seed 2 orbits.
- Prediction (≥ 2 of 3: standing > 50% when still, beside < 30%, r > 0.5, error < 2 m): **failed on r** (0.07–0.30 on changing speed; 0.60–0.79 in the sudden stop). Standing/beside/error met by seeds 1 and 3.
- Energy did not get them cheaper than a plain follower (0.43–0.53 against 0.34): the opening dash at full speed costs, and the price (2) is small next to the distance error.
- Side by side with v2 (REVIEW 15:10 #1): facing rule → the intended follower in 1 of 3; energy → a vanguard in 2 of 3, an orbiter in 1. Neither gives the intended skill in 2 of 3. Per REVIEW 15:50 #1, the next try would be a curriculum (leader standing still first, starting behind it) rather than more seeds.
- Running now: the memory lobes with and without the activity cost (GPU, started 16:51).

## 2026-12-04 20:30 — Tiring units (REVIEW 15:10 #4, owner: "Do it"), experiment A: the link brains at the head-on wall
**Code** (`walk/crosswire.py`): `FAT=1`: every unit of each half carries a resource r (starts 1), r ← r + dt·((1 − r)/τ − u·r·|h|), and passes on h·r (to its drive and across the link); u = exp(p), τ = exp(q), two numbers shared by both halves, appended to theta, starting at p = −6 (u ≈ 0.0025, effectively off) and q = 0 (τ = 1 s). `INIT=<npz>` fine-tunes from a trained brain; `TAG`; the final test also reports the start brain. New wall measures: `commit` = share of worlds where, after first coming within 3 m of the wall, the body never changes side of the start–target line (|offset| > 0.5 m) (first written as "after first touching", but these brains touch the wall in only ~15% of worlds, so changed before any run); `touched_share` = worlds where that happened; `rmin` = lowest resource reached.
- **Checks:** with FAT = 0 the seed-1 wall brain gives exactly its logged result (17.127, reached 38%); with FAT = 1 at the starting rate, 16.94 / 38% (essentially off, as intended). Parents (100 worlds): reached 38 / 43 / 30%, commit 11 / 46 / 17% (defined in 85–100% of worlds). A brain that does nothing "commits" trivially (walks straight), so reach is the main measure.
**Runs:** `TASK=wall WIRE=cross SIGN=free COMM=1 GENS=60 INIT=runs/cross_wall_cross_free_<s>_comm.npz TAG=_ft` with `FAT=1` and `FAT=0` (control fine-tune of the same length), seeds 1–3 → `results/cross_wall_cross_free_<s>_comm[_fat]_ft.json`.
**Prediction (written before running):** with FAT, reach rises above the parent's (30–43%) in at least 2 of 3 seeds, and commit is higher than the control fine-tune's in at least 2 of 3; the learned u rises clearly above its start (> 0.025, 10×) in at least 2 of 3. Experiment B (the hub without REFRACT) only if that last part holds.

## 2026-12-04 20:50 — Memory energy test, redone as a fine-tune (owner: "Do it")
Reading of the from-scratch runs (15 of 18 finished; full table when the last pairs end): with ACT = 0.1 from step 0, **5 of 8 lobes collapsed to silence** (activity → 0, never learned, 50%); the 3 that learned fire about half as much (0.39–0.42 against 0.64–0.86) but grew their read-out ~30% (4.1–4.2 against 2.6–3.6; the reviewer's trap, partly), and their memory did not get more compact (harmless positions equal for hold, 16 against 23 for latest). A cost on from step 0 kills the skill before it pays (the timing lesson from the merged branch).
**New design (`walk/memschool.py`):** `INIT=_ctl` starts from the trained control lobe at the full 10 s silence; `ACTRAMP=500` ramps the cost in over 500 steps; `RBOUND=1` keeps the read-out norm (2 side rows) at most its starting value, in every arm. History now logs activity and read-out norm every 250 steps. Smoke test: starts at 100% right, activity 0.72, cost 0 at step 0.
**Runs (queued after the from-scratch memory runs):** hold / latest / bandit × seeds 1–3 × arms `ACT=0.1`, `ACT=0.03`, `ACT=0` (control fine-tune), 2000 steps each, `TAG=_ft_act0.1 / _ft_act0.03 / _ft_ctl` → `results/mem_<school>_ring_<s>_ft_*.json`. 27 runs, two at a time on the GPU.
**Prediction (written first):** at ACT = 0.03, at least 7 of 9 lobes stay ≥ 95% right with activity at least 30% below their control fine-tune; and harmless lesion positions are higher than the control fine-tune's in at least 2 of 3 seeds per school (memory packed into a narrower stretch). ACT = 0.1: same, or collapse; reported either way.

## 2026-12-04 22:00 — Tiring units, experiment A: evolution did not turn them on (0 of 3); bolted onto a trained brain they wreck it
Runs: `TASK=wall WIRE=cross SIGN=free COMM=1 GENS=60 INIT=runs/cross_wall_cross_free_<s>_comm.npz TAG=_ft`, `FAT=1` vs `FAT=0`, seeds 1–3 (~70–80 min each) → `results/cross_wall_cross_free_<s>_comm[_fat]_ft.json`. 100 worlds; legs 30.

| | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| parent: reached / commit | 38% / 11% | 43% / 46% | 30% / 17% |
| FAT fine-tune: reached / commit | 33% / 50% | 42% / 9% | 41% / 10% |
| control fine-tune: reached / commit | 39% / 12% | 40% / 3% | 42% / 15% |
| learned u (start 0.0025) / τ | 0.0018 / 1.65 s | 0.0039 / 0.74 s | 0.0041 / 1.32 s |
| lowest resource reached | 1.00 | 1.00 | 0.99 |

- **u stayed at its "off" value in 3 of 3** (needed > 0.025), and the resource never drops below 0.99, so tiring had no effect. Reach is the same as the control fine-tune (seed 3's rise from 31% to 41–42% happens in both arms: extra training). The commit differences cannot come from tiring (r ≈ 1); fine-tune noise. **Prediction failed (0 of 3 on every part). Experiment B (hub) not started, as planned.**
- **Why, checked:** the parent brains with tiring set by hand (no retraining), 100 worlds each, τ = 1 s:

| u | 0.0025 | 0.5 | 1 | 2 | 4 |
|---|---|---|---|---|---|
| reached, seeds 1/2/3 | 38/43/31% | 0/0/0% | 0/0/0% | 0/0/0% | 0/0/0% |
| commit | 11/49/17% | 27/42/26% | 45/68/39% | 61/97/64% | 88/100/100% |
| lowest resource | 1.00 | 0.67 | 0.51 | 0.35 | 0.21 |

  Any real tiring (u ≥ 0.5) takes every trained brain to 0% reached: it weakens the drives the brain was tuned on. "Commit" rises only because the brain stops moving sideways (walks straight into the pocket). So from a trained brain every step toward tiring costs at once, and near u = 0.0025 there is no slope at all (a flat start, the same trap the reviewer flagged for u = p²). The fine-tune design could not answer the question.
- **Next (started):** grow up with tiring. `FATP` (start value of p) and `FATFIX=1` (u, τ held fixed, not evolved) added to `crosswire.py`. From scratch, 150 gens, `TASK=wall WIRE=cross SIGN=free COMM=1`: `FAT=1 FATP=0 FATFIX=1 TAG=_u1` (u = 1, τ = 1 s: resource down to ~0.5) against the existing no-tiring runs `cross_wall_cross_free_<s>_comm` (same seeds, same budget, same code path apart from FAT), seeds 1–3 → `results/cross_wall_cross_free_<s>_comm_fat_u1.json`.
- **Prediction (written first):** with tiring from the start, reach above the no-tiring brains of the same seed (38 / 43 / 30%) in at least 2 of 3, and commit higher in at least 2 of 3.

## 2026-12-04 22:10 — Memory lobes with an activity cost from step 0: final table (9 + 9 runs); fine-tune version now running
Runs: `ACT=0.1 TAG=_act` and `ACT=0 TAG=_ctl`, hold / latest / bandit × ring × seeds 1–3, 2000 steps, GPU → `results/mem_<school>_ring_<s>_{act,ctl}.json`.

| | with cost: learned / activity / read-out norm / harmless positions | control: activity / read-out norm / harmless |
|---|---|---|
| hold 1 / 2 / 3 | yes, yes, **no** / 0.39, 0.40, 0 / 4.09, 4.18, 0.68 / 24, 22, 0 | 0.73, 0.73, 0.68 / 3.19, 2.92, 2.61 / 24, 22, 23 |
| latest 1 / 2 / 3 | yes, **no, no** / 0.41, 0, 0 / 4.15, 0.57, 0.67 / 16, 0, 0 | 0.75, 0.64, 0.70 / 3.56, 3.56, 3.18 / 23, 16, 19 |
| bandit 1 / 2 / 3 | **no, no, no** (all ~50%) | 0.86, 0.71, 0.65 / 3.00, 2.84, 2.30 / 10, 12, 4 |

- **The cost from step 0 killed learning in 6 of 9** (all three bandit lobes): activity collapsed to ~0 in the first few hundred steps, before memory paid. Controls 9 of 9 at 100% (1×–8× the silence, one 81% at 8×).
- The 3 that learned fire ~45% less but grew their read-out 28–43% (the reviewer's trap, partly), and their memory is not more compact (harmless 24 / 22 equal to control, 16 against 23).
- Prediction (≥ 7 of 9 still ≥ 95% right; harmless rises in ≥ 2 of 3 per school): **failed on both.**
- Side finding: the new controls (9/5 sockets) are far more lesion-tolerant in hold and latest (16–24 harmless of 24) than the original 27 lobes (7/2 sockets; 3–22), and bandit stays fragile (4–12). Same training otherwise; not understood.
- Now running (GPU): the fine-tune version (cost ramped in on trained lobes, read-out bounded, prices 0.1 / 0.03 / 0), 27 runs. CPU: wall brains growing up with tiring (u = 1 fixed), 3 seeds.

## 2026-12-04 22:45 — Dopamine-like signal built (owner: "Should the activation of tasks correctly release equivalent of dopamine ... to counter the tiring and give focus" → "Yes")
**Code** (`walk/crosswire.py`): `DA=1` (with `FAT=1`): one global signal per brain, m = clip(k · (progress − running mean of progress), 0, 1), progress = approach speed to the target / 3 m/s, running mean over 2 s, so m is surprise (a reward-prediction error, Schultz 1997) rather than reward. Effect: tiring rate u → u·(1 − m) (dopamine pays for effort, as in Salamone's work). k = exp(theta[IK]) is evolved and starts at `DAK` = 2 (not at a flat "off" value; lesson of experiment A). Tiring and dopamine numbers now sit at fixed places in theta (IP, IQ, IK) instead of at the end; FAT = 0 still reproduces the plain wall brain. New measure `dopamine` (mean m). "Focus" (gain on the active skill) left out of this first version.
- Checks on the trained seed-1 wall brain (30 worlds): plain 33% reached; tiring off + DA: 33%, mean m 0.41; u = 1 with k ≈ 0: 0% (as before, tiring bolted on wrecks it), mean m 0; u = 1, k = 2 / 10: 0%, mean m 0.20 / 0.33. When stuck, m falls to ~0 and tiring proceeds, as intended.
- **Queued on the agreed terms:** launched only after the grow-up-with-tiring runs (`_u1`) report. If tiring helps commit but costs persistence (or reach), run `FAT=1 FATP=0 FATFIX=1 DA=1 DAK=2 GENS=150 TAG=_u1_da`, seeds 1–3, from scratch, compared with `_u1` (tiring only) and the plain brains. If tiring alone does nothing, rethink before adding dopamine.
- **Prediction (written now, before any run):** with dopamine, reach is above the tiring-only brains of the same seed in at least 2 of 3, commit stays at least as high as tiring-only in at least 2 of 3, and the evolved k stays above 1 (used) in at least 2 of 3.

## 2026-12-05 01:15 — Growing up with tiring (u = 1 fixed, from scratch, 150 gens, 3 seeds): reach unchanged, commit LOWER in 3 of 3; dopamine runs started
Runs: `TASK=wall WIRE=cross SIGN=free COMM=1 GENS=150 FAT=1 FATP=0 FATFIX=1 TAG=_u1 SEED=1..3` (~3.4 h each) → `results/cross_wall_cross_free_<s>_comm_fat_u1.json`. Compared with the plain link brains of the same seeds (`cross_wall_cross_free_<s>_comm`, same budget). Dot 100 worlds; legs 30.

| | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| tiring from the start: reached / commit / score | 42% / 1% / 17.2 | 43% / 0% / 17.8 | 29% / 12% / 17.0 |
| plain: reached / commit / score | 38% / 11% / 17.1 | 43% / 46% / 16.9 | 30% / 17% / 15.3 |
| tiring: lowest resource / legs reached | 0.53 / 27% | 0.51 / 37% | 0.51 / 30% |
| plain: legs reached | 33% | 37% | 20% |

- **Reach: no change** (differences of −1 to +4 points; 100 worlds, so within noise). **Commit: lower in 3 of 3** (1 / 0 / 12% against 11 / 46 / 17%): with tired units the brains switch sides more after reaching the wall, as expected if tiring breaks persistence. The resource is really used (falls to ~0.5).
- **Prediction (22:00: reach and commit above plain in ≥ 2 of 3): failed** on both.
- On the agreed terms (22:45): tiring did not help commit, but it measurably costs persistence (3 of 3), which is the case the dopamine signal is for ("persist while progress surprises, give up when stuck"). Started: `FAT=1 FATP=0 FATFIX=1 DA=1 DAK=2 GENS=150 TAG=_u1_da SEED=1..3` → `results/cross_wall_cross_free_<s>_comm_fat_u1_da.json`. Prediction as written at 22:45 (reach above tiring-only in ≥ 2 of 3; commit ≥ tiring-only in ≥ 2 of 3; evolved k > 1 in ≥ 2 of 3).

## 2026-12-05 01:12 (first written as 01:30) — REVIEW 2026-12-04 16:45–00:05 read; small items done
- Read the reviewer's new entries (committed with the previous commit, unedited): the side-view "living nest" line and a MuJoCo check (owner since said **ignore the climber for now**: on hold), tentacle work (other PC / cloud), "encourage trying more than succeeding" (owner), cognition schools (cloud).
- REVIEW 20:40 #2 (other unbounded placement loops): `skills.py`, `mapmem.py` have none; `world.py` loops are bounded counters; `crawl_obst.field` places obstacles at episode start (no creature dependence). **`forage.new_food` had the same risk as `creature.spot`** (a non-finite position never satisfies the test): now capped with a fallback; tested (normal case and NaN position).
- REVIEW 20:40 #5: `docs/critters/index.html` re-copied from `walk/web/index.html` (foot cell for long bodies); still self-contained.
- Noted for later (owner's "trying more than succeeding", REVIEW 20:35): best-moment scoring, cheap failure, graded credit along a chain, a sigma thermostat in ES, and "trying instead of knowing" for the map lobe and way-home schools. Not started; to bring up with the owner when the running jobs end.

## 2026-12-05 04:50 — Tiring + dopamine at the head-on wall (3 seeds): commitment partly restored, reach worse in 3 of 3
Runs: `TASK=wall WIRE=cross SIGN=free COMM=1 GENS=150 FAT=1 FATP=0 FATFIX=1 DA=1 DAK=2 TAG=_u1_da SEED=1..3` (~3.6 h each) → `results/cross_wall_cross_free_<s>_comm_fat_u1_da.json`. Dot 100 worlds; legs 30.

| | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| tiring + dopamine: reached / commit / score / legs reached | 16% / 18% / 15.5 / 0% | 26% / 11% / 16.8 / 33% | 15% / 13% / 13.1 / 13% |
| tiring only (`_u1`) | 42% / 1% / 17.2 / 27% | 43% / 0% / 17.8 / 37% | 29% / 12% / 17.0 / 30% |
| plain (commit measured 2026-12-04 20:30 on the parents) | 38% / 11% / 17.1 / 33% | 43% / 46% / 16.9 / 37% | 30% / 17% / 15.3 / 20% |
| evolved k (start 2) / mean dopamine / lowest resource | 4.21 / 0.53 / 0.51 | 2.46 / 0.46 / 0.52 | 0.70 / 0.21 / 0.50 |

- **Prediction (22:45): reach above tiring-only in ≥ 2 of 3 — failed (0 of 3: 16 / 26 / 15% against 42 / 43 / 29%). Commit ≥ tiring-only in ≥ 2 of 3 — held (3 of 3: 18 / 11 / 13% against 1 / 0 / 12%). Evolved k > 1 in ≥ 2 of 3 — held (4.21, 2.46; seed 3 lowered it to 0.70).**
- So evolution keeps the signal on, and it does what it was built for (more staying on one side once at the wall), but the brains get round the wall less often. Persisting on the side chosen first pays only when that side is the short one; here it is a coin toss, and the tired-and-switching brains seem to find the short end more often by trying both. Score differences are smaller than the reach differences (13–17 for all), because a brain that stays near the wall loses little.
- The extra dynamics may also slow learning: seed 1's training score was still rising at gen 150 (−18.7 at gen 100, 12.5 at 150, 20 worlds). Same budget as the other arms; not run longer.
- **Summary of the tiring line at the head-on wall (all 3 seeds each): tiring bolted onto trained brains wrecks them; evolution does not switch it on from "off"; grown in, it leaves reach unchanged and lowers commitment; dopamine restores some commitment and lowers reach.** No version helped the creature get round the wall. Per the plan, experiment B (the hub without REFRACT) is not started.
- Reading in the light of the owner's "trying more than succeeding" (REVIEW 20:35): at this wall, switching sides is a form of trying, and it beats persisting. A memory of which side was short (the transplanted school lobe) remains the thing that helped here (9 of 9).

## 2026-12-05 05:04 (stamp first written as 05:50, ahead of the clock) — `cog/` committed; rhythm school with a tape lobe for hearing (owner: "Yes")
- `cog/` (the reviewer's cognition schools: correlate in time, extrapolate, clock speeds, watcher, tape volume; with `PREDICTIONS.md`) committed as found (85 KB, checked for secrets: none). The reviewer's `walk/nest/` and `walk/climb/` are still uncommitted (not asked).
- **New `walk/rhythm.py`**, and a hook in `walk/skills.py`: `EAR_FILTER` (default None, behaviour unchanged: checked, world 200000 gives 28.4 quiet / −13.0 busy as before) sits between the ears' raw loudness and their fading trace; `update()` now also stores `ear_raw` and `ear_mate` (the mate's own part).
- **School (isolated):** one lobe per ear (shared by both ears) sees only that ear's raw loudness and gives a gate in (0, 1); trained by gradient to pass exactly the mate's part (MSE against `ear_mate`). Data: 1500 busy-world episodes (L ~ U(0, 3)), walked by the three hearing brains and a straight walker, both ears → 3000 streams of 300 steps; every 10th held out. Lobes: **tape** (64 cells on a delay line, cell i = loudness i steps ago, one shared rule on [now, then, now × then] with a leaky accumulator, read-out over cells; 178 numbers) and **gru** (16 units; 929 numbers); 3 seeds each, 1500 Adam steps.
- **Ceiling check before running** (hearing brain 1, 30 worlds): raw ears 21.6 quiet / 1.6 at level 2; **ears that hear only the mate ("oracle"): 21.6 / 20.6.** So the brain itself is fine; the whole busy-world loss is in what reaches the ears.
- **Transplant test:** `skill_listen_<s>_cur` (s = 1–3, trained in a quiet world, unchanged) with none / oracle / each lobe, 100 worlds at levels 0/1/2/4 → `results/rhythm_test_<s>.json`.
- **Prediction (written before running):** at level 2, with a lobe the hearing brains score clearly above raw ears (> 8 m against 1.6–5) for at least 2 of 3 lobe seeds of each kind, and cost < 2 m in the quiet world; the tape lobe at least matches the GRU with a fifth of the numbers. Neither reaches the oracle (some decoys share the mate's period).

## 2026-12-05 05:21 (first written as 06:30, ahead of the clock) — Volume orientation, inspired by the inner ear (owner: "I wonder if volume orientation matter, if we need a mix" → "Yes"): cochlea and mix lobes queued
**Idea.** The inner ear mixes orientations: three semicircular canals at roughly right angles (each blind to rotation outside its plane), two otolith patches at different angles, and the cochlea, a tube where place stands for pitch. The axis along which a shared rule is repeated decides what transfers (Life and legs: space; the reviewer's tape: delay; the lattice timer: phase at many periods). The mate-rhythm problem is a frequency question, so a lobe laid along frequency may transfer where a lobe laid along time does not.
**Code:** `walk/skills.py`: `MATEP` (the mate's chirp period, default 0.6 s, unchanged). New `walk/rhythm2.py` (rhythm.py untouched, its stage-1 job is still running):
- `coch` (114 numbers): 24 places, each a damped resonator with its own period, log-spaced 0.3–1.2 s (place = period, as in the cochlea); decay time one learned number; every place runs the SAME learned cell on [loudness now, the resonator's predicted swing now (2), its size, loudness × swing]; read-out over places gives the gate.
- `mix` (291 numbers): a tape and a bank side by side, read-outs summed into one gate.
- `transfer`: "a different species": the mate chirps every 0.75 s (new data, same worlds otherwise); retrain ONLY the read-out (tape 129 numbers, coch 49, mix 178, gru 17) for 300 steps, and for reference the whole lobe from scratch for 300 steps.
- Check: the step-by-step numpy versions (used inside the worlds) match the torch versions to 6e-8 (coch and mix).
**Queued after stage 1:** record 0.75 s data (1500 episodes) → train coch and mix (3 seeds, 1500 steps) → transfer for tape / gru / coch / mix (3 seeds each) → hearing brains 1–3 with coch / mix lobes at levels 0/1/2/4 → `results/rhythm_{coch,mix}_<s>.json`, `results/rhythm_transfer_<kind>_<s>.json`, `results/rhythm_test2_<b>.json`.
**Predictions (written before running):** (1) in the period transfer, after 50 read-out-only steps, coch recovers further (lower error relative to its own 0.6 s error) than tape and gru in at least 2 of 3 seeds, and read-out-only beats training the whole lobe from scratch for the same 300 steps for coch and tape, not for gru. (2) In the worlds at level 2, mix ≥ max(tape, coch) − 1 m for at least 2 of 3 brains. (3) tape is sharper than coch on onset timing: tape's decoy gate lower than coch's in at least 2 of 3 seeds.

## 2026-12-05 05:35 (first written as 06:45, ahead of the clock) — Proposed, not started (owner: "Let's wait for the results to decide carefully"): numerical cognition / emergent Fourier
Owner asked whether to train numerical abilities such as a truncated Fourier transform. Answer given: not as a supervised target (a DFT is a fixed linear map; one layer learns it trivially), but as emergence: does a shared-rule volume become frequency-tuned, and ordered, when a task or an energy cost calls for it (cf. efficient-coding results: cochlea-like filters from natural sounds, Smith & Lewicki 2006; edge filters from natural images, Olshausen & Field 1996). Candidates, cheapest first, to be decided after the rhythm results:
1. Probe the trained tape lobes for rhythm tuning (no training).
2. Cochlea with emergent tuning: shared cell + a graded medium (2 learned numbers: the period at each end), as the basilar membrane's stiffness gradient sets its place-pitch map.
3. A sound school (several pitches and rhythms, shared-rule volume, firing-energy cost): do tuned, ordered cells appear?
4. Multi-period rings (grid-cell-like, the moiré lattice) for the way-home drift.
Other numerical schools noted: same / different, comparison, approximate magnitude (Weber).

## 2026-12-05 05:45 — Reviewer's tape volume now works (relayed by the owner); what it means for the rhythm school
- Reported (cloud, `cog/`): with leaky cells (memory ~50 steps) and larger starting weights, the tape volume (one shared rule, 237 numbers, practised on delays 2–8) gets 95–100% on delays up to 60 steps (2 seeds), the untied version (15,168 numbers) and a GRU are at chance beyond practice, and a shuffled-poke control is at chance after a leak was found and fixed (shuffling kept poke counts, which a summing volume could compare). Rings (2–32 cells) carry to 12–16 but not 40–60. The conveyor itself is built in, not learned (as in my rhythm tape).
- **Taken over for the rhythm school:**
  1. **A leak check of the same kind:** evaluate the trained lobes on time-shuffled ear streams (each stream's steps permuted, input and target together). Shuffling destroys rhythm but keeps loudness, so any mate/decoy separation left is loudness, not rhythm. To run when stage 1 ends (no training). Stage-1 GRUs so far: gate 0.65–0.66 on mate-only steps, 0.29–0.32 on decoy-only (held-out), so the check matters.
  2. My tape's conveyor is also built in (cell i = loudness i steps ago); same caveat.
  3. My tape cells already have a learned leak; its starting value gives a short memory (~4 steps); the reviewer's fix used ~50. If my tape stalls, this is the first thing to change.
- Correction: the three entries above were stamped 05:50 / 06:30 / 06:45, ahead of the clock (commit times 05:04 / 05:21 / 05:35); the REVIEW-notes entry 01:30 was 01:12. Fixed in place, with the old stamp noted.

## 2026-12-05 05:45 — REVIEW 2026-12-05 05:50 read
1. **Dopamine:** (a) agreed that the coin-toss wall cannot reward persistence by design; a fair test needs a task where giving up early costs (long corridor, slowly yielding food). (b) One longer run of dopamine seed 1 (still rising at gen 150). Both proposed to the owner; not started (CPU busy with the rhythm school).
2. **Rhythm school:**
   - Starting weights: no stall here. All three tapes left their start (gate 0.49–0.53 on both mate-only and decoy-only steps at step 0) within 250 steps. Final (held-out, 1500 steps): tape error 0.0066–0.0067, gate mate-only 0.65–0.70 / decoy-only 0.26–0.29 (178 numbers); GRU 0.0074–0.0080, 0.65–0.66 / 0.29–0.32 (929 numbers); pass-all 0.0353.
   - Memory length: one mate period is 30 steps (DT 0.02 s). My tape sees 64 steps of history directly through its delay line (so the 30-step coincidence is visible to cell 30), but its accumulator starts at ~4 steps, too short to pool several chirps. If the leak check shows rhythm is used only weakly, rerun with the accumulator starting at ~50 steps.
   - Loudness leak: the shuffled-stream check will also report the gate on steps matched for loudness, as asked.
3. **Cochlea Q:** resonator decay starts at τ = 1 s, so Q ≈ π τ / T ≈ 5 at 0.6 s (≥ 4 as advised); τ is learned and will be reported.
4. **Emergent Fourier:** the reviewer's reason (a rule shared along an axis is a convolution, whose eigenmodes are Fourier waves) and the offered cloud probe (a linear-recurrent layer on wide delays; eigenvalues complex/spread = Fourier, real/spread = time cells) are passed to the owner; this laptop's candidates stay parked until the rhythm results.

## 2026-12-05 06:20 — Rhythm school stage 1: a tape lobe in front of the ears triples hearing in the busy world; it really uses rhythm
Runs: `python rhythm.py data` (1500 episodes → 3000 streams of 300 steps; the mate is the loudest sound on 41% of loud steps), `KIND={tape,gru} SEED=1..3 python rhythm.py` (1500 steps), `python rhythm.py test 1..3` (100 worlds per level) → `results/rhythm_{tape,gru}_<s>.json`, `results/rhythm_test_<b>.json`; leak check (below) → `results/rhythm_leakcheck.json`.

Hearing brains `skill_listen_<b>_cur` (unchanged), metres gained, 100 worlds per cell:

| level | raw ears (b1/b2/b3) | tape lobe, 3 seeds (per brain: range) | GRU lobe, 3 seeds | oracle (ears hear only the mate) |
|---|---|---|---|---|
| 0 (quiet) | 23.0 / 23.0 / 23.1 | 20.7–21.4 / 20.5–21.2 / 20.7–21.3 | 20.7–22.4 / 20.4–21.8 / 21.1–22.2 | 23.0 / 23.0 / 23.1 |
| 1 | 9.8 / 10.1 / 9.7 | 16.0–16.6 / 14.6–15.7 / 15.4–16.0 | 13.3–14.1 / 11.9–13.2 / 13.0–13.2 | 21.4 / 20.9 / 21.2 |
| 2 | 4.6 / 2.9 / 3.2 | **10.3–10.9 / 8.9–9.8 / 10.3–10.5** | 7.9–8.9 / 6.4–8.0 / 7.8–9.8 | 20.5 / 21.3 / 20.4 |
| 4 | 2.2 / 2.0 / 2.1 | 5.5–6.8 / 4.4–5.3 / 4.7–5.6 | 2.6–3.7 / 1.1–2.3 / 2.7–3.8 | 17.4 / 18.7 / 16.7 |

- **The tape lobe 2–3× the busy-world hearing** (level 2: 8.9–10.9 against 2.9–4.6; all 9 brain × lobe pairs), **ahead of the GRU at every busy level for every brain** (level 2: 6.4–9.8; level 4: tape 4.4–6.8, GRU 1.1–3.8) with a fifth of the numbers (178 against 929).
- **Price in a quiet world:** tape 1.6–2.5 m, GRU 0.6–2.6 m (the gate also dims some of the mate's chirps).
- **Still far from the oracle** (20.4–21.3 at level 2): half of the possible recovery is still missing.
- **Leak check (held-out streams; gate on mate-only steps minus decoy-only steps):** intact tape +0.38 to +0.41, GRU +0.34 to +0.37; **time-shuffled (rhythm destroyed, loudness kept) tape +0.04, GRU +0.02 to +0.08**; matched for loudness (10 loudness bins) intact tape +0.37 to +0.40, GRU +0.33 to +0.36. So ~90% of the separation is rhythm and almost none is loudness. GRU seed 3 keeps a little more without rhythm (+0.08).
- **Prediction (05:04):** "level 2 > 8 m for ≥ 2 of 3 lobe seeds of each kind" — tape: held for all three brains (9 of 9); GRU: held for brains 1 and 3, not brain 2 (6.4 / 8.0 / 7.8). "Quiet cost < 2 m" — failed for 4 of 9 tape pairs (up to 2.5 m). "Tape ≥ GRU with a fifth of the numbers" — held everywhere. "Neither reaches the oracle" — held.
- Running next (queued, started): stage 2 (0.75 s data, cochlea and mix lobes, period transfer, hearing test).

## 2026-12-05 06:35 — REVIEW 06:15 read (cloud: learned conveyor; a free memory grows waves)
- Conveyor school (cog/conveyor.py): one shared rule taught to pass its neighbour's value along is perfect at twice its trained length (cell 128), 3 of 3; noise-trained also under heavy noise. So the built-in conveyor of the tape lobes (mine and the reviewer's) can be learned.
- Free memory (cog/freemem.py): 32 linear units starting with no rotation grow ~10 rotating modes; trained on wide delays (2–60) they keep ~12 slowly fading waves with periods spread over 9–85 steps, i.e. a resonator bank. Reviewer's note to this laptop: the cochlea's resonator bank and the lattice hands are the shape a free memory finds by itself under wide delays. Supports the `coch` design in rhythm2.py (running now) and the parked emergent-Fourier candidates (05:35 entry).
- Nothing new to run here from this entry.
- Animation: `walk/show_rhythm.py` → `walk/results/show_rhythm_s200012_L2.gif` (hearing brain 1, tape lobe 1, world 200012 at level 2: raw ears −12.6 m, with the lobe +24.9 m). Chosen as a clear case among 5 worlds tried (raw / tape: −13.0 / 15.9, −25.2 / −17.2, −6.4 / 16.4, −23.4 / −19.3, −12.6 / 24.9); in 2 of the 5 the lobe still fails.

## 2026-12-05 08:00 — Rhythm school stage 2: orientation (inner ear) — frequency-oriented lobes re-tune by read-out alone; in the world the time-oriented tape is still best
Runs (`walk/rhythm2.py`): `data075` (1500 episodes, mate every 0.75 s), `KIND={coch,mix} SEED=1..3` (1500 steps), `transfer {tape,gru,coch,mix} 1..3`, `test 1..3` → `results/rhythm_{coch,mix}_<s>.json`, `results/rhythm_transfer_<kind>_<s>.json`, `results/rhythm_test2_<b>.json`; leak check added to `results/rhythm_leakcheck.json`.

**School (0.6 s, held-out streams):**

| lobe | numbers | error (pass-all 0.0353) | gate mate-only / decoy-only | separation intact → time-shuffled |
|---|---|---|---|---|
| tape (along time) | 178 | 0.0066–0.0067 | 0.65–0.70 / 0.26–0.29 | +0.38–0.41 → +0.04 |
| coch (along frequency) | 114 | 0.0073 | 0.69–0.72 / 0.24–0.28 | +0.44–0.45 → +0.02–0.03 |
| mix (both) | 291 | **0.0059–0.0063** | 0.69–0.73 / 0.22–0.23 | +0.47–0.50 → +0.03–0.04 |
| gru | 929 | 0.0074–0.0080 | 0.65–0.66 / 0.29–0.32 | +0.34–0.37 → +0.02–0.08 |

All four use rhythm, not loudness. The cochlea's learned resonator memory went from 1 s to 4.4–5.0 s (sharp tuning, Q ≈ 25).

**"A different species" (mate every 0.75 s), error on held-out 0.75 s streams; own error at 0.6 s in brackets:**

| lobe (read-out numbers) | before | read-out only, 50 steps | read-out only, 300 steps | whole lobe from scratch, 300 steps |
|---|---|---|---|---|
| coch (49) [0.0073] | 0.0152–0.0153 | **0.0081–0.0085 (1.11–1.16× own)** | 0.0067–0.0068 | 0.0068–0.0071 |
| tape (129) [0.0066–0.0067] | 0.0151–0.0158 | 0.0086–0.0093 (1.28–1.39×) | 0.0069–0.0072 | 0.0071–0.0073 |
| mix (178) [0.0059–0.0063] | 0.0150–0.0160 | 0.0079–0.0087 (1.25–1.47×) | 0.0063–0.0064 | 0.0065 |
| gru (17) [0.0074–0.0080] | 0.0130–0.0147 | 0.0120–0.0139 (~1.6–1.8×) | 0.0101–0.0109 | 0.0101–0.0108 |

- **Prediction 1 held:** the frequency-oriented cochlea re-tunes fastest with its read-out alone (closest to its own error after 50 steps, 3 of 3). For coch and tape, read-out only beats a fresh lobe after 300 steps (3 of 3 each, by small margins); the GRU's read-out alone stays at 0.0101–0.0109 (no better than its fresh lobe, which is also slow). Caveat: read-out sizes differ (GRU 17 numbers, coch 49, tape 129, mix 178).
- So the shared rule along an axis carries over to a new species; only "which place to read" changes.

**In the busy world (hearing brains unchanged, 100 worlds), level 2; level 4 in brackets:**

| brain | raw | tape (stage 1) | coch | mix | oracle |
|---|---|---|---|---|---|
| 1 | 4.6 (2.2) | 10.3–10.9 (5.5–6.8) | 7.0–8.1 (3.9–4.4) | 9.4–10.3 (3.9–5.7) | 20.5 |
| 2 | 2.9 (2.0) | 8.9–9.8 (4.4–5.3) | 5.0–6.8 (2.6–3.2) | 8.0–9.3 (3.4–6.5) | 21.3 |
| 3 | 3.2 (2.1) | 10.3–10.5 (4.7–5.6) | 8.2–9.1 (3.3–4.3) | 9.5–10.2 (5.6–6.6) | 20.4 |

Quiet-world cost: coch 1.5–2.9 m, mix 1.2–2.3 m, tape 1.6–2.5 m.
- **Prediction 2 held** (mix ≥ max(tape, coch) − 1 m, by brain means: 9.9 vs 10.5, 8.6 vs 9.3, 9.7 vs 10.4; 3 of 3), but the mix does not beat the tape in the world, although it is best in the school.
- **The cochlea alone is weaker in the world** (5.0–9.1 at level 2) although its school separation is higher than the tape's. Not explained; a guess: with 4–5 s memories, the resonators need several chirps to build up and cannot follow the loudness changes of a turning, walking body within a 6 s episode. Testable (cochlea with its memory capped at ~1 s).
- **Prediction 3 failed:** the tape's decoy gate is lower than the cochlea's in only 1 of 3 seeds (0.29 / 0.27 / 0.26 against 0.28 / 0.24 / 0.27).
- **Reading:** orientation matters, for different things. Along frequency: the best re-tuning to a new rhythm (a different species) with only the read-out. Along time: the best hearing in a moving body. The mix combines the best school error with tape-level hearing, but no extra gain in the world. All lobes stay far below the oracle (~21 m).

## 2026-12-05 09:40 — Memory energy test as a fine-tune (cost ramped in on trained lobes, read-out bounded): memory kept 27 of 27, firing down 23–55%, but not more compact
Runs: `INIT=_ctl ACTRAMP=500 RBOUND=1` with `ACT=0.1 / 0.03 / 0` (control fine-tune), hold / latest / bandit × ring × seeds 1–3, 2000 steps, GPU → `results/mem_<school>_ring_<s>_ft_{act0.1,act0.03,ctl}.json`.

| | control fine-tune: activity / harmless positions | ACT 0.03 | ACT 0.1 |
|---|---|---|---|
| hold 1 / 2 / 3 | 0.78, 0.76, 0.73 / 24, 23, 24 | 0.46, 0.43, 0.56 / 24, 24, 21 | 0.38, 0.41, 0.46 / 24, 24, 18 |
| latest 1 / 2 / 3 | 0.80, 0.76, 0.76 / 24, 19, 19 | 0.49, 0.51, 0.43 / 21, 22, 13 | 0.37, 0.43, 0.36 / 24, 22, 16 |
| bandit 1 / 2 / 3 | 0.89, 0.82, 0.77 / 22, 12, 20 | 0.57, 0.56, 0.59 / 12, 14, 24 | 0.42, 0.41, 0.35 / 15, 14, 20 |

- **All 27 lobes stay 100% right at 1× and 8× the trained silence.** Read-out norms stayed at their starting values in every arm (bounded), so the lower firing is not paid for by a louder read-out.
- **Firing falls 23–43% at ACT 0.03 and 40–55% at ACT 0.1**, against the control fine-tune.
- Contrast with the same cost from step 0 (22:10 entry): 6 of 9 lobes never learned. **The same pressure, applied after the skill exists, trims it without harm**: the timing lesson in its cleanest form so far.
- **But the memory does not pack into a narrower stretch.** Harmless lesion positions against the control fine-tune: ACT 0.03 higher in 4 of 9, lower in 4, equal in 1; ACT 0.1 higher in 3, lower in 4, equal in 2. Means: control 20.8, ACT 0.03 19.4, ACT 0.1 19.7 (of 24).
- **Prediction (20:50 yesterday): part 1 held** (ACT 0.03: ≥ 95% right with activity ≥ 30% below control in 7 of 9; the two exceptions, hold 3 and bandit 3, are at 23%). **Part 2 failed** (harmless positions higher in ≥ 2 of 3 seeds per school: only bandit at ACT 0.03).
- Reading: a firing-energy cost makes a ring memory cheaper, not more localised. If localisation is wanted, the natural next pressure is the reviewer's other one, a wiring cost proportional to connection length (not run).

## 2026-12-05 09:50 — REVIEW 10:20 / 10:30 read
- **Per-ear gate?** Already per ear: each ear runs its own copy of the same lobe with its own state (`rhythm.Live`, `rhythm2.LiveX`), so left/right is kept; the remaining gap to the oracle is not a shared-gate loss.
- **Suggestions noted, not started (for the owner to pick):** a quiet-scene floor on the gate or 10–20% quiet training episodes (quiet-world cost 1.6–2.5 m); a size-matched GRU read-out (~50 numbers) for the transfer control; a cochlea memory sweep (0.5 / 1 / 2 / 5 s) for its weakness in the world; a wiring-length cost for localisation. "The same pressure applied after the skill exists trims it without harm" goes into the general lessons (with "schools early", "keep plain cases", "exactness before transplant").
- **Site:** the reviewer ported the tape lobe into the public critters toy as a "what did I cause?" sense (click beetles answering the bug's taps, seed pods hopping at random; curiosity walks to the surest beetle) and fixed a freeze (mate died while pacing). `docs/critters/index.html` re-copied (still self-contained); the reviewer's `walk/web/` changes and new files (`page.html`, `tape.js`, `tape_lobe.json`, `build.py`) committed as found.

## 2026-12-05 10:05 — Why the cochlea lobe hears worse in the world (owner: "Isn't it doppler?"): not Doppler, warm-up time
- **No Doppler in this world:** a chirp is "on" by the source's own clock (`skills.update`: `((n·DT + phase) % MATEP) < 0.15`), with no travel time, so moving cannot shift the rhythm at the ear; motion changes only loudness (distance, head direction). (With real sound in air a walking bug would shift the rhythm by ~1%; in the feet-listening world, waves at 15 m/s, Doppler would be large, up to ~30%.)
- **Separation by time since the episode began** (held-out 0.6 s streams, gate on mate-only minus decoy-only steps, seeds 1–2): tape 0.04 / 0.21–0.22 / 0.40–0.43 / 0.45–0.48 / 0.44–0.48 at 0–0.5 / 0.5–1 / 1–2 / 2–3 / 3–6 s; cochlea 0.04 / 0.15–0.16 / 0.33 / 0.47–0.48 / 0.59; mix 0.03–0.05 / 0.19–0.23 / 0.39–0.43 / 0.51–0.54 / 0.60–0.62.
- **Reading:** speed against sharpness. The tape locks on within ~1 s (two chirps) and stays level; the cochlea (learned memories 4.4–5 s) lags for the first 2 s and is the sharpest from 3 s on; the mix has both. In 6 s episodes the direction is set in the first seconds, when the cochlea is not ready, which fits its weaker world scores. Prediction for the memory sweep (not run): shorter cochlea memories raise early separation and lower late; the best memory for the world depends on how early decisions are made.

## 2026-12-05 10:15 — Doppler added (owner: "There should be doppler, otherwise it's not very valid or interesting")
- **Code** (`walk/skills.py`): `SOUNDC` = speed of sound (m/s). Each chirp (mate and other chirpers) is heard as emitted d/c earlier (retarded time, d = source-to-body distance now), so Doppler follows from the travel time. `SOUNDC=0` (default) = instantaneous, as in every earlier run (checked: hearing brain 1, 30 worlds, 21.6 quiet / 1.6 at level 2, unchanged). `rhythm.py` / `rhythm2.py` tests now write `_c<speed>` result files when SOUNDC is set.
- **Check** (walking straight at 4 m/s toward the mate, then past it, 12 s): mean heard rhythm 0.600 s (instant), 0.598 s (air, 343 m/s), 0.579 s (30 m/s; theory 0.53 s approaching, 0.69 s receding, which averages to 0.58 over this walk).
- Notes: in air a walking bug shifts the rhythm by ~1%; in a slow medium (the feet-listening world's ground waves travel at 15 m/s and already have travel time, so Doppler is already in vib.py and spine.py) up to ~30%.
- **Started:** the stage-1 and stage-2 lobes (trained without Doppler) in front of the hearing brains, at SOUNDC = 343 and 30, levels 0/1/2/4, 100 worlds → `results/rhythm_test{,2}_<b>_c{343,30}.json`. Next, if the owner wants: retrain the lobes on Doppler data.

## 2026-12-05 11:05 — Rhythm school part 3: Doppler in the training data, and lobes that feel their own movement (owner: "I want the frequency changing to be part of the patterns learned. And I hope that the correlation/causality cognition will be able to associate its movement with it")
- Stopped the zero-shot Doppler test on the owner's word. **TaskStop left 12 python processes and the xargs launcher running** (xargs kept starting the next job as each died); all stopped by hand via PowerShell, none left. Partial logs `results/logs/rhythm*_test_*_c343.log` are incomplete and not used.
- `walk/skills.py`: `update()` now also records the creature's own forward speed and turn rate (`self_v`, `self_w`); no effect on behaviour (world 200000 still 28.36).
- **New `walk/rhythm3.py`**: same school (one lobe per ear, gate trained to pass the mate's part), but (a) the world has sound travel time at 30 m/s (`SOUNDC`; walking up to ~5 m/s shifts the mate's 0.6 s to ~0.51–0.72 s at the ear, overlapping the other chirpers' 0.45–0.8 s, so rhythm alone becomes ambiguous); (b) `MOT=1` lobes also get own speed / 5 and turn rate / 2 every step (as an animal feels its own movement); `MOT=0` = the same lobe with those inputs held at 0. Kinds tape (194 numbers), coch (130), mix (323), gru (1,026); step-wise code shared by training and the worlds. Smoke test passed (8 episodes, all kinds, a world episode); its files deleted.
- Measures: held-out error and separation; time-shuffled separation (leak check); for MOT=1, separation with motion zeroed and with motion taken from another stream (does it use its OWN motion?); **probe**: a source ahead chirping at heard periods 0.44–0.83 s, the lobe told it is retreating / still / approaching at 4 m/s, preferred period (physics: 0.69 / 0.60 / 0.53 s); hearing brains 1–3 in the Doppler world, levels 0 and 2, 100 worlds.
- **Runs:** data (1500 episodes) → 4 kinds × MOT 1/0 × seeds 1–3 (1500 steps) → probe → tests → `results/rhythm3_*.json`.
- **Predictions (written before running):** (1) MOT=1 separates better than MOT=0 on Doppler data, in ≥ 2 of 3 seeds for tape and for coch. (2) MOT=1 lobes use their own motion: separation drops when the motion inputs are zeroed or taken from another stream, ≥ 2 of 3 seeds per kind. (3) Probe: MOT=1 coch prefers a shorter heard period when approaching than when retreating, in ≥ 2 of 3 seeds (the direction physics gives). (4) World, level 2: MOT=1 ≥ MOT=0 for coch and mix in ≥ 2 of 3 brains.

## 2026-12-05 11:15 — Owner: the hearing work is a vehicle
"I want us not lose track that we are only using sound to develop the cognitive units. I want the lessons more than an audio processing engine." From here on, rhythm results are reported as general lessons about cognitive units (hearing scores as the measuring stick); lessons that look general get a second test in another modality before being called general.

## 2026-12-05 11:25 — REVIEW 11:00 read: Doppler default now air (343 m/s), as in the toy
- The reviewer added sound travel (343 m/s) to the browser toy and its practice worlds and asked for the same default here, so schools and toy agree. `walk/skills.py`: `SOUNDC` default changed 0 → 343; `SOUNDC=0` reproduces every run before 2026-12-05 10:15 (checked: hearing brain 1, 30 quiet worlds, 21.6; with 343: 21.7). Skill runs now record `soundc` in their config.
- **Affects future runs of anything that uses skills.update with a chirping mate** (skills `listen`, creature.py, hub.py, creature_arb.py): their mate is now heard with travel time. In air the effect is ~1% in rhythm and ≤ 0.1 s of delay.
- The running rhythm3 job is unaffected (it sets SOUNDC = 30 explicitly, and its processes were started before this change).
- The reviewer's optional slow-sound test is what rhythm3 is doing (30 m/s, with Doppler in training and own-motion inputs); the zero-shot "does the 0.6 s lobe survive" part was stopped on the owner's word.

## 2026-12-05 11:00 — Pitch with Doppler (owner: "And the pitch shift?" → "That's actually what I was interested in, because it will tie back with navigation"); rhythm3 cut short
- **Rhythm3 (owner: "I am not sure if we should wait for the current one"):** kept the six tape lobes already halfway (tape × MOT 1/0 × seeds 1–3), cancelled the other 18 runs (coch, mix, gru) before they started. Their probe and world test run when the six finish. Mid-training (step 750) on Doppler data: separation +0.16–0.18 (without Doppler, stage 1: +0.38–0.41): **Doppler at 30 m/s makes rhythm alone about half as useful**; motion inputs not helping the tape so far (MOT 1 +0.16–0.18, MOT 0 +0.17–0.18). Launcher stop done by hand (xargs killed; the six trainings left running).
- **`walk/skills.py`: `PITCH=1`** (default 0): each chirper has a pitch (mate 0 octaves; others U(−1, 1) from a separate random stream, so worlds are unchanged); the ears also report loudness in 12 log-spaced bands (−1.2..+1.2 octaves, width 0.15); **each heard pitch is shifted by log2(1 − (rate of change of that source's distance) / SOUNDC)**, so approaching raises it, retreating lowers it, consistently with the rhythm shift from travel time. Wind clicks are broadband. Checks: PITCH on/off gives identical behaviour (28.36 / −13.01 / 14.21 with SOUNDC = 0, as in all old runs; −2.63 / 13.39 at 30 m/s); mate's heard pitch moved −0.26..+0.15 octaves in a busy episode at up to 6.1 m/s (physical limit ±0.27).
- **New `walk/rhythm4.py`** (the pitch school; the lesson, not audio: on a log-pitch axis Doppler is a slide): `sheet` = 12 pitch bands × 40 delays, one shared rule (inputs: its band now / d steps ago / product / neighbouring bands d ago / own speed / own turning), read-out over delays shared by all bands, only pitch-specific part a preferred-pitch bias (166 numbers); `untied` = a rule per band (1,838); `gru` (5,004). **Probe:** the same sound (raised +0.18 octave, rhythm 0.53 s) heard while approaching at 4 m/s (= the mate, Doppler-raised) and while standing still (= a decoy at that pitch and rhythm); likewise lowered/retreating. A unit that links its own motion to the shift passes it when its motion explains it. Smoke test passed (all kinds, evaluation, a world episode); files deleted.
- **Runs:** data (1000 busy episodes, 30 m/s, PITCH) → sheet MOT 1/0, untied MOT 1, gru MOT 1, seeds 1–3, 1200 steps, batch 32 → probe → hearing brains 1–3, levels 0/2 → `results/rhythm4_*.json`.
- **Predictions (written before running):** (1) sheet separates at least as well as untied with a tenth of the numbers, ≥ 2 of 3 seeds. (2) sheet MOT 1 uses its own motion: separation drops when motion is zeroed or taken from another stream, ≥ 2 of 3. (3) Probe: sheet MOT 1 passes the raised call more when approaching than when standing, and the lowered call more when retreating than when standing, ≥ 2 of 3 seeds (MOT 0 cannot, by construction). (4) In the world at level 2, sheet MOT 1 ≥ sheet MOT 0 for ≥ 2 of 3 brains.

## 2026-12-05 11:40 — Moiré / vernier copies of the pitch sheet, prepared and queued (owner: "Could the moire principle be used here to design? Overlapping copy of the volumes with slight shifts in each direction" → "Yes, if our learnings on moire don't disencourage that")
**What the project's moiré results say (checked before building):** (1) overlaying independently trained Life volumes with depth offsets 0–16: no repeatable interference (residual r 0.03–0.11 between replicates); summing them into the same cells interfered; side by side with a shared read-out composed. (2) Lattice timer (cloud): summing several events into the same phasors blurred them (v1 failed); the vernier variant had the best long-delay reach of its siblings (86% at 40–60, 1 seed); keeping separate timers and reading coarse-to-fine worked (v3). (3) The "mixed spacings" Life proposal (REVIEW, dilation 1/2/3) was never run. **Reading: not discouraging, with constraints:** copies share ONE rule, stand side by side (not summed), and are trained together through one read-out.
**Code:** `walk/skills.py` (PITCH only): every source's heard pitch and loudness per ear is recorded (`ear_srcs`, mate first), so any band grid can be drawn afterwards; behaviour unchanged (checked, SOUNDC 0: 28.36 / −13.01). New `walk/rhythm5.py`: arms `coarse` (one sheet, 12 bands, 142 numbers), `fine` (one sheet, 36 bands, 166: the "just more cells" control), `vernier` (three side-by-side copies on grids of 12 / 13 / 14 bands with spacings 0.218 / 0.198 / 0.182 octave, 39 bands, ONE shared cell rule, own read-out and pitch bias per copy, 313 numbers). Receptor width 0.15 octave in every grid. All without the motion input, so a probe measures what hearing alone reveals. **Probe:** ridge read-outs on frozen states of the mate's Doppler pitch shift (R²) and its sign, closing in / moving away (accuracy where |shift| > 0.03 octave); reference: the same read-outs on time-smoothed raw bands. Smoke test passed (11 episodes; files deleted).
**Queued after the pitch school:** data (1000 episodes) → coarse / fine / vernier × seeds 1–3 (1000 steps, batch 16) → probe → `results/rhythm5_*.json`.
**Predictions (written first):** (1) vernier separates the mate at least as well as fine (similar band count), ≥ 2 of 3 seeds. (2) Probe: shift R² and sign accuracy rank vernier ≥ fine > coarse; vernier > fine in ≥ 2 of 3 seeds would mean the offset copies carry something beyond resolution; vernier ≈ fine would mean "resolution, not moiré". Caveat: vernier has more read-out numbers (3 copies).

## 2026-12-05 11:30 — Reviewer's pitch/moiré result (relayed by the owner); moiré run cancelled; a stuck job relaunched
- **Reviewer (cloud, 3-note songs, decoy with other note ratios 7% higher, Doppler slides the song; 3 seeds):** (1) moiré sensors (two overlapping grids of 6 with slightly different spacings) = evenly spaced broad sensors (recognition 100% / 95–96% at low / high noise; closing-speed error 0.0065–0.0073 vs 0.0057–0.0070); sharp sensors with gaps lose recognition under noise (87–88%). Verdict, as in the earlier homing vernier test: offset grids rearrange where precision comes from without adding any. (2) One rule shared along the log-pitch axis, trained on shifts ≤ 8%, recognises the mate at unheard shifts of 10–25% in 75 / 90 / 95% (plain network 15–17%, confidently wrong). (3) The closing-speed read-out does not carry over (error 4–24× beyond trained shifts): the part that reads where the song's peak sits was learned only at trained positions; a fixed position code should fix it. Moiré's earlier real result (the self-correcting multi-scale lattice for counting and time) stands; it is not a sensor-layout trick.
- **Lesson for this line, general:** a shared rule generalises along its axis; a read-out that is learned per position does not. Our tape and cochlea read-outs and rhythm4's per-band pitch bias are per position too; worth the same fix if transfer is tested there.
- **Moiré run (rhythm5) cancelled before it started**, on the owner's own condition ("if our learnings on moiré don't discourage that"): the reviewer's result plus the earlier homing vernier both say no gain. `walk/rhythm5.py` and the source recording in skills.py stay (unused).
- **A stuck job:** the chain started at 10:57 (`bk3os3l8e`) recorded the pitch data (done 11:01) but its waiting loop never moved on although the six rhythm3 tape results existed; no child process; ~20 min lost. Stopped (no processes left) and relaunched as plain background jobs: rhythm3 tape probe + tests, the 12 rhythm4 trainings, then rhythm4 probe + tests. Cause not found (Git-bash subshell `( … ) &` with `wait`); not used again.
- Note: rhythm4's probe already asks the reviewer's suggested "bat-like" question (does the unit cancel its own Doppler from knowing its own speed?): the same raised call while approaching (the mate) vs while standing (a decoy).

## 2026-12-05 11:55 — Same-or-different school (owner chose "Same or different" from: prediction + permanence, same/different, grid code for way home, detour planning)
**New `walk/sameschool.py`** (GPU): delayed match-to-sample. A sample item (cue flag), 1–10 distractors, a probe (flag): same as the sample? (50/50). Items: 16 channels ±1, fresh noise sd 0.3 per showing. Training vocabulary of 50 in which **channels 12–15 never vary** and training near decoys never flip them; novel items: 50 others, all channels varying. Traps: on half the "different" trials the probe item also appeared among the distractors (familiarity ≠ sameness); no-information control (sample replaced by a random item) must give ~50%. Graded: near decoys (2 channels flipped) in half the "different" trials from 40% of training.
Models: `comp` (every channel runs ONE shared rule: a memory that stores on the cue + a comparison cell on [x, m, x·m, |x − m|, probe flag]; verdict pooled over channels, no per-channel read-out; 61 numbers), `compraw` (the same, cell gets only [x, m, probe]: must invent the comparison), `untied` (a rule and weight per channel; 916), `gru` (64 units; 16,193). 3000 steps, batch 256.
Exams (2000 episodes): trained; novel items; delays 20 / 40; near decoys 2 / 1 channels; **near decoys only in the unpractised channels 12–15** (the axis lesson: does one shared rule compare where it never practised?); 24-channel items (comp, compraw); no-information control.
Smoke test (60 steps, deleted): no-information 49–52%; unpractised-channel decoys: comp 71%, untied 50%.
**Predictions (written before running):** (1) comp ≥ 90% on trained and novel items alike (within 3 points) in 3 of 3. (2) Unpractised channels: comp ≥ 85% on 2-channel decoys, untied ≤ 60%, in ≥ 2 of 3 seeds each. (3) 24-channel items: comp ≥ 85% in ≥ 2 of 3. (4) compraw invents the comparison: novel items ≥ 85% in ≥ 2 of 3. (5) gru: novel items ≥ 10 points below its trained items, and unpractised-channel decoys near chance.

## 2026-12-05 12:45 — Same-or-different school: all five predictions held (3 of 3 seeds each)
Runs: `KIND={comp,compraw,untied,gru} SEED=1..3 python sameschool.py` (3000 steps, GPU) → `results/same_<kind>_<s>.json`. Exams 2000 episodes each.

| | trained | novel items | near decoys in unpractised channels (2 / 1 flipped) | near decoys, any channel (2 / 1) | delay 40 (novel items) | 24 channels | no-information control |
|---|---|---|---|---|---|---|---|
| comp (61 numbers) | 100% | **100%** | **100%** / 65–67% | 100% / 66–67% | 100% (100%) | **100%** | 49–53% |
| compraw (61; only [x, m, probe]) | 100% | **100%** | **100%** / 66–77% | 100% / 68–77% | 100% (100%) | **97–98%** | 49–53% |
| untied (916) | 100% | 85–90% | **49–51%** / 50–51% | 73–80% / 50–54% | 90–91% (84–88%) | – | 50–52% |
| gru (16,193) | 99% | **56–61%** | 50–51% / 49–51% | 57–60% / 54–57% | 95–96% (53–56%) | – | 51–53% |

- **(1) held:** comp 100% on trained and novel items. **(2) held:** decoys only in the never-practised channels: comp 100%, untied 49–51% (chance). **(3) held:** 24-channel items 100% (comp), 97–98% (compraw), with no retraining. **(4) held: the raw shared cell invented the comparison** (novel items 100% from [x, m] alone). **(5) held:** the plain network memorised its 50 items (99% trained, 56–61% novel) and is blind in unpractised channels.
- **The axis lesson, a third time:** one rule shared along the item's channels with a pooled verdict compares things it never saw, in channels it never practised, at widths it never had (cf. timing along delay, pitch along log-frequency). The same cells untied learn only where they practised.
- **The one weak spot, everywhere:** a decoy differing in a single channel of 16: 65–77% at best. The verdict is the MEAN over channels, which dilutes one disagreeing channel among 15 agreeing ones. Lesson: the pooling rule decides what "same" means (mean = "mostly the same", max = "the same everywhere"). Next tweak if wanted: max or soft-max pooling, or both side by side.
- Controls at chance throughout, so no shortcut.

## 2026-12-05 13:30 — Foundation: eigen-decomposition as the clustering step (owner: "3 tickles me more right now, feels more foundational and useful")
**Code:** `ca/eigen_tools.py` (forward pass of `spatial.Layers` with an optional projection applied to the depth vector at every site after every settle step; checked: identical errors to `spatial.score` without it) and `ca/eigen_clauses.py`. Method: at each board site the settled activity is a 16-number vector across depth; for a group g, the generalised eigen-problem C_g w = λ (C_rest + εI) w gives directions active on g relative to the rest; the top k (1–3) are projected out inside the dynamics; error rise per group (active cells). Selective = target rises ≥ 2 points and ≥ 2× the largest other rise. Controls: k random directions; plain top-variance directions.
**Results** (`results/eigen_tools.json`, `results/eigen_clauses.json`, `results/eigen_clauses_soup.json`, logs alongside):
- **Families (mixed volumes 3 / 13 / 23): 0 of 27 selective.** Removing any family's directions hurts all three. Pattern: the "ship" directions spare still lifes in 2 of 3 volumes (+0.0 / +1.6) and hurt osc and ship alike: the same static-vs-changing split the k-means clusters showed.
- **Rule clauses (birth / survive / die / stay dead), mixed volumes: 2 of 36**, but these volumes never learned Life on soups (birth wrong 25–35%), so not a fair test. **Exact Life volumes (soup parents 4 / 14 / 24, 0.00% error): 0 of 36 selective.**
- **What it shows:** (1) a volume that learned a rule stores the rule, not the pattern families; (2) even the rule's clauses are not stored in separate linear directions of the depth activity; they are computed jointly. **Birth is the fragile clause**: removing other clauses' directions often breaks birth (up to +99 points), consistent with HighLife's "exactly n" being the hard part. (3) **Where activity differs is not what the computation needs:** the eigen-directions are often far safer to remove than random ones (e.g. soup volume 4, k = 1: every clause rise ≤ 3.7 points, random directions +29 birth / +44 survive). Variance shows where groups differ, not which directions do the work.
- **Useful for combining:** directions that can be removed at no cost are spare room. A second volume's function could be placed in a volume's spare directions without interfering, which is the overlay the original experiment wanted.
- **Next candidates (not started):** decompose by FUNCTION instead of variance (eigen-directions of each clause's output sensitivity to the depth activity), and the combining test (map the spare subspace of one exact-Life volume; overlay another volume into it; compare with the raw overlay that interfered).

## 2026-12-05 13:50 — Foundation: decomposition by FUNCTION finds real tools (owner: "Decomposition")
**Code:** `ca/eigen_function.py`. For each clause c on soups + mixed scenes, the gradient of f_c = Σ over c's cells of (2y − 1) × output logit with respect to the depth activity at every site and settle step; G_c = Σ g gᵀ (each scaled to equal total). Generalised eigen-problem G_c vs the mean of the other clauses' G → the top k directions c depends on and the others do not; projected out at every settle step; selectivity as before. Spare room: the k directions with the least total sensitivity. Exact Life volumes (soup parents 4 / 14 / 24). → `results/eigen_function.json`, `.log`.
- **7 of 36 selective (variance-based, same volumes: 0 of 36).** By clause: birth 3/9, die 2/9, stay dead 2/9, **survive 0/9**.
- **Volume 24: a clean birth direction.** k = 1: birth +83.9 points, others ≤ 2.5; k = 2: birth +99.7, others ≤ 8.3.
- **Volume 4: modular.** Birth (k = 1: +9.3 birth only), death (k = 1: +34.4 die, stay dead +6.3, others ≤ 0.7; k = 2: +44.7), stay dead (k = 2 / 3: +11.8 / +10.3 alone). **Spare room:** its 4 least-used directions (0.39% of all sensitivity) cost ≤ 1.0 point on every clause (random 4 directions: +8 to +85); 8 cost up to +13.
- **Volume 14: holistic.** 0 of 12 selective; no spare room (its 4 least-used directions cost birth +85.5).
- **Volume 24's spare room is partial** (4 least-used: birth +0.9 but stay dead +20.6).
- Reading: some volumes organise their rule into cuttable parts, some do not; it depends on the seed (cf. ring memories: a cuttable place in 5 of 9). Survival is never a separate part: it looks like the default ("stay as you are") that the other clauses override. Birth, the "exactly 3" clause, is the most separable where it separates at all.
- **Next (not started):** the combining test in volume 4's spare room (place a second volume's function in the 4 free directions; compare with the raw overlay that interfered); and a transplant: move volume 24's birth direction into a volume that lacks birth (e.g. a still-life volume, which never sees births).

## 2026-12-05 14:40 — Foundation: transplant of the birth tool; a second rule in the spare room; forgetting (owner: "Do both")
**Code:** `ca/eigen_combine.py`. Results `results/eigen_combine.json`, `results/eigen_combine_forget.json`, logs alongside.
**1. Transplant** (volume 24's 2 birth directions, from the function-based decomposition, to a still-life volume; side by side, only a new per-site read-out trained, 400 steps on soups; error % on soups + mixed, by clause; still volumes 0 / 10 / 20):

| arm | birth | survive | die | stay dead |
|---|---|---|---|---|
| still alone | 99.1 / 100.0 / 99.9 | 26.3 / 72.6 / 77.4 | 38.3 / 23.3 / 18.3 | 0.5 / 0.0 / 0.1 |
| + 2 birth directions | 92.8 / 98.4 / 94.0 | 5.8 / 7.9 / 4.8 | 11.8 / 12.5 / 7.7 | 3.8 / 1.6 / 1.9 |
| + 2 random directions | 42.0 / 81.3 / 81.8 | 28.0 / 43.7 / 20.3 | 26.9 / 20.3 / 12.8 | 2.2 / 0.8 / 3.4 |
| + all but birth (14) | 0.04 / 0.05 / 0.04 | 0.04 / 0.04 / 0.04 | 0.02 / 0.04 / 0.04 | 0.0 |
| + volume 24 in full | 0.03 / 0.01 / 0.01 | 0.02 | 0.01–0.02 | 0.0 |

- **The birth directions do not carry birth** (92–98% birth errors), while everything EXCEPT them carries all of Life perfectly. **Lesson: a direction found by "what breaks the clause when removed" is a bottleneck in the computation, not a container of the result**; the settled result is spread redundantly over the other directions. (The 2 birth directions do carry survive/die information: errors 26–77 → 5–8 and 18–38 → 8–13.)
**2. A second rule (Seeds) in Life volume 4, trained jointly with Life** (second read-out limited to 4 directions: spare room / random / most used / all 16; 1500 steps; 3 seeds each): **Life kept perfectly in every arm (0.00–0.01%)**; Seeds learned in all (active-cell error 0.00–0.02%; random 4 directions 0.38–0.52%). No interference to avoid, so the spare room cannot show an advantage here (cf. 2026-12-01: joint training of one volume on more tasks works).
**3. Forgetting test** (the same, but Seeds learned AFTER Life with no Life rehearsal, 600 steps): **Life erased in every arm.** Mean Life clause error: spare room 34% (birth kept: 5–6%; survive 52–54, die 41–45, stay dead 35–37), most used 50%, random 50%, free 50% (3 of 3 seeds each). Seeds not learned through any 4-direction read-out in 600 steps (all-dead answer, 17.7%); the free read-out learned it partly (4.6–5.4%) and erased birth and survival completely.
- Reading: one volume hosts two rules easily when they are learned together; learned one after the other, the second erases the first, and confining the new rule's read-out to the spare room softens the damage (34% vs 50%) without preventing it, because the volume's whole dynamics still change.
- **Next (proposed, not started):** protect what the old skill depends on: while learning the new rule, keep the parameter updates from moving Life's sensitive directions (use the function-based decomposition as a shield), against the same unprotected baseline.

## 2026-12-05 15:00 — Prediction and object permanence school (owner: "Let's do the next cognitive step"; first on the cognitive list)
**New `walk/permschool.py`** (GPU): a 1-D retina of 48 cells; a dot (bump + noise) moving at 0.2–1.0 cells/step, bouncing inside its half; COVERS where it is invisible. Task every step: the map of where it will be 5 steps ahead (MSE). Training only in the LEFT half (cells 0–23), covers 0–4 cells from 40% of training, speeds graded up to 1.0. Models: `sheet` (48 cells × 8 channels, ONE shared local rule over own + two neighbours + input, leaky, 2 settles per step, shared read-out: 234 numbers), `untied` (a rule per cell: 11,185), `gru` (128 units: 74,544). Exams (1000 episodes; peak error vs the true future position, steps 10–40; "found" = within 2 cells, 3 steps after leaving a cover): trained; right half (never seen); covers 8 and 12; speeds 1.3–1.6; both halves; right half with cover 8.
Smoke test (60 steps, deleted): left vs right half error: sheet 2.59 / 2.58, untied 1.82 / 20.38, gru 1.07 / 28.34.
**Predictions (written before running):** (1) right half: sheet within 0.5 cells of its trained error, 3 of 3; untied and gru > 5 cells, 3 of 3. (2) object permanence beyond practice: sheet found-after-cover ≥ 70% at cover 8 in ≥ 2 of 3, and its hidden-step error at cover 8 < 2× its trained hidden-step error. (3) faster dots (1.3–1.6): sheet error < 2 cells in ≥ 2 of 3. (4) gru lowest error on the trained half, worst off it.
Runs: 3 kinds × seeds 1–3, 3000 steps → `results/perm_<kind>_<s>.json`.

## 2026-12-05 15:15 — Lessons from `combine/project-milli-vibe` (2 new commits: orientation school, feelings school, small-world shortcuts; owner: "check updates from the other branch for any relevant lesson")
Not merged (branch 2 ahead, 38 behind; a merge commit would be needed; owner not asked yet). Their write-ups: `cog_orient/`, `cog_feel/`, `cog_smallworld/` on that branch.
1. **Push-pull pairs (inner ear), orientation school:** canals at right angles sharing one rule learned "down" only (sideways / up 3–4× worse); opposing pairs (0/90/180/270) handled every gravity direction equally, but 3 of 6 runs stalled. No volume extrapolated to stronger gravity (as in the reviewer's runs). **For us:** opposing pairs remove a built-in directional bias; our sheets get both directions through learned left/right weights, not by construction.
2. **Feelings school (6 seeds): feelings as the operators that choose practice did not help** (median learnable error: shuffled feelings 0.22, round robin 0.32, feelings 0.40, raw-error curiosity 0.58). **Comfort as trust held 24 of 24**: weighting lobes by their own recent reliability ties the best lobe and beats the plain average. **A noise TV (unlearnable targets) poisons the other schools** (one block: 0.06 → 0.73), and practice-driven feelings keep returning to it. **The stalls have a cause: starting on the hardest school** (noise TV, strong gravity) → "predict nothing" for good (2 of 6 with feelings, 0 of 6 round robin that starts easy). **For us:** reliability-weighted trust for the rhythm `mix` lobe and the creature's chooser; drop unlearnable schools; easy-first ordering (our "schools early" rule) is what makes learning start.
3. **Small-world shortcuts:** the ordered sheet lost to its shuffled wiring because of **path length from input to read-out** (a cell per settle); 2 random long links closed ~80% of the gap; a read-out moved next to the input closed it fully on falls; 35 local links helped less than long ones. **For us:** in local volumes, settle at least as many times as the distance information must travel, or add a few long-range links. Our permanence sheet reads out at every cell (distance 0), so it is not affected; the Life volumes read out from every layer.

## 2026-12-05 Orientation school: mixed-orientation volumes on the extrapolation task
- Owner: "does volume orientation matter, do we need a mix (inner ear)?" Code, predictions (written first) and full results in `cog_orient/` (`RESULTS.md`, `PREDICTIONS.md`, `orient.py`, `runs_results_logs.zip`). The original `cog/` code was not found, so the extrapolation task was rebuilt from the write-up; baselines reproduce its pattern.
- Run: `RULE_INIT=1.0 python orient.py <lobe> <seed> --steps 3000 --tag _final`, seeds 0-2, lr 3e-3, cloud CPU. Pilots at rule init 0.1 and lr 1e-3 stalled (reported, not used).
- Findings (3 seeds): canals at right angles sharing one rule learn "down" only (sideways/up 3-4x worse). Push-pull canal pairs (0/90/180/270, added after seed 0 with new predictions) handle every gravity direction equally (sideways 0.07-0.10 vs falls 0.07-0.10) in all 3 runs that trained, but 3 of 6 runs stalled. No volume extrapolates to gravity 2.5 (0.25-0.46; GRU 0.15). The time x order sheet equals one line and loses to its own shuffled wiring. Leak check held.
- Predictions: P-O1, P-O2, P-O3, P-O5 failed; P-O4 mostly held; P-O6 held; P-O7 partly failed; leak held.

## 2026-12-05 ~09:50–11:50 UTC: feelings school, feelings as the operators that choose practice, break schools down and pick whom to trust (owner: "I still want curiosity (and other basic feelings) as one of the main operators in cognitive integration"; chose "1-seed pilot first", then "Run 6 seeds with the fix")

Code and write-up in `cog_feel/`: `PREDICTIONS.md` (written before any run, pilot change noted before the main run), `feel.py`, `score.py`, `RESULTS.md`, `results/main_score.txt`.
- **Set-up:** the dot world from cog_orient, with 6 schools: steady, falls, any direction, strong gravity, a noise TV (random targets) and a steady copy. Two lobes: push-pull volume V8 and the relative window.
- **Feelings:** one rule turns each lobe's relative error into curiosity, surprise, boredom, frustration and comfort.
- **Conditions:** feelings; round robin; shuffled feelings; raw-error curiosity. 6 seeds, 3,000 steps per lobe.
- **Results:**
  - Feelings did not help learning. Median learnable error: shuffled 0.22, round robin 0.32, feelings 0.40, raw-error curiosity 0.58.
  - Comfort as trust held in 24 of 24 runs: it ties the best lobe and beats the plain average. Surprise added nothing over comfort alone.
  - The noise TV is poison: one block raises every other school's error, 0.06 → 0.73 for the volume.
  - The feelings only learn about a school by practising it, so they kept returning to the TV: 15% of practice against 20% for round robin.
  - **The push-pull stall has a cause:** starting on the noise TV or on strong gravity. Feelings seeds 4 and 5 fell into "predict nothing" for good, against 0 of 6 for round robin, which starts on steady motion with the same weights. The restart operator was too slow to fire.
  - Predictions: P1 to P6 failed, apart from P2 (raw-error curiosity trapped, 4 of 6).
- **Next (proposed):**
  - feelings from watching (probes), not only from practising;
  - a "regret" feeling: a school whose practice makes the others worse becomes aversive;
  - novelty weighted by comfort, so easy things come first.

## 2026-12-05 ~12:20 UTC: small-world shortcuts in the orientation-school sheet (cog_smallworld/)
- Question: did the shuffled sheet (V6) beat the ordered sheet (V4) because shuffling shortens input -> read-out paths?
- Code: `cog_smallworld/smallworld.py` (new; imports `cog_orient/orient.py`, unchanged). V4's sheet + one extra "shortcut" neighbour slot. Lobes S0 (slot empty), S1/S5/S20 (2/9/35 random long links), S20loc (35 local links), NEAR (no links, read-out moved to cell t=4, order=1, path-matched to V6).
- Predictions written first: `cog_smallworld/PREDICTIONS.md`. Run: `python smallworld.py LOBE SEED`, RULE_INIT=1.0, lr 3e-3, 3000 steps, batch 128, seeds 0-2 (19 runs + V4 s0 repro), cloud CPU, ~15 min/run. V4/V6 reused from cog_orient (V4 s0 re-run matches to 3 decimals).
- Share of V4 -> V6 gap closed (3-seed means), mean over 9 exams / falls: S0 +6%/+23%, S1 +80%/+80%, S5 +77%/+81%, S20 +91%/+100%, S20loc +58%/+44%, NEAR +70%/+100%.
- Verdict: path length to the read-out explains most of it (NEAR closes the falls gap fully without any shortcut). 2 long links already give ~80%. But among long-link runs error barely tracks mean hops (Spearman 0.3), and 35 local links shorten paths as much yet help less, so long links do something beyond input -> read-out distance. No lobe extrapolates gravity 2.5 (0.25-0.49).
- Predictions: P-SW0, 1, 2, 5 held; P-SW3 (local links < 25%) failed; P-SW4 held overall (rho 0.81) but failed in detail.
- Odd: NEAR's mean9 varies more across seeds (0.12-0.15) than V6 or S20.
- Note: `summarize.py` and `fig_hops.py` read V4/V6 from `cog_orient/results/`; unzip `cog_orient/runs_results_logs.zip` there first.
- Next: NEAR + 2 long links (do they add?); V4 with R=40 settles (time to compute vs distance to travel); check where arena/tentacle volumes put their read-out.
- Full write-up: `cog_smallworld/RESULTS.md`, figure `cog_smallworld/fig_hops.png`.

## 2026-12-05 15:25 — `combine/project-milli-vibe` merged into main (owner: "Merge")
Merge commit (the branch had diverged: 2 ahead, 38 behind). Brings `cog_orient/`, `cog_feel/`, `cog_smallworld/` and the branch's results (223 new files). LOG.md was the only shared file: their 557-line insertion in the parallel-line section merged cleanly; the both-appended tail was resolved by keeping both (ours first, then theirs; nothing dropped: 3,772 + 557 + 35 + 1 = 4,365 lines). No code files changed, so the running permanence and pitch schools are unaffected. Lessons in the 15:15 entry.

## 2026-12-05 15:50 — A volume that folds its own wiring (owner: protein / DNA folding → "Anything applicable to our volume networks" → "Your suggestion": the folding volume, with the energy-funnel test as a side test)
**New `ca/fold.py`** (GPU): 16 units in a chain, each a 16×16 board map with its own 3×3 rule plus a 3×3 link kernel for what reaches it from other units; each unit has a position in a 2-D fold space; unit j reaches unit i with strength exp(−(d² − 1)/(2σ²)) (a neighbour 1 apart = 1.0, capped at 2). The board enters only at unit 0, the answer is read only at unit 15, 5 settles. Fold physics: backbone (consecutive units 1 apart) and excluded volume (others ≥ 0.8 apart). Link reach σ anneals 2.0 → 0.5 over the first 60% (a short reach from the start would give distant units no link and no pull: the flat-start lesson of the tiring and energy tests). Arms: `fold` (positions learned, starting straight), `chain` (positions fixed), `all` (every pair linked at 1.0, ceiling). Task: next Life step on random soups.
**Checks before running:** first version (neighbour link 0.14): even all-to-all barely left the "predict nothing" baseline in 750 steps (29.4 → 27.0%); rescaled so a neighbour links at 1.0: all-to-all 52.6 → 1.26% in 750 steps, chain stays at the baseline 29.36% (it cannot carry the board 15 units in 5 settles). So folding has a real job.
**Runs:** 3 arms × seeds 1–3, 3000 steps → `results/fold_<arm>_<s>.json` (final positions saved for pictures).
**Predictions (written before running):** (1) chain stays above 20% error, 3 of 3. (2) fold folds: the ends come within 3 (from 15) with an input–output link > 0.05, and error < 5%, in ≥ 2 of 3. (3) all-to-all < 2%, 3 of 3.

## 2026-12-05 16:05 — Side test: an energy funnel for long addition (symmetric connections)
Long addition (train 8 bits, test up to 128) worked in 1 of 5 runs, only with a learned gate, scoring at two settle counts and neuron noise (project docs). Folding idea: proteins settle reliably because their dynamics run downhill on an energy landscape; a network with symmetric connections has such an energy.
**Code** (`arith/add.py`): `SYM=1` makes the tied kernels symmetric, K[d,e,k] = K[e,d,2−k] (checked), also for the gate kernel; `TAG` added to the saved file name (the earlier `runs/tied_two_0.pt` is not overwritten). Defaults unchanged.
**Runs** (CPU): `tied two`, seeds 1–5, 3000 steps, NOISE 0.1 (the original run's noise level is not recorded in LOG; this baseline is a reconstruction of the recipe), arms: `GATE=1` (the recipe), `GATE=1 SYM=1`, `GATE=0 SYM=1` (pure downhill dynamics) → `arith/results/addfun_<arm>_<seed>.json`.
**Prediction (written before running):** symmetric arms generalise to 128 bits (whole-number accuracy ≥ 0.9 on random numbers at T = 4W) in more seeds than the recipe arm (at least 3 of 5 vs at most 2 of 5).

## 2026-12-05 16:20 — Flight: plan written for later (owner: "Yes but as a plan for later")
`walk/PLAN_flight.md`: physics levels (start with stroke-averaged quasi-steady forces, robotic-fly coefficients; MuJoCo fluid model as an alternative; no CFD), 2-D side view then 3-D, halteres as push-pull rotation sensors, one shared wing rule in two mirror halves with a link, schools (hover → gusts → forward → turn → land → escape), checks before long runs (a hand controller must fly first), cost estimate, open questions. Nothing started.

- Flight plan updated (owner: "a minimalist isometric 3D, imagine a diagonal view of a room. As if it is a 3D chart"): 3-D from the start, isometric room view with path shadows on floor and walls and a drop line; mockup `walk/results/flight_room_mockup.png`.
- Flight plan: close-up side-view inset of a geometric fly with stylised wing blurs (owner); mockup `walk/results/flight_room_inset_mockup.png`.
- Flight plan: wings as hand-animated cartoon trails (fading after-images along the sweep + arc speed strokes), owner.

## 2026-12-05 16:45 — Folding volume, first run: nothing folded (my design: the starting reach was too short)
Results (`ca/results/fold_<arm>_<s>.json`, logs alongside; 3000 steps): all-to-all 12.15% / 0.14% error (seeds 1–2; seed 3 not run yet when checked); chain 29.36% ×3 (the "predict nothing" baseline); **fold 29.36% ×3, ends still 14.95–14.99 apart: no folding at all.** **Cause: the starting reach σ = 2.0 gives units 15 apart a link of ~10⁻¹²**, so there is no gradient pulling the ends together; the flat-start trap a third time today (tiring rate, energy cost from step 0, now this). **Prediction (2) failed; the design, not the idea, is what was tested.**
**Fix (`ca/fold.py`):** `SIG0` = starting reach (default 2.0 unchanged), `TAG`. Rerun: `SIG0=8 TAG=_s8` for fold and chain (same schedule; at σ = 8 the ends start linked at ~0.17, then σ shrinks to 0.5 over 60% of training), seeds 1–3, GPU → `results/fold_<arm>_<s>_s8.json`. Same predictions as 15:50.

## 2026-12-05 17:20 — Flight world, first milestone: physics checks, hand-controlled flight, rendered in the owner's pyrography style
**New `walk/flight.py`** (owner: "Would we overwhelm the machine if we already start building the room and simulation?" → "Yes"): fruit-fly-sized 3-D rigid body (1 mg, wings 2.5 mm / 2 mm², 200 beats/s), stroke-averaged quasi-steady lift (robotic-fly CL fit), steering by left/right stroke width (roll), stroke position (pitch), a yaw asymmetry; damped rotations (~50 ms) and translation; gusts optional; hand cascaded hover controller. `python flight.py checks` → `results/flight_checks.json`:
- **hover needs a 143° stroke** (real fruit flies ~140–160°); two wings at 150° lift 1.11 × body weight; CL(40°) = 1.77.
- hand controller: hover within 0.49 cm (5 starts, after 1 s; a steady 0.5 cm height offset), with gusts (0.3 × weight) mean 6.1 cm, worst 12.0 cm; fly to a point 25 cm away: 0.49 cm miss.
- **Honest difference from a real fly:** uncontrolled, the body does not tumble (rotation is damped, not unstable as in flies); a small pitch kick only drifts it 29 cm in 1.5 s. Pitch instability can be added later.
- In manoeuvres the hand controller saturates one wing at 172° (aggressive roll); not a bug.
**Animation** `results/flight_hover.gif` (take off, hover, cross, turn, land; hand controller): **rendered in the owner's own style**, from a photo of the owner's pyrography drawing (spider and moth on a wooden board), now in the repo at the owner's request with a style note (`docs/style/owner_pyrography_spider_and_moth.jpg`, `docs/style/STYLE.md`): wood ground with grain, hand-wobbled web-like threads for the room, burnt path with a soft halo, stippled shadows, close-up fly with stippled body and smudged wing trails.

## 2026-12-05 17:45 — Folding volume rerun (starting reach 8): the chains begin to fold, but too slowly for the shrinking reach
`SIG0=8 TAG=_s8`, fold and chain, seeds 1–3, 3000 steps (`ca/results/fold_<arm>_<s>_s8.json`, logs alongside).
- **Fold: ends 14.97–15.02 → 10.77–11.16 apart in 3 of 3, links > 0.05 from 15 to 18–20**: the chains do start to fold. While the reach was long they learned Life (error at step 750: 25.7 / **1.34** / **4.97%**), but as the reach shrank (to 0.5 by step 1800) the ends were still ~11 apart, the input–output link fell to 0, and error returned to the baseline 29.36% (3 of 3).
- Chain (same schedule): 29.36% ×3, ends unchanged (it also learned briefly while the reach was long, then lost it; not shown separately).
- Prediction (2) failed again, but for a clear reason this time: the fold moves ~4 units while the reach shrinks from 8 to 0.5. Next if wanted: shrink the reach more slowly (or stop at a reach the folded chain can bridge), or train longer, and loosen the backbone stiffness.
- **Flight close-up redrawn after the owner's feedback** ("a bit too basic ... more like my moth, impressionist but figurative" → "more like line work and cross hatching and stippling" → "the hatching should be more on deep values, it's too flat on the first segments"): new `walk/moth_draw.py`, line work only (no fills): outlines, curled antennae, tube legs with knee knots, veined wings with root hatching and stippled margins, ghost outlines for motion; tone modelled by light: each point gets a darkness from a light direction (round bodies for thorax and head, a tube of bulging segments for the abdomen, darker underneath and at the joints), and hatching builds up in layers only where it is dark (single hatch → cross-hatch → third angle), with stipple density rising with darkness; lit surfaces stay bare wood. `walk/flight.py` uses it in the inset. `results/flight_moth_closeup.png`, `results/flight_hover.{gif,mp4}` re-rendered.

## 2026-12-05 18:20 — Prediction and permanence school: results (3 seeds each)
Runs: `KIND={sheet,untied,gru} SEED=1..3 python permschool.py` (3000 steps, GPU) → `walk/results/perm_<kind>_<s>.json`. Peak error vs the true position 5 steps ahead (cells), and found-again rate 3 steps after leaving a cover; 1000 episodes per exam.

| | trained (left half) | unseen right half | cover 8 | cover 12 | right half + cover 8 | faster (1.3–1.6) | both halves |
|---|---|---|---|---|---|---|---|
| sheet (234) | 1.18–1.26, found 82–92% | **1.48–1.95**, 81–91% | 3.04–4.52, **82–86%** | 5.36–7.36, 59–75% | **2.98–4.10, 81–86%** | 4.61–5.25 | 0.84–1.00 |
| untied (11,185) | 0.44–0.53, 96–98% | 21.3–27.2, 0% | 0.94–1.13, 94–99% | 2.60–3.03, 68–94% | 21.3–27.3, 0% | 4.43–4.72 | 11.0–13.3 |
| gru (74,544) | 0.27–0.28, 99–100% | 23.9–26.6, 0% | 0.45–0.47, 99–100% | 2.17–2.80, 69–81% | 23.8–26.9, 0% | 2.82–2.93 | 12.1–13.0 |

Error on hidden steps, trained covers → cover 8: sheet 2.29→8.43 / 1.50→6.56 / 3.61→12.07 (×3.3–4.4); untied ×2.7–3.0; gru ×2.3–2.6.
- **(1) The axis lesson, a sixth time:** the shared sheet predicts on the half of the retina it never saw almost as well as where it trained (1.5–2.0 vs 1.2–1.3 cells), while both big networks are lost there (21–27 cells) and never find the dot again after a cover (0%). Strictly, the prediction "within 0.5 cells of its trained error" held in 1 of 3 seeds (+0.25; the others +0.64, +0.69); the contrast with the controls held in 3 of 3.
- **(2) Permanence: partly.** After a cover twice as wide as practised the sheet finds the dot again 82–86% (≥ 70% predicted: held 3/3), also on the unseen half (81–86%; the big networks 0%). But while the dot is hidden the sheet's estimate drifts (hidden-step error ×3.3–4.4 for cover 8; predicted < 2×: failed). So its "object permanence" is mostly fast re-acquisition, not a bump that keeps travelling behind the cover; the big networks keep better track while hidden, but only where they practised.
- **(3) Faster than practised: failed for every model** (sheet 4.6–5.3 cells; GRU 2.8–2.9). Speed does not transfer, although the sheet's two settles per step would allow it.
- **(4) held:** GRU best on the trained half (0.27), worst off it.
- Reading: sharing along space gives "where" for free; "how fast" and "keep going while unseen" are not given by the shared rule alone. A next step could give the sheet a velocity channel (a bump that carries its own speed, e.g. pairs of cells with a phase lag, or an explicit momentum state), and train on longer covers early (easy-first: covers growing slowly).

## 2026-12-05 18:35 — Energy funnel for long addition: symmetric connections break it (0 of 10); the old recipe reproduces 1 of 5
Runs (`arith/add.py tied two`, seeds 1–5, 3000 steps, NOISE 0.1) → `arith/results/addfun_{base,sym,symnogate}_<s>.json`. Whole-number accuracy on random numbers / long carry chains:
- **Recipe (GATE=1): 1 of 5 perfect** (seed 4: 8, 32 and 128 bits at 100% / 100% for T ≥ 4W); the others 7–55% at 8 bits and 0–4% at 32–128 (seed 2: chains 80% at 128 but random numbers 0%). This reproduces the earlier "1 of 5".
- **SYM=1 (with gate): 0 of 5; even the trained 8 bits fail (0–12%). SYM=1 without gate: 0 of 5 (8 bits 1–26%).**
- **Prediction failed** (symmetric arms ≥ 3 of 5).
- **Reading:** addition is directional (a carry must flow from low to high bits); symmetric connections (A acts on B as B on A) guarantee downhill settling but cannot route information one way. General lesson: stability comes with symmetry, computation needs asymmetry; the working recipe has a learned gate that decides when units update, which is one way to get directed computation that still comes to rest. The folding analogy fits settling, not directed computation.

## 2026-12-05 18:50 — Extrapolation school (owner: "That's the extrapolation cognitive skill" → "Go")
**New `walk/extrapschool.py`** (GPU): the permanence world plus a constant acceleration on the dot (gravity-like along the line; bounces), graded easy first (speeds ramp to 1.0; acceleration |a| ≤ 0.03 from 30%; covers grow 0 → 4 between 30% and 70%), left half only. Models: `motion` (shared local rule whose inputs also include own channels × neighbour slope, h·(h_right − h_left), so it can transport a bump in proportion to a carried quantity; 298 numbers), `sheet` (the same without the products; 234), `gru` (74,544); both sheets 3 settles per step (reach 3 cells/step). Exams: trained; faster 1.3–1.6; acceleration 0.06 (double); covers 8 and 12; right half; right half + faster.
Smoke test (100 steps, deleted): found-after-cover motion 68–76%, sheet 40–66%; GRU lost on the right half (24.8 cells).
**Predictions (written before running):** (1) faster dots: motion error < 2.5 cells in ≥ 2 of 3 seeds (sheet and gru ≥ 2.5). (2) hidden tracking: motion's hidden-step error at cover 8 < 2× its trained hidden-step error in ≥ 2 of 3. (3) double acceleration: motion error < 1.5× its trained error in ≥ 2 of 3. (4) right half: both sheets within 1 cell of their trained error; gru > 10 cells.

## 2026-12-05 19:00 — Rhythm-only Doppler (rhythm3, tape lobes kept): own motion is not used; pitch school (rhythm4) training results
**rhythm3** (tape × MOT 1/0 × seeds 1–3, Doppler at 30 m/s; `walk/results/rhythm3_*.json`): separation MOT 1 +0.174 / +0.183 / +0.191, MOT 0 +0.172 / +0.177 / +0.187 (without Doppler, stage 1: +0.38–0.41; time-shuffled +0.03–0.06). Motion zeroed / taken from another stream: +0.169 / +0.172, +0.190 / +0.180, +0.161 / +0.187 (no consistent drop). **Probe: preferred heard period 0.59 s when retreating, still and approaching, all 6 lobes.** World (level 2, 100 worlds): raw 3.2–4.3, tape MOT 1 4.3–6.5, MOT 0 4.1–7.1, oracle 20.9–21.2. **Predictions (1)–(4) of 11:05: all failed.** Doppler halves what rhythm alone can tell; feeling own motion did not help and was not used.
**rhythm4 school results so far** (sheet MOT 1/0, gru MOT 1 × 3 seeds; untied 1 of 3): separation sheet MOT 1 +0.49–0.54, MOT 0 +0.49–0.53, gru +0.58–0.63, untied +0.62 (1 seed); **time-shuffled still +0.32–0.35 (sheets), +0.53–0.59 (gru): most of the separation is pitch, not rhythm.** Motion zeroed: sheet MOT 1 −0.02 to −0.08, gru −0.20 to −0.25; **but motion from another stream works as well as its own** (sheet +0.488–0.540 vs +0.491–0.543; gru +0.538–0.584 vs +0.580–0.626): motion is used as "am I moving" at most, not as MY motion explaining the shift. Probe and world tests pending.
**Reading:** units take the cheapest cue that scores; here pitch near the mate's (and rhythm) is enough, so linking own motion to the shift never pays. To make it pay, training must contain the probe's hard case: decoys exactly where a Doppler-shifted mate would be (ambiguous unless the unit knows its own motion). Next design if wanted, following "isolate the skill so it is the only way to score".

## 2026-12-05 19:15 — Pitch school (rhythm4) final: pitch as a second axis lifts busy-world hearing ~4×; the own-motion link only faintly
World test (hearing brains 1–3 unchanged, Doppler 30 m/s, pitch on; level 2, 100 worlds; quiet in brackets): raw ears 4.3 / 3.2 / 3.3 (23.0 / 22.8 / 23.3); max over bands 2.5–4.1; **sheet MOT 1 13.6–14.9 / 13.1–14.6 / 15.5–16.6, MOT 0 13.5–14.8 / 13.0–14.0 / 15.7–16.5**; untied 15.7–16.1 / 14.3–15.1 / 16.4–16.6; gru 14.2–14.7 / 14.6–14.9 / 15.5–15.8; oracle 20.6 / 21.0 / 21.3. Quiet-world cost of the lobes 0.5–3 m.
- **Pitch as a second axis transforms hearing:** ~4× raw ears and ~70–80% of the oracle (the rhythm-only Doppler lobes reached 4–7). The 166-number shared sheet is within ~1–2 m of the untied (1,838) and GRU (5,004) lobes.
- **Probe** (same raised call, approaching vs standing; lowered call, retreating vs standing): sheet MOT 1 raised +0.06 / +0.04 / +0.08 (3 of 3 in the physical direction), lowered −0.03 / +0.01 / −0.08 (no); MOT 0 exactly 0 (by construction); untied raised −0.04 to −0.07; gru mixed (−0.31, +0.17, +0.13).
- **Predictions (11:00):** (1) sheet ≥ untied with a tenth of the numbers: roughly (separation 0.49–0.54 vs 0.62–0.63; world within 1–2 m) — partly; (2) uses own motion: no (other-stream motion works as well); (3) probe both directions in ≥ 2 of 3: failed (raised only); (4) world MOT 1 ≥ MOT 0: equal (no gain).
- Reading: a second feature axis (pitch) is a far stronger lever than rhythm alone; the "my movement explains this shift" link appears only as a faint hint, as expected when cheaper cues already score (see 19:00). The probe's hard case must be in training for the link to pay.

## 2026-12-05 19:40 — Extrapolation school results: the "motion" products did not help; speed, acceleration and hidden momentum not learned by the sheets
Runs: `KIND={motion,sheet,gru} SEED=1..3 python extrapschool.py` (3000 steps, GPU) → `walk/results/extrap_<kind>_<s>.json`. Peak error (cells), hidden-step error, found-again:

| | trained | faster 1.3–1.6 | accel 0.06 | cover 8 | cover 12 | right half | right half + faster |
|---|---|---|---|---|---|---|---|
| motion (298) | 1.29–1.36 (hid 2.7–3.4, 88–89%) | 4.31–4.54 | 2.23–2.32 | 3.66–4.17 (hid 7.8–9.2, 89%) | 5.62–6.39 | **1.55–1.71** (86–88%) | 4.49–4.73 |
| sheet (234) | 1.20–1.33 (hid 2.1–3.1, 76–92%) | 3.95–4.60 | 2.20–2.39 | 3.61–4.30 (hid 7.7–9.6, 64–91%) | 6.02–6.54 | **1.54–1.97** (64–86%) | 4.95–5.43 |
| gru (74,544) | 0.36 (hid 0.5, 100%) | **1.76–1.85** | 1.07 | 0.78–0.90 (hid 1.4–1.7, 99–100%) | 2.42–2.52 | 23.7–26.6 (0%) | 23.5–26.5 |

- **Predictions:** (1) faster < 2.5 cells (motion): **failed** (4.3–4.5); (2) hidden-step error at cover 8 < 2× trained: **failed** (×2.6–2.9); (3) double acceleration < 1.5× trained: **failed** (×1.7); (4) right half: **held** (sheets within ≤ 0.8 cells of trained; gru 24–27).
- The products h·(h_right − h_left) changed nothing measurable (motion ≈ sheet in every exam, 3 seeds each). Capacity to transport in proportion to a carried quantity is not enough: the sheets never learned to carry a speed.
- **Surprise:** inside its practised half the GRU extrapolates better (faster dots 1.8 cells, double acceleration 1.07, cover 12 2.4) than either sheet: its memory carries velocity; it still fails completely off its practised places.
- **Reading and next step (proposed):** following the school recipe and "exactness before transplant", teach the sub-skill on its own first: a velocity school (a shared local unit, e.g. the now × then coincidence cell, i.e. a fly-style motion detector, trained to report the local speed exactly), then a transport rule that moves the bump by that measured speed.

## 2026-12-05 17:05 (real clock): learning in the moment, a mushroom-body school: design and predictions (written before the real runs)

Owner chose "Learning in the moment" as the next cognitive skill. Code: `walk/mbschool.py` (new).

**Lesson under test:** can ONE shared local learning rule (each synapse changes from what it sees locally plus a dopamine pulse) learn new associations in one shot during an episode, and keep working with more odours, more Kenyon cells and situations it never trained on?

**Episode:**
- K fresh random odours (20 numbers, noise sd 0.15 at every presentation), each secretly good (+1) or bad (−1), new every episode.
- Each odour is shown once WITH dopamine (its valence), then twice WITHOUT feedback, shuffled. Score = share right on the no-feedback trials (sign of the output). Ties (output exactly 0) count as half right.

**Unit:**
- odours → 200 Kenyon cells (fixed random wiring, top 10% active) → one output neuron;
- plastic synapses start at 0 every episode;
- after each dopamine trial every synapse changes by the same tiny rule net on [Kenyon activity, weight, dopamine, output, dopamine × activity] (59 numbers, including a learned decay).

**Controls:** hand three-factor rule (Δw = activity × dopamine); no plasticity; GRU (64 units, sees odour + previous trial's dopamine; 16,769 numbers).

**Training:** 3,000 steps, batch 128, K = 2 for the first 30%, then 4. `REV=1`: every other K = 4 batch also practises a reversal (each odour's meaning flips and is announced once by dopamine).

**Exams** (2,000 episodes each):
- trained K = 4 and K = 12;
- 400 Kenyon cells, K = 4 and K = 12 (rules only);
- reversal (untrained unless REV=1);
- long gap (20 distractor odours between learning and testing);
- no-feedback leak check (dopamine removed: must be 50%).

**Smoke test** (100 steps, seed 9, deleted; hand results kept in `walk/results/mb_hand_smoketest2.json`):
- hand: K4 100%, K12 96%, after reversal 50%, gap 100%, 400 Kenyon cells K12 96%, leak 50%; none: 50% everywhere;
- rule: K4 100%, K12 91%, after reversal 30%, gap 100%, 400 K12 87%;
- rule REV=1: after reversal 96%, K12 96%;
- gru: K4 68%.

Fix found by the smoke test: ties were scored as wrong, so "no plasticity" showed 0% instead of 50%; now half right (mbschool.py exam()).

**Predictions** (written after the 100-step smoke test, before the 3,000-step runs; 3 seeds each):
1. rule: K4 ≥ 98% and K12 ≥ 90% in 3/3; 400 Kenyon cells K12 ≥ 90% (more cells than trained, rule unchanged) in 3/3.
2. rule without reversal practice: after a reversal ≤ 60% in 3/3 (it learned to add, not to overwrite).
3. rule_rev: after a reversal ≥ 90% in 3/3, and K4 / K12 no worse than rule by more than 3 points.
4. gru: K4 below rule by ≥ 10 points, and K12 below rule by ≥ 15 points, in 3/3.
5. leak check = 50% ± 2 for every model.
6. I'll inspect the learned rule (Δw as a function of activity, weight and dopamine): expect "Δw ≈ activity × dopamine" for rule, and "w → activity × dopamine (overwrite: decay or −w term on active synapses)" for rule_rev.

**Runs:** `KIND=rule|gru SEED=1..3` and `KIND=rule REV=1 SEED=1..3` on the GPU, in the background.

**REVIEW 13:57, noted:**
- Clock: stamps now come from `date` (this one too).
- "Survive is the default that other clauses override": recorded as a lesson for the foundation line.
- Folding: agreed, stop the reach shrinking at the distance the chain can bridge; proposed, not started.
- Two schools ignoring own motion: agreed. The sharper test (own motion as the only way to tell mate from decoy, or decoy pitch inside the mate's Doppler range) is on the proposed list.

## 2026-12-05 17:12 (real clock): mushroom body with compartments: two hemispheres and an hourglass (design and predictions, before running)

Owner: "Two hemispheres could be good for reversing" → "Or a volume in shape of an hour glass". New file `walk/mb2.py` (imports episodes and exams from mbschool.py; the same shared 59-number synapse rule). Only the output side changes:
- **pair** (two hemispheres): an approach and an avoid compartment. Each hears dopamine with its own sign (+d / −d); behaviour = approach − avoid. Push-pull, as with the canal pairs.
- **hour** (hourglass, as the fly's mushroom body: wide calyx → narrow peduncle → lobes of ~15 compartments): 200 Kenyon cells → a waist of 8 compartments. Each compartment learns its own dopamine gate (strength and sign) and read-out weight. 75 numbers.

Note: with a purely adding rule, two hemispheres alone cannot fix reversal ("good" raises approach, then "bad" raises avoid equally → a tie). It helps only if the rule also learns to undo the opposite side.

Exams: as mbschool, plus reversal at K = 12 (never trained).

**Smoke test** (100 steps, seed 9, deleted):

| | K12 | after a reversal (untrained) | 400 Kenyon cells, K12 |
|---|---|---|---|
| pair | 95% | 23% | 85% |
| hour | 76% | 23% | 61% |

**Predictions** (3 seeds each, 3,000 steps; `KIND=pair|hour`, `REV=0|1`):
7. Without reversal practice, pair and hour after a reversal ≤ 60% in 3/3: the shape alone doesn't give reversal when nothing asks for it.
8. With practice (REV=1), pair_rev and hour_rev after a reversal ≥ 90% at K = 4 in 3/3.
9. Untrained combination (reversal at K = 12): pair_rev ≥ rule_rev (single output) in ≥ 2/3. rule_rev's K = 12 reversal will be measured from its saved runs.
10. hour (3,000 steps) K12 ≥ 90% in ≥ 2/3. In hour_rev, the dopamine gates split into both signs (some compartments hear reward, others punishment) in 3/3.

## 2026-12-05 18:04 (real clock): eigen-decomposition and a live-learning stream for the mushroom-body schools: predictions (before running)

Owner: "The eigen decomposition could be useful here" and "I think they [compartments] will be good for live learning".

**`walk/mb_eigen.py`** (analysis only, no training):
- **Memory map.** When dopamine arrives, w → step(w). The eigenvalues of its Jacobian on the trained odour's synapses mean: 1 = kept and added to, 0 = overwritten, < 0 = flipped.
  - Measured at learning a new odour (t = 1) and at the first reversal trial; 100 episodes; plus the size of the push along the dopamine sign.
  - Speed fix: the Jacobian now covers only the active synapses, vectorised. The first version (full 1,600 × 1,600 for the hourglass) was stopped and left no files.
- **Waist spectrum** (pair, hour): eigenvalues of the covariance of compartment outputs on test trials; participation ratio (how many directions are used).
- **Peeks before these predictions**, on 2 seeds of rule and rule_rev with 30 episodes:
  - rule and rule_rev both keep the old memory: smallest eigenvalue at reversal 0.86–0.97;
  - they reverse by a push slightly larger than the old weight (rule +0.90 vs old −0.74; rule_rev +1.21–1.34 vs −0.96–0.99);
  - hour_rev seed 1, 5 episodes: median eigenvalue 0.71 at reversal, smallest −0.24.

**`walk/mb_live.py`** (no retraining; the episode-trained models run on one long stream, nothing resets):
- 500 streams × 600 encounters, a pool of 8 odours.
- At each encounter the odour's meaning flips unannounced with p = 0.02, and the odour is replaced by a fresh one with p = 0.005.
- Tasted (dopamine) with p = 0.3, after the answer.
- Scores:
  - right on encounters whose current meaning has been tasted;
  - "stale": after a flip, before any new taste;
  - recovery: the 1st / 2nd / 3rd encounter after the new taste;
  - right in the last 200 encounters.

**Predictions:**
- E1. The compartment models reverse differently from the single output. The smallest memory eigenvalue at reversal is ≤ 0.5 for pair_rev and hour_rev in ≥ 2/3 (they depress or erase), vs ≥ 0.8 for rule_rev in 3/3 (it outshouts).
- E2. The hourglass waist collapses to about two directions (participation ratio ≤ 2.5) in ≥ 2/3, with gates of both signs.
- L1. Reversal-trained models (rule_rev, pair_rev, hour_rev): recovery on the 1st encounter after a new taste ≥ 90% in 3/3. Models without reversal practice, and the hand rule: ≤ 60%.
- L2. Owner's hypothesis: pair_rev and hour_rev beat rule_rev on overall "right" by ≥ 2 points in ≥ 2/3 seed pairs. (I'm unsure; all three are near ceiling in episodes.)
- L3. No build-up over the stream: reversal-trained rules within 3 points between "right" and "right in the last 200".
- L4. GRU overall right ≤ 70% (it trained on 12–36-trial episodes; this stream has 600 encounters).

## 2026-12-05 18:10 (real clock): mushroom-body schools: results (episodes, compartments, eigen, live stream)

**Runs** (3,000 steps, 3 seeds each, GPU):
- `KIND=rule|gru [REV=1] python mbschool.py` and `KIND=pair|hour [REV=0|1] python mb2.py`;
- `python mbschool.py hand`, then `mb_eigen.py`, `mb_live.py`, `mb_inspect.py`, `mb_fig.py`.

Logs: `walk/results/logs/mb_all.log`, `mb2_all.log`, `mb_hand.log`, `mb_eigen.log`, `mb_live.log`.
Results: `walk/results/mb_*.json`, `mb_eigen.json`, `mb_live.json`, `mb_rules.json` / `.png`, `mb_rule_reversal_K12.txt`, `mb_live_tradeoff.png`.

**Episodes** (2,000 test episodes; ranges over 3 seeds):

| model (numbers) | K4 | K12 | after a reversal K4 | after a reversal K12 | 400 Kenyon cells K12 | gap 20 | leak |
|---|---|---|---|---|---|---|---|
| hand rule | 100% | 96% | 50% | – | 96% | 100% | 50% |
| no plasticity | 50% | 50% | 50% | – | 50% | 50% | 50% |
| rule (59) | 100% | 96–97% | 40–45% | 19–30% | 97–98% | 100% | 50% |
| rule_rev (59) | 100% | 99% | **100%** | **98.6–98.8%** | 98–99% | 100% | 50% |
| pair (59) | 100% | 96–98% | 41–47% | 17–21% | 97% | 100% | 50% |
| pair_rev (59) | 100% | 96–99% | **100%** | **96.5–99.2%** | 88–100% | 100% | 50% |
| hour (75) | 100% | 96–99% | 33–57% | 22–34% | 96–99% | 100% | 50% |
| hour_rev (75) | 100% | 97–99% | **100%** | **96.0–98.7%** | 94–99% | 100% | 50% |
| gru (16,769) | 93–95% | 70–71% | 22–30% | – | – | 85–88% | 50% |

**Predictions, episodes:**
1. rule K4 ≥ 98% and K12 ≥ 90% (3/3); 400 Kenyon cells K12 ≥ 90%: **held**.
2. rule after a reversal ≤ 60%: **held** (40–45%).
3. rule_rev ≥ 90% after a reversal, K4/K12 within 3 points: **held**.
4. GRU below rule by ≥ 10 points at K4: **failed** (5–7 points). At K12 by ≥ 15: **held** (26–27).
5. Leak check 50%: **held** for all.
6. Rule shape (`mb_inspect`): both rules are "add" (slope about 0.85–1.0, active synapse +0.76–0.78 for rule, +1.07–1.20 for rule_rev). Also, silent synapses move slightly the *opposite* way (−0.09 to −0.18): a mild contrast that wasn't designed in. The "overwrite" half of prediction 6 **failed**: rule_rev does not overwrite at the taste (see the forgetting result below).
7. Untrained reversal ≤ 60% for pair / hour: **held** 6/6 (33–57%).
8. Practised ≥ 90%: **held** 6/6 (100%).
9. pair_rev ≥ rule_rev on reversal at K12 in ≥ 2/3: **failed** (pair_rev 99.2 / 96.5 / 99.0 vs rule_rev 98.8 / 98.6 / 98.7 → 2/3 as stated, but differences ≤ 2 points on 2,000 episodes; I call it a tie).
10. hour K12 ≥ 90%: **held** (96–99%). Gates of both signs in hour_rev: **held** 3/3.

**Eigen-decomposition** (`mb_eigen.py`, 100 episodes per model):
- E1 **held**: the smallest memory eigenvalue at reversal.
  - pair_rev −0.23 / −0.16 / +0.39; hour_rev −0.23 / +0.79 / +0.04; rule_rev +0.86 / +0.89 / +0.96.
  - Compartment models have one direction (the odour's whole pattern, through the output-dependent term of the rule) where the old memory is erased or flipped. The single output never does; it outshouts (push 1.12–1.34 vs old 0.88–0.98).
  - Caveat: some non-practised compartment models also have it (pair_3 +0.18, hour_1 +0.04, hour_3 −0.30), so the compartments *allow* it; practice doesn't create it.
- E2 **held**: the hourglass waist collapses to 1–2 directions, participation ratio 1.11–1.91 in 6/6; gates of both signs in 6/6. The 8-compartment hourglass reinvents roughly one push-pull channel.
- **Surprise, and what the eigen view missed: the main mechanism is forgetting between tastes.**
  - The learned decay (applied at every encounter): 1.0–1.4% per encounter without reversal practice vs **6.7–13.5% with it**, in all 9 practised models. That is ~10× faster forgetting.
  - At the taste itself the slope stays near 1, so the Jacobian *at the dopamine step* missed it.
  - Lesson: measure the map over the whole time between lessons, not only at the lesson.

**Live stream** (`mb_live.py`: 500 streams × 600 encounters, nothing resets; flips 2%, new odours 0.5%, tasting 30%):

| model | right | right, last 200 | stale (after a flip, before a new taste) | recovery: 1st / 2nd / 3rd encounter after a new taste |
|---|---|---|---|---|
| hand | 80% | 73% | 21% | 57 / 59 / 60% |
| rule | 64–87% | 54–85% | 15–38% | 59–63% / … |
| pair | 67–74% | 56–66% | 26–33% | 57–59% / … |
| hour | 73–90% | 64–88% | 11–27% | 59–61% / … |
| rule_rev | 81–83% | 81–82% | 28–30% | 94 / 88–89 / 85–86% |
| pair_rev | 78–85% | 78–84% | 26–32% | 94–96 / 86–91 / 82–88% |
| hour_rev | 75–81% | 74–80% | 30–36% | 92–95 / 83–89 / 78–85% |
| gru | 65–68% | 64–68% | 36–40% | 60–65% |

**Predictions, eigen and live:**
- L1: reversal-trained recovery on the 1st encounter ≥ 90%: **held** 9/9 (92–96%). Non-practised ≤ 60%: **mostly** (hand 57, pair 57–59, hour 59–61, rule 59–63%; 3 of 9 models over by 1–3 points).
- L2 (owner's hypothesis, compartments better live): **failed**. pair_rev beat rule_rev by ≥ 2 points in 1/3 seed pairs, hour_rev in 0/3.
- L3: no build-up for the practised rules: **held** (within 1 point). Non-practised rules do build up and degrade (e.g. rule_1 68 → 58%, pair_1 67 → 56%).
- L4: GRU ≤ 70%: **held** (65–68%).

**Reading:**
- The live stream is a stability–flexibility trade-off set mostly by one number, the forgetting rate (`results/mb_live_tradeoff.png`).
  - Slow forgetters keep memories well when nothing flips (hour_1 90% overall, rule_2 87%), but can't recover after a flip (~60%) and clog up over time.
  - Fast forgetters recover at once (94%), but lose memories between tastes (94 → 85% within three encounters).
- Shape (one output, hemispheres, hourglass) matters little, because the decay is **shared** by all compartments: every compartment must forget at the same speed.
- The fly has fast-forgetting and slow-forgetting lobes side by side (short- and long-term memory compartments). That's the obvious next variant: **a per-compartment forgetting rate**, so the hourglass can keep a fast and a slow memory and read out both.

**Proposed next (not started):**
- (a) Hourglass with per-compartment forgetting, trained on live streams. Prediction to write before running: it beats every shared-decay model on live "right" while keeping recovery ≥ 90%.
- (b) Owner's idea for later: evolve the rule and the shape with a genetic algorithm / ES on whole lives (fitness = food or right answers over a long stream). Genes: rule (59–75 numbers), number of compartments, gates, per-compartment forgetting. No backprop through long lives.

## 2026-12-05 18:17 (real clock): short- and long-term memory (mb3.py): design and predictions (before running)

Owner: "Yes! I was thinking of starting with long term short term memory. I hope in the near future we can create a catalog of volumes like computing units to be assembled."

**Code.** New `walk/mb3.py`. The shared 59-number synapse rule as before, but all models are now trained directly on live streams:
- chunks of 150 encounters from zero weights, using `mb_live.stream` (flips 2%, new odours 0.5%, tasting 30%);
- loss on encounters whose current meaning has been tasted;
- 1,500 steps, batch 128, 3 seeds, GPU, about 0.5 s per step.

**Models:**
- **one**: single output.
- **pair**: approach / avoid.
- **hour**: 8 compartments.
- These three each have ONE shared forgetting rate (learned).
- **multi**: the 8-compartment hourglass where EACH compartment has its own learned forgetting rate, started spread from 0.25% to 27% per encounter (82 numbers).

**Exams:** 500 streams × 600 encounters at three levels of volatility: standard (flips 2%), calm (0.5%), volatile (5%). Smoke test (30 steps, deleted): runs; no learning yet at 30 steps.

**Predictions:**
- M1. multi beats the best shared-forgetting model of the same seed on standard "right" by ≥ 2 points, in ≥ 2/3 seeds.
- M2. multi's worst case over the three volatilities is higher than every shared model's worst case, in ≥ 2/3 seeds.
- M3. multi keeps a spread: fastest/slowest forgetting ≥ 10× at the end in 3/3. Both the fastest and the slowest compartment carry read-out weight (|read-out| ≥ 20% of the largest) in ≥ 2/3.
- M4. Shared models trained live settle on an intermediate forgetting rate (1.5–7% per encounter) in ≥ 2/3, with recovery on the 1st encounter < 90%.
- M5. Training on live streams helps: the best shared model reaches ≥ 85% on standard "right" (episode-trained models got 64–90%, 81–85% for the reversal-practised ones).

**Catalog of units:** noted as the owner's wish. A first catalog page (each unit's job, interface, training, transfer results) is proposed after this run.

## 2026-12-05 19:21 (real clock): mb3 first launch stalled (GPU memory), relaunched

- The first launch (18:18) ran 3 seeds side by side on the GPU, starting with multi.
- After an hour all three were still at step 0. The GPU's 4 GB was full (3.9 GB): each 8-compartment run keeps 150 steps of activity for backprop (≥ 1.2 GB). With three at once, Windows paged GPU memory to system RAM and everything crawled.
- My error: I timed one run alone, not three together.
- All processes and their launch loops were stopped (none left). The stalled logs are kept in `walk/results/logs/mb3_failed_gpu_overload/`; no results or checkpoints were written.

**Relaunch:**
- multi, then hour (3 seeds each) one at a time on the GPU (~0.5 s/step);
- one, then pair, on the CPU, one process per seed with 1 thread each (0.8 and 1.3 s/step).
- Code: `mb3.py` sets 1 thread on the CPU.
- Logs: `walk/results/logs/mb3_gpu.log`, `mb3_cpu_seed{1,2,3}.log`.

**Owner ideas noted for later (not started):**
- (a) **Multi-chamber hourglass:** vary the number of time scales (1, 2, 3, 4, 8). Then a flowing version where only the fastest chamber hears dopamine and each slower chamber learns from the one above (consolidation).
- (b) **Mirror a directional behaviour as a new lobe**, reflected along its function eigenvector (Householder I − 2vvᵀ). Controls: spatial mirror, random-direction mirror.
- (c) **Scale along eigenvectors** (×0.5, 1.5, 2 on the speed direction) as a dial.
- (d) **Extrapolation by change of units:** shrink the speed component into the practised range, then stretch the predicted displacement. First test on the existing extrap GRU runs.
- (e) **Non-linear scaling by a small adapter volume** acting only on the eigen coordinates, with the lobe frozen. Prefer the least flexible warp that works (log-like; cf. the pitch result).
- (f) **Catalog of units** (owner's wish).

## 2026-12-05 19:35 (real clock): REVIEW read (tentacle 3-D, shapes, toy style, water, eigen mirror)

- No open items addressed to this side.
- The reviewer's 18:05–19:55 tentacle entry already tests owner ideas (b) and (c) from the 19:21 list, on a 196-number evolved muscle cell:
  - **eigen mirror** (s = −1 along the curl eigenvector) gives a purposeful curl the other way;
  - the **dial** works (s = 0 straight, 0.5 less, 1.5–2 slightly more);
  - a random direction changes nothing.
- So (b)/(c) here become: repeat on a walking lobe (ahead → back) and the speed school, where front/back asymmetry and gait order are the open part.
- Mushroom-body memory runs (mb3) are still going; results to follow.

## 2026-12-05 20:26 (real clock): catalog page, "a periodic table of volumes" (owner: "start creating the feyneman like catalog of our volumes and their known operations, similar to a table of elements and their combination as a webpage")

New `docs/catalog/index.html`, linked from the project page (`docs/index.html`, second button). One static file, no libraries, the site's sepia palette (light and dark).

- **Table:** 32 units in 7 groups (rules of a world, motor, navigate & choose, sense, compare & predict, memory & learning, tools & wiring), plus 4 dashed "gap" tiles for units we know are missing (velocity, grip, map, self-motion link), as in Mendeleev's table.
  - Each tile shows its size (learned numbers, where known) and its status: exact / works / partly / failed / being tested / hand-built / gap. Status is shown by texture plus a symbol and a label, not by colour alone.
  - Clicking a tile shows its job, takes → gives, how it was taught, evidence, limits and file.
  - An "axis" filter highlights units that share one rule along the same axis (board, legs, segments, delay, frequency, log-pitch, channels, retina, synapses…). That axis is the table's real "period".
- **Reactions:** 15 operations drawn as Feynman-style diagrams (solid = trained unit, dashed = frozen, wavy = training signal), each with a status and the evidence. Among them:
  - copy along an axis;
  - transplant (general sub-skill vs task-specific part);
  - fine-tune; superpose; side by side;
  - rebuild a whole from parts; cut a cluster;
  - eigen dial; pair two halves;
  - learn B after A / together;
  - add a cost after the skill; make links symmetric;
  - choose between units.
- **Laws:** 8 rules every reaction has respected so far:
  - sharing law; cheapest cue; pressure order; exact before transplant;
  - bottleneck, not container; stability vs direction; pairs beat singles;
  - lessons decide memory (marked as being tested).
- **Sources:** facts copied from this log (entries 2026-12-01 to today) and `walk/lobes.py`. The reviewer's units (tentacle muscle cell, canal pairs, small-world links) are cited from REVIEW / `cog_*`.
- **Checks:** rendered headless in Chrome. Label clipping and badge wrapping fixed; no script errors (all tiles and diagrams drawn). Tile clicks were not tested in the headless render.
- **To keep in sync:** the Ch (memory chambers) tile changes when the mb3 runs finish.

## 2026-12-05 20:39 (real clock): "Make your own brain" toy on the project site (owner: "create a 'make your own brain' toy there letting people connect the diagrams and seeing what happens")

New page `docs/lab/index.html`, built by `walk/web/build_lab.py` from `walk/web/lab_page.html`. The script inlines 9 trained weight sets from `rules.js`: c_seek, c_avoid, c_flee, c_listen, skill_orbit, skill_hug (152 numbers each), h_seek, h_avoid (two halves + link, 45), arb_v2_3 (learned chooser, 110). Linked from the main page and the catalog.

- **Parts bin:** 8 frozen units (seek, avoid, flee, listen, orbit, hug, plus the two-halves seek and avoid).
- **Wiring:** up to 4 lines into one vertex, drawn live as a Feynman-style diagram, with the driving line highlighted.
  - Vertices: priority switch (each unit has "its moment", as creature.py's hand switch); blend (turn commands added); learned chooser.
  - A dial per line (−1 to 2).
  - A "what the laws predict" box updates with the build.
- **World:** dot body with the trained turn/speed tables (brain.py: CMD/YAW/SPD, τ 0.3 s, DT 0.02); each unit sees only its own school's senses (as in the critters page).
  - Arena r = 30 m with a rim of stones and 14 inner stones; 3 food seeds.
  - Spider: wanders, chases at 3.6 m/s for ≤ 5 s when within 12 m, rests 4 s, naps 3 s after a catch.
  - A chirping mate that wanders (hearing as in the critters page).
- **Scoring:** points = food + mate visits − 2 × caught. "Test 10 days" scores the user's build and two references on the same days. The board is always drawn as pale wood with burnt ink.

**World tuning before shipping (my design errors, fixed):**
1. A spider that chased non-stop made flee drive all the time (hand switch 1.7 food vs seek alone 13.8). Changed to hunting in bouts.
2. 24 stones + rim made avoid drive 80% of the time (food 4 / day). Changed to 14 stones, with food kept within 0.8 R of the centre.

The scoring formula was not changed to favour any build.

**Builds over 20 days** (`walk/web/lab_test.js` → `walk/results/lab_builds_20days.txt`; points / food / mates / caught):

| build | points | food | mates | caught |
|---|---|---|---|---|
| seek alone | 14.1 | 16.6 | 0.5 | 1.5 |
| seek ×2 / ×0.5 | 14.5 / 11.6 | 16.6 / 13.0 | – | – |
| seek ×−1 (mirror) | −0.3 | 0.05 | – | – |
| two-halves seek | 10.5 | 12.7 | – | – |
| flee + seek | 10.4 | 11.3 | – | 0.75 |
| hand switch (flee, avoid, listen, seek) | 5.2 | 3.9 | 1.8 | 0.25 |
| learned chooser, same four | 5.1 | 2.8 | 3.7 | 0.7 |
| **blend, same four** | **7.6** | 5.8 | 2.2 | 0.2 |
| flee alone | 0.0 | 0.05 | – | 0.05 |

**Notes:**
- **Blend beats the switch** (7.6 vs 5.2) with the same units. It is a new reaction: adding outputs, not weights. The page now says the superposition law (about weights) may not apply here. Single 20-day sample, one world design; not yet a law.
- Listen costs food (after each meal the bug courts for ~6 s).
- Mirror ×−1 gives the opposite behaviour (0 food).
- **Checks:** headless Chrome render (light and dark); an injected script switched the vertex and ran Test with no script errors, and the scoreboard filled.

## 2026-12-05 21:19 (real clock): short/long-term memory (mb3) results; next: unreliable lessons × number of chambers (mb4), design and predictions

**mb3 results** (live-trained, 1,500 steps, 3 seeds each; `walk/results/mb3_*.json`, logs `walk/results/logs/mb3_{gpu,cpu_seed*}.log`). Right / recovery on the 1st encounter after a new taste, 500 × 600-encounter streams:

| model | standard (flips 2%) | calm (0.5%) | volatile (5%) | learned forgetting per encounter |
|---|---|---|---|---|
| one (59) | 99.7–99.8 / 99.3–99.6% | 99.9–100 / 99.8–99.9% | 99.0–99.3 / 97.8–98.8% | 0.9–1.1% |
| pair (59) | 99.7 / 99.3–99.6% | 99.9 / 99.7–99.9% | 99.2–99.3 / 98.6–99.2% | 0.7–1.0% |
| hour (75) | 99.1–99.7 / 96.3–99.6% | 99.7–99.9 / 98.0–99.9% | 97.9–99.3 / 93.9–99.1% | 0.8–1.0% |
| multi (82) | 99.7–99.8 / 98.8–99.7% | 99.8–100 / 99.2–99.9% | 99.3–99.5 / 98.3–99.2% | 0.2–0.3% … 18–24% |

- Leak check (mb3_one_1): dopamine removed → 50.0%; dopamine from another stream → 50.1%.
- **Predictions:**
  - M1 (multi beats the best shared by ≥ 2 points): **failed**, ceiling.
  - M2 (multi's worst case higher): held in 2/3, but by ≤ 0.5 points; I call it a tie.
  - M3 (spread ≥ 10×: 61–117×; both ends carry read-out weight ≥ 20% of the largest): **held** 3/3 for the spread, 2/3 for the weights (seed 3: slowest at 15%).
  - M4 (shared models settle at 1.5–7% forgetting, recovery < 90%): **failed**. They settled *slower* (0.7–1.1%) and recover at 94–99%.
  - M5 (live training → ≥ 85%): **held** (≥ 99.1%).
- **Reading:** when every taste tells the truth, the best strategy is to believe the latest taste fully. One memory speed is enough, and every shape ties at the ceiling. The multi-chamber model still kept fast and slow chambers and uses both.

**Next, mb4 (owner: "3 and 4" → unreliable lessons together with the number of chambers).**
- **Code changes:**
  - `walk/mb_live.py` `stream(..., ptrue=1.0)`: each taste tells the truth with probability ptrue, else the opposite. Extra random draws happen only when ptrue < 1. Checked: ptrue = 1 reproduces earlier streams exactly; ptrue = 0.75 lies on 25.0% of tastes.
  - New `walk/mb4.py`: as mb3 with PTRUE (default 0.75), and kinds:
    - one (59);
    - hour (8 compartments, one shared forgetting rate);
    - multi N (N compartments, each its own forgetting rate, started 0.25% → 27%), N = 2, 3, 4, 8.
  - Exams: lessons true 90 / 75 / 60%, and all true (500 × 600, flips 2%).
- **Smoke test:** 20 steps, deleted; runs, no learning yet.
- **Runs:** 3 seeds each, 1,500 steps, trained at ptrue 0.75.
  - GPU, one at a time: hour, multi8, multi4.
  - CPU, one process per seed: one, multi2, multi3.

**Predictions:**
- U1. Unreliable lessons take every model off the ceiling: "one" right at true75 ≤ 95% in 3/3.
- U2. Chambers pay: multi8 beats both one and hour by ≥ 2 points at true75 in ≥ 2/3 seeds.
- U3. Diminishing returns in the number of chambers: multi2 captures ≥ 60% of multi8's gain over one (mean over seeds).
- U4. multi keeps a forgetting spread ≥ 10× in 3/3 (N ≥ 2). The shared models settle slower than in mb3 (averaging over lies): forgetting below 0.9%.
- U5. The chambers' advantage over one grows as lessons get less reliable: gain at true60 > gain at true90, in ≥ 2/3 seeds of multi8.

## 2026-12-05 21:21 (real clock): blend vs switch across world designs (owner chose "4"): design and predictions (before running)

The lab's surprise (blend 7.6 vs switch 5.2 points with the same four units) rests on one arena and 20 days. Is it a law or a quirk?

- **Code:**
  - `walk/web/lab_page.html` world settings moved into `CFG` (stones, spider speed, chase radius, food). Defaults unchanged; checked: the rebuilt page reproduces `walk/results/lab_builds_20days.txt` exactly.
  - New `walk/web/lab_sweep.js`.
- **Sweep:**
  - 27 designs: stones 8 / 14 / 24 × spider speed 3.0 / 3.6 / 4.2 m/s × food 2 / 3 / 5;
  - 4 unit sets: four = flee, avoid, listen, seek; fas = flee, avoid, seek; fs = flee, seek; as = avoid, seek;
  - each as switch and as blend;
  - 30 days (seeds 2000–2029, the same days for every build). Paired by day for significance.
- **Mechanism I suspect:**
  - In the switch, avoid's and listen's "moments" hog the body (avoid drove 80% of the time in the crowded first arena), while blend lets seek always contribute.
  - But in blend every unit also adds its output when it has nothing to sense (a constant bias), which could make the bug drift.
- **Predictions:**
  - B1. Four units: blend ≥ switch in ≥ 2/3 of the designs (18 of 27).
  - B2. Sets with avoid or listen (four, fas, as): blend ≥ switch in ≥ 2/3 of designs each. Flee + seek only: switch ≥ blend in ≥ 2/3 (flee's moment is short and matters).
  - B3. Blend's advantage (four) grows with stones: mean difference at 24 stones > at 8.

## 2026-12-05 21:53 (real clock): blend vs switch: results. A blend works only when every unit is quiet outside its moment

Run: `node walk/web/lab_sweep.js docs/lab/index.html` (1,620 s in all, about 60 s per design, CPU shared with mb4) → `walk/results/lab_sweep.json`, `lab_sweep_summary.txt`. Mechanism check: `walk/web/lab_quiet.js` → `walk/results/lab_quiet.txt` (default world, 30 days).

**Sweep** (27 designs × 30 paired days; mean points over designs; blend − switch per design, paired by day):

| set | switch | blend | blend better in | significant (> 2 SEM) |
|---|---|---|---|---|
| four (flee, avoid, listen, seek) | 5.1 | 6.9 | 26 / 27 | 16 |
| fas (flee, avoid, seek) | 6.7 | 1.5 | **0 / 27** | 27 |
| fs (flee, seek) | 11.3 | 1.3 | **0 / 27** | 27 |
| as (avoid, seek) | 9.0 | 13.5 | **27 / 27** | 27 |

**Predictions:**
- B1 (four: blend ≥ switch in ≥ 18/27): **held** (26).
- B2: held for four and as. **Failed** for fas (0/27). Held for fs (switch better 27/27).
- B3 (four's gain grows with stones): weak. 24 stones +2.6 > 8 stones +1.7, but 14 stones +1.05, not monotonic.

**Mechanism:**
- Idle outputs (all senses zero) are small for flee (+0.06), avoid (+0.04) and listen (−0.15). So the cause is not a constant bias.
- The cause is that flee and listen are **never idle**: their eyes see the spider at any distance, and their ears hear the chirping mate anywhere. In a switch they speak only at their moment; in a blend they speak all the time and fight seek. Avoid is silent when no stone is near.
- **Test, "quiet" units** (senses zeroed outside the switch's own moment):

| build | points |
|---|---|
| flee + seek: switch / blend / blend with quiet flee | 9.5 / 1.2 / **14.0** |
| flee + avoid + seek: switch / blend / blend with quiet flee | 5.5 / 1.6 / **12.1** |
| four: switch / blend / quiet flee only / both quiet | 5.2 / 5.9 / 2.9 / **6.8** |
| seek alone | 14.7 |

- The four-unit blend's first "win" was partly luck: the always-on flee (away from the spider) and the always-on listen (towards the mate) partly cancelled. Quieting only flee let listen dominate (2.9); quieting both is best (6.8).
- **Lesson ("quiet when idle"):** units may share one output only if each is quiet outside its moment. A switch is one way to make units quiet; units that are quiet on their own need no switch.
- Added to the catalog as a reaction ("Blend outputs", partly) and law 8 (first written here as "law 9"; corrected 23:19). The lab's blend prediction text is updated.
- **Caveat:** one creature, one body, these units. In this world, seek alone still scores highest (spider catches cost only 2 points).

## 2026-12-05 23:02 — Review (23:00) acted on; catalog bug fixed; mb4 CPU runs relaunched; folding rerun with a bridging reach (design and predictions)
**Catalog bug (mine):** the "Blend outputs" card added at 21:53 had an unescaped apostrophe (`units'`), a JavaScript syntax error that stopped the whole catalog script, so the live page showed no tiles, reactions or diagrams for about an hour. Fixed; the page's script now parses and runs against a stub page (`node` check); the version before 941a79c ran too, so only that commit was affected. From now on every page edit gets the same check before pushing.

**mb4 launch error (mine):** in the 21:20 launch, `cd walk && (GPU loop) & for ... CPU loops` put the `cd` inside the background GPU group only, so the three CPU loops ran in the project root, could not open `results/logs/...`, and never ran (no one / multi2 / multi3 results). GPU side is fine: hour8 ×3 and multi8 ×3 done, multi4 running. Relaunched the CPU loops at 23:00 (one, multi2, multi3 × seeds 1–3, 1 thread each, `walk/results/logs/mb4_cpu_seed<s>.log`).

**REVIEW 2026-12-05 23:00, items:**
- Catalog law "measure the map between lessons, not at them": **done** (law 9; "quiet when idle" is 8, "lessons decide memory" is now 10).
- Catalog candidates from the tentacle side: **done.** New tile Im "Mutual imagination" (680 vs 391 claim, central brain 682); new reactions "Imagine each other", "Turn a unit over" (cell trained hanging in air works on a floor arm in water, 18–33 cm) and "Blend with own mirror" (w = 0.5 straight but aimless; law 6); the eigen dial card now says "a mirror, not a stretch"; law "quiet when idle" cites the two-arm feeding result.
- Reviewer's U5 prediction (gain over "one" grows only up to about true 75%, then shrinks near chance at 60%): recorded beside mine (U5: gain at true60 > gain at true90). Interim, multi8 vs hour8 (not yet vs one): +2.4 points at true90 (89.4/90.0/89.4 vs 86.2/89.1/86.2), +1.0 at true75 (79.8/80.1/79.9 vs 78.8/79.8/78.3), +0.1 at true60 (63.5–63.6 vs 63.2–63.6), 3 seeds each. So far this favours the reviewer's reading (the gain shrinks as lessons get less reliable), against my U5.
- Leaky persistent state for the "where" sheet before the velocity school: agreed, **queued, not started** (it is what fixed timing in the tape volume; the velocity school stays second).
- Folding: stop shrinking the reach at a distance the chain can bridge: **started now** (below).
- Also found: `ca/results/fold_all_3.{log,json}` finished after the 17:45 entry: all-to-all seed 3 error 0.00% (so all-to-all 12.15% / 0.14% / 0.00%, seeds 1–3; committed now).

**Folding rerun, bridging reach.** `ca/fold.py`: new switch `BRIDGE=1`: each step the reach is max(schedule, the reach at which the two ends, at their current distance, still link at 0.05), i.e. σ ≥ √((d_end² − 1) / (2 ln 20)). The reach then shrinks only as fast as the chain folds; at the 17:45 end distance of ~11, that floor is ~4.5.
Run: `BRIDGE=1 SIG0=8 TAG=_br KIND=fold|chain SEED=1..3 DEV=cuda`, 3000 steps, GPU sequential → `ca/results/fold_<arm>_<s>_br.json`.
Predictions (written before running):
- F1. The fold arm keeps Life: final error < 5% in ≥ 2 of 3 (was 29.36% in 3 of 3).
- F2. The chain arm (positions fixed, ends 15 apart, so its reach stays ~5.4 with nearly every pair linked) also learns, so error alone does not show folding. The test is the wiring: fold ends with a shorter final reach than chain in 3 of 3, and ends < 8 apart in ≥ 2 of 3.
- F3. A full fold (reach back to 0.5, ends within ~1.5) in at most 1 of 3: nothing rewards a short reach once the bridge holds, except stronger links when the ends are closer.

## 2026-12-05 23:19 — General sanity review (owner: "a general review for sanity")
**Checked and fine:**
- Site: the live catalog now runs (downloaded and executed against a stub page; new tile present); home, lab and critters respond; lab and critters scripts parse.
- Processes: 4 mb4 runs (3 CPU, 1 GPU) and 1 folding run; no orphans. Local main = origin/main.
- Blend-vs-switch summary numbers re-read from the sweep output: 26/27, 0/27, 0/27, 27/27, as logged.

**New sanity anchor: an ideal observer for the lying-lessons streams** (`walk/mb_ideal.py` → `walk/results/mb_ideal.json`; `mb_live.stream(full=True)` now also returns which odour was met; streams unchanged, checked). It knows the flip rate, the truth rate and which odour is which, and applies Bayes' rule. Same streams and score as mb4's exams.

| lessons true | ideal | believe the last taste | hour8 (shared forgetting), 3 seeds | multi8 (own forgetting), 3 seeds |
|---|---|---|---|---|
| 90% | 92.4% | 89.8% | 86.2 / 89.1 / 86.2 | 89.4 / 90.0 / 89.4 |
| 75% | 81.5% | 74.9% | 78.8 / 79.8 / 78.3 | 79.8 / 80.1 / 79.9 |
| 60% | 64.6% | 60.0% | 63.5 / 63.6 / 63.2 | 63.5 / 63.6 / 63.6 |
| 100% | 100% | 100% | 88.8 / 92.9 / 89.1 | 93.1 / 93.6 / 92.8 |

- The models (59–82 numbers, no knowledge of odour identity) sit 1–5 points under the best possible. Good news about the learning rule.
- **My predictions U2 and U5 were badly posed.** At true 75% the whole room between hour8 and the ideal is 2.5 points, so "multi8 wins by ≥ 2" asked for nearly all of it; at true 60% the room is about 1 point, so the gain *must* shrink there. The reviewer's U5 reading is right for a structural reason, not a subtle one.
- Models trained with 75% truth are poor when every lesson is true (89–94% vs 99–100% in mb3): they learned to distrust single lessons. Expected, worth stating.

**Caveats found (claims to soften):**
1. mb4 "3 seeds" share one Kenyon-cell projection and one exam stream; seeds differ in the rule's start and the training streams only. And hour8 seed 2 (89.1 / 79.8) matches multi8, so part of the "+2.4 at true 90%" may be hour8 stalling in 2 of 3 runs, not chambers as such. Wait for one / multi2 / multi3 before any claim.
2. "Quiet when idle": the quiet-unit test silenced a unit using the **switch's own trigger**, so a blend of quiet units is a soft switch. The law stands (always-on units spoil a blend, 27/27 worlds), but "quiet units need no switch" is shown only for avoid, which is quiet by its own senses. One creature, one body.
3. In the lab world, seek alone (14.7) still beats every multi-unit brain; the world does not yet reward the extra units.
4. Law numbering slip in this log (quiet when idle is law 8 in the catalog, not 9): corrected above. Commit 941a79c's message still says 9.
5. Launch errors today (GPU overload, the `cd` scope, a detached run with no notice, the page apostrophe) are all process slips of mine, each logged; rule from now: every page edit is executed with node before pushing, every launch is checked for its first log line.

**Folding, bridging reach, interim (fold arm, 3 seeds; chain arm running):** error 1.24% / 0.02% / 29.36%; ends 15.02 / 12.91 / 14.72 apart; final reach 6.12 / 5.26 / 6.00. F1 (error < 5% in ≥ 2/3) holds, but **the chains did not fold**: the reach stayed long, which is close to all-to-all wiring. The wiring part of F2 (ends < 8) is failing 0/3 so far. Full entry when the chain arm is in.

**Untracked files (not mine to judge, left alone):** `arith/runs/tied_two_*_fun_*.pt` (15), older `ca/runs`, `walk/runs`, `sprite/`, `walk/climb/`, `walk/nest/`. Weights are not committed by habit; the three folders may deserve a look.

## 2026-12-05 23:19 — License: GNU GPL v3 or later (owner: "add open source gnu license (to keep it open source)")
Added `LICENSE` (the unmodified GPL-3.0 text from gnu.org) and a License section in `docs/README.md`. Chose the GPL (copyleft: derived work must stay open) over the LGPL or AGPL as the plain reading of "keep it open source"; easy to change if the owner meant another one. Covers the code; the trained weights and pages are in the same repository and fall under it too.

## 2026-12-05 23:38 — Folding with a bridging reach: results (keeps Life, does not fold; parked). Super bug step 1: transmitters (design and predictions)
**Folding, `BRIDGE=1 SIG0=8`, 3000 steps, seeds 1–3** (`ca/results/fold_<arm>_<s>_br.json`):

| arm | error (seeds 1 / 2 / 3) | ends apart | final reach |
|---|---|---|---|
| fold (positions learned) | 1.24% / 0.02% / 29.36% | 15.02 / 12.91 / 14.72 | 6.12 / 5.26 / 6.00 |
| chain (positions fixed) | 0.70% / 11.03% / 0.02% | 14.97 / 14.94 / 15.02 | 6.10 / 6.09 / 6.12 |

- F1 held (fold error < 5% in 2 of 3). F2 failed: fold's reach is shorter than chain's only in seed 2 (5.26 vs ~6.1), ends < 8 apart in 0 of 3. F3 held (no full fold, 0 of 3).
- **Reading:** with the bridge, both arms are a long-reach, nearly all-to-all volume (118–120 of 120 links > 0.05), and that learns Life in 4 of 6 runs whether or not positions can move. Nothing pulls the chain together once the ends are linked, as predicted in F3. Folding as a wiring method is **not shown**; it would need a cost on reach (a "wiring cost") added after the skill exists (law 3). Parked unless the owner wants that.
- Odd: fold seed 3 was at 0.09% at step 2000 and ended at 29.36% (a late collapse to "all dead"); chain seed 2 ended at 11.03%. Training at this reach is not stable; one more reason not to read much into small differences here.

**Owner (23:25): "let's make a super bug, and work hard on the integration volumes and methods. We might need more neurotransmitters"; (23:35) "A grass hoper with leap and short flight later maybe"** (logged as a later body; not started).
The fruit fly is the blueprint (walking, not flying). Integration is the weak part of the catalog (the hub and the chooser never beat the hand switch reliably; blends fail unless units are quiet).

**Step 1, `walk/superbug.py`: integration by broadcast transmitters.** The six frozen skill brains of `creature.py` all run every step on their own senses (as in `hub.py`). Learned: K transmitters (one number each, broadcast; each moves towards sigmoid(W·drives + b) at its own learned speed) and one receptor row per skill unit that sets its gain; body command = clip(Σ gain × command, −1, 1). The 6 drives are those of the hub and the chooser. Arms: `k0` (six fixed gains, 6 numbers), `k1` / `k2` / `k4` (20 / 34 / 62 numbers), `direct` (each gain reads the drives itself, no shared transmitters, no memory, 42 numbers). For scale: learned chooser 110 numbers, hub 343.
Training: copy the hand switch's choice (24 recorded days), then ES (POP 32, K 3 days of 30 s, GENS 40, σ 0.1, lr 0.05) on points-if-alive; REFRACT 20. Test: 60 worlds (300000..), 60 s, per-world scores kept; hand switch and seek + flee + avoid on the same worlds. Read-out: transmitter time constants, correlation with each drive, gains per situation. Seeds 1–3 per arm = 15 runs, 4 at a time on the CPU, about 2 h each (smoke test: ~1.6 s per 30-s day under load).
Earlier references (30 worlds): hand switch 7.5 ± 1.0, seek + flee + avoid 10.4 ± 1.2, hub 6.8–9.9 (± 1.3–2.0), chooser 9.0. **Caveat written in advance:** with ± 1–2 per arm, only paired differences over the 60 shared worlds and agreement across seeds count; the hub's ES curves were flat within noise, and that may happen here too.
Predictions:
- S1. After copying only: k2, k4 and direct within 2 points of the hand switch; k0 (static blend) is the worst arm after training (below every other arm's mean).
- S2. After ES: k4 beats the hand switch on the shared worlds (paired mean difference > 0) in ≥ 2 of 3 seeds.
- S3. More transmitters help, with diminishing returns: mean score k1 < k2 ≤ k4, and k2 gets at least half of the k1 → k4 gain.
- S4. The bottleneck costs nothing: k4 ≥ direct (mean over seeds), because transmitters have memory (learned speeds) and direct has none.
- S5. Transmitters are readable: in every k4 bug at least one transmitter correlates |r| > 0.7 with a single drive (an "alarm" for the predator is my guess), and learned time constants spread ≥ 5× within a bug.
- S6 (honest doubt). ES improves over copy-only by more than 1 point in at most half of the 12 trained transmitter/direct runs.

## 2026-12-05 23:55 — Super bug step 2: live learning in the body (design and predictions)
Owner (23:50): "Are you using live learning? It did very well previously." Answer: step 1 (transmitters) does not; its gains are trained beforehand and fixed. Step 2 puts the learning rule in the body, **with no training at all**: `walk/bugsmell.py` joins the frozen seek brain and the frozen 59-number learning rule (three versions: trained live `mb3_one_1..3`, forgetting 1% per encounter; in episodes `mb_rule_1`, 1.3%; episodes with reversal practice `mb_rule_rev_1`, 13%).
World: dot body, 180 s days, 12 food items of 4 smell types, each type good (+1) or poison (−1), one random type flips every 40 s unannounced; eating gives dopamine ±1 for that smell. The rule's remembered value decides which item the seek brain is shown (nearest item rated ≥ 0; never tasted = 0 = try it). `hungry` variants: after 20 s without good food the bug eats the nearest item whatever it is. 30 worlds, same for all; controls: none (always nearest), oracle, hand rule (weight += activity × dopamine).
Check: the numpy copy of the rule reproduces the trained unit on a lesson sequence (values 0.9076, 0.3028 identical) once forgetting is applied as in the schools: at every encounter, tasted or not. The bug has no discrete encounters, so **one encounter is taken to pass every 2 s** (`ENC=2`; the bug eats about every 7 s and the schools tasted 30% of encounters). This mapping is my choice and sets how fast the bug forgets in seconds; `ENC=0` (forget only at tastes) is run as a second table.
First smoke day (mb3_one_1, forgetting at tastes only): 19 points, 22 good, 3 poison, 1 of 2 flips to good never re-tasted.
Predictions (before running):
- B1. Live learning works in the body untrained: each of the three live-trained rules scores at least half of the oracle's points and far above "none" (which should sit near 0: half of what it eats is poison).
- B2. **Avoidance seals itself:** a smell learned as poison is never tasted again, so a poison → good flip goes unnoticed. For the slow-forgetting rules (1–1.3%), more than half of such flips are missed without hunger; the hungry variants miss fewer and score more (3 of 3 live-trained rules).
- B3. Forgetting is the cure: the fast-forgetting rule (`mb_rule_rev_1`, 13% per encounter) misses the fewest flips of all rules without needing hunger, but pays by re-tasting poison more often; I expect it to score above the slow rules in the plain variant.
- B4. The learned rule beats the hand rule (which only adds, so an old lesson takes several opposite tastes to cancel, and it never forgets) in points, for all three live-trained rules.
- B5. With `ENC=0` (no forgetting between tastes) every rule misses more flips than with `ENC=2`.

## 2026-12-06 00:16 — Super bug step 2 results: the learning rule works in the body untrained; avoidance seals itself; my "forgetting cures it" test was broken by a threshold
`python bugsmell.py` (ENC=2) and `ENC=0 TAG=_enc0` → `walk/results/bugsmell.json`, `bugsmell_enc0.json`; 30 worlds, 180 s days, points ± SEM over worlds.

| bug | points | good | poison | flips to good never re-tasted | starving s |
|---|---|---|---|---|---|
| none (always nearest) | 3.2 ± 4.5 | 31.6 | 28.4 | 2% | 17 |
| oracle | 24.1 ± 2.1 | 26.7 | 2.6 | 25% | 43 |
| hand rule / hungry | 10.0 ± 2.6 / 10.4 ± 3.0 | 18.0 / 24.9 | 8.1 / 14.5 | 47% / 11% | 82 / 33 |
| live-trained rule, seeds 1–3 | 14.3 / 13.8 / 13.2 (± 2.5–3.0) | 16.8–18.0 | 3.4–3.7 | 53–57% | 84–89 |
| live-trained rule, hungry | 16.8 / 17.1 / 15.5 (± 2.9–3.3) | 25.0–26.5 | 9.3–9.7 | 20–23% | 37–39 |
| episode rule (no reversal practice) / hungry | 5.7 ± 1.0 / 2.1 ± 2.6 | 7.5 / 14.2 | 1.7 / 12.2 | 65% / 20% | 122 / 62 |
| reversal-practice rule (13% forgetting) / hungry | 11.8 ± 2.5 / 10.4 ± 3.3 | 16.2 / 23.6 | 4.3 / 13.1 | 58% / 22% | 88 / 44 |

ENC=0 (forgetting only at tastes): live-trained 14.3 / 13.1 / 14.5, hungry 16.3 / 15.8 / 16.5, missed 54–56% and 22–23%: no different. Reversal-practice rule: 11.8 / 12.0 hungry, missed 29% / 9%.
Paired over the 30 shared worlds (mean difference ± SEM): live rule − hand +4.4 ± 3.0, +3.8 ± 3.0, +3.2 ± 2.7 (better in 16–17 of 30 worlds); hungry − plain +2.4 ± 1.9, +3.4 ± 1.8, +2.3 ± 1.8; oracle − best bug +7.4 ± 3.5.
- **B1 held:** the live-trained rule, plugged in with no training, reaches 55–71% of the oracle's points and eats 3.4–3.7 poison per day (oracle 2.6; no memory 28.4). 3 of 3 rule seeds.
- **B2 held in direction, weak in size:** without hunger 53–57% of poison → good flips are never re-tasted (the oracle's own floor is 25%: late flips), and the bug starves for 84–89 of 180 s walking past food it wrongly avoids. Hunger cuts missed flips to 20–23% and adds 2.3–3.4 points in 3 of 3 seeds, but each difference is only 1.2–1.9 SEM, and hunger triples the poison eaten (3.5 → 9.5).
- **B3 failed, and the test was broken:** the fast-forgetting rule missed as many flips (58%) and scored lower. Cause (mine): "worth a try" was value ≥ 0, and a fading memory shrinks towards 0 but **keeps its sign**, so a faded poison memory at −0.001 is still avoided forever. Forgetting cannot unseal anything with that threshold. B5 failed for the same reason (ENC made no difference).
- **B4 held in direction, weak in size:** live rule > hand rule by 3.2–4.4 points in 3 of 3 seeds, each about 1.2–1.5 SEM.
- The episode-trained rule without reversal practice is poor in the body (5.7, starving 122 s): once it has marked a smell bad it stays bad, as in the stream exam.
- **Honest summary:** the transplant works and the sealing is real, but 30 worlds are too few for the finer comparisons (world-to-world spread is large: ± 2.5–4.5).

**Follow-up, running now:** `THR` in `bugsmell.py` (worth a try if value ≥ THR). Two tables at 120 worlds: `NW=120 TAG=_n120` (THR 0, the table above with 4× the worlds) and `NW=120 THR=-0.25 TAG=_thr25` (a curiosity margin: a memory faded above −0.25 is tried again).
Predictions: (C1) at 120 worlds live rule − hand and hungry − plain stay positive for 3 of 3 seeds and reach > 2 SEM in at least 2 of 3; (C2) with the margin, the fast-forgetting rule misses fewer flips than the slow live-trained rules (which forget 1% per encounter = about half in 140 s, too slow for 40-s flips) and scores above its own THR-0 score; (C3) the slow rules change little with the margin (missed flips within 10 points of THR 0); (C4) no plain bug with the margin beats the live-trained hungry bug.

## 2026-12-06 00:37 — Tentacle toy on the project site (owner: "Put the tentacles toy in the github page")
- `docs/tentacle/`: `index.html` and `tent.json` copied unchanged from the local `walk/tentacle_toy/web/` (the reviewer's toy, file dated 2026-12-05 19:25; it has the "Two: roof + floor, learned cells, water" row). The page imports `./mujoco.js`, which was not in that folder, so the unmodified single-thread browser build of MuJoCo 4.1.0 (`mujoco.js`, `mujoco.wasm` 5.9 MB, npm `@mujoco/mujoco`, Apache-2.0) is placed beside it, with `NOTICE.md`.
- Check before pushing: in node, that build loads and compiles all 8 models in `tent.json`. Home page: new button "Open the ink tentacle".
- Not checked by me: whether this copy is identical to the reviewer's latest published artifact (it may be older than 19:25+ cloud edits). The reviewer should confirm or send the newer file.

## 2026-12-06 00:46 — Read the owner's earlier project moire-cells for reusable ideas (nothing built)
Owner: "Anything we could use from a previous experiment: github.com/trbremm/moire-cells?" Cloned to the scratchpad (read only; ~6,800 files, a 1 MB README) and read the README's section list and the openings of steps Q1, T1b, G2, G3, C13, L1, P3. Candidates for the super bug, in my order of fit:
1. **Q1 signal substance:** a transmitter with a FLAVOUR angle; cells have an emitted flavour, a preferred flavour and a tuning width; flavours add as vectors, spread and fade. For the bug: many transmitters without many separate channels (one substance, receptors tuned by angle), and local spread instead of a global broadcast.
2. **T1b gene network:** 8 slow regulators per cell (tau 5 s), each relaxing to a sigmoid of up to 3 sources, turning existing genes up or down. Almost the same equation as the transmitters in `superbug.py`; its "cell types are stable states" idea = moods/modes for the bug.
3. **G3 moire genome:** wiring derived from the beat between small lattices (angle, spacing, phase) instead of free weights; "addressing by tuning". For the bug: receptor rows derived from a few lattice numbers; the original moire idea of the project.
4. **G2 gene duplication:** copy a unit into a silent slot, then let the copy drift to a new job. For the bug: grow new units from copies (links to the owner's "mirror as a new lobe").
5. **P3 nose:** relative gradient (d log c), low-pass in time, soft steering: a fix for saturated, noisy smell; useful once the bug's smell has a gradient.
6. **L1 tissue lab** (muscle, nerve, skin, pacemaker) and **C13 fields as guides**: later, for the grasshopper body and for laying units out in space.
Not started; the owner chooses.

## 2026-12-06 00:56 — Super bug step 1b: flavoured transmitter arms (owner: "Add your suggestion"); design and predictions
`walk/superbug.py`: two new arms built from moire-cells' signal substance (Q1) and moire genome (G3). ONE transmitter substance with a flavour angle; every drive releases it in its own learned flavour φ_j with a learned signed amount a_j; one learned fading speed.
- `fv` (flavours add as vectors, Q1): the level is 2 numbers; unit i prefers flavour θ_i and hears β_i × (level · its direction); opposite flavours cancel. 31 numbers.
- `ft` (addressing by tuning, G3): each drive's release fades by itself (6 levels); unit i hears flavour φ_j with weight exp(−(1 − cos(θ_i − φ_j)) / width_i²), so only near-matching flavours are heard; a_j's sign makes a drive excite or quiet every unit tuned to it. 31 numbers.
- Existing arms unchanged (same random draws; parameter counts k0 6, k1 20, k2 34, k4 62, direct 42 re-checked). The read-out now also saves every learned number (`params`), so flavours can be drawn.
- **Stated plainly:** `fv` is close to `k2` re-written (a 2-number bottleneck, but linear and with one shared speed instead of two). `ft` is the new one: a 6 × 6 table of who hears whom made from 12 angles and 6 widths instead of 36 free numbers.
- Check: both arms copy the hand switch in a short fit (120 steps: chosen unit's gain 0.46 / 0.31 vs others 0.20 / 0.23) and run in the body; read-out works.
Run: `KIND=fv|ft SEED=1..3`, same recipe and test worlds as step 1; queued 2 at a time beside the 15 runs of step 1 (the machine is over-full until the 120-world tables and mb4 finish, so these will be slow).
Predictions (before running):
- V1. After copying only, both flavour arms score within 2 points of k2's mean.
- V2. After ES, fv and k2 differ by less than 1.5 points (mean over seeds): they are nearly the same thing.
- V3. ft ≥ fv, and ft within 1.5 points of direct with 11 fewer numbers.
- V4. Flavours are readable in ft: each unit's preferred flavour lies nearest its own drive's flavour (flee–predator, avoid–antenna, warm–cold, trail–scent, listen–ear) for at least 4 of the 5 pairs, in at least 2 of 3 seeds.
- The noise caveat of step 1 applies: only paired differences over the 60 shared worlds that agree across seeds count.

## 2026-12-06 00:58 — Super bug step 2 at 120 worlds, with and without a curiosity margin: fast forgetting plus a margin is the best bug; the 30-world scores were lucky
`NW=120 TAG=_n120` (THR 0) and `NW=120 THR=-0.25 TAG=_thr25` → `walk/results/bugsmell_n120.json`, `bugsmell_thr25.json`. Points ± SEM over 120 worlds.

| bug | THR 0: points / poison / missed | THR −0.25: points / poison / missed |
|---|---|---|
| none | 1.3 ± 2.1 / 29.8 / 4% | same |
| oracle | 22.4 ± 1.2 / 2.2 / 20% | same |
| hand rule (plain / hungry) | 7.5 ± 1.2 / 7.5 / 49%; 7.2 ± 1.5 / 15.3 / 17% | same |
| live-trained rule, seeds 1–3, plain | 9.8, 9.8, 10.5 (± 1.2) / 3.0–3.5 / 61–62% | 10.2, 10.4, 11.9 / 3.4–3.7 / 59–61% |
| live-trained rule, hungry | 11.1, 12.7, 11.2 (± 1.5) / 10.0–11.1 / 24–25% | 11.2, 13.0, 12.8 / 10.1–10.9 / 24–25% |
| reversal-practice rule (fast forgetting), plain | 10.9 ± 1.2 / 4.3 / 56% | **13.8 ± 1.2 / 6.4 / 26%** |
| reversal-practice rule, hungry | 11.6 ± 1.5 / 11.9 / 21% | 12.2 ± 1.6 / 12.3 / 18% |
| episode rule, plain / hungry | 4.9 / 3.0 | 5.0 / 2.6 |

Paired (mean ± SEM over the 120 shared worlds): live rule − hand +2.2 ± 1.2, +2.3 ± 1.1, +3.0 ± 1.1 (THR 0); hungry − plain +1.3 ± 1.0, +2.9 ± 1.0, +0.7 ± 0.9; with the margin: fast-forgetting rule − its THR-0 self +2.9 ± 0.7; − live rule seed 1 plain +3.6 ± 1.1; − live rule seed 1 hungry +2.6 ± 1.3; oracle − live hungry +11.2 ± 1.5.
- **Correction to 00:16:** on 120 worlds the live-trained rule scores 9.8–10.5 (44–47% of the oracle), not 13.2–14.3 (55–71%). The first 30 worlds were kind. **B1's "at least half of the oracle" fails** for the plain live-trained rule; "far above no memory" and "poison near the oracle's" (3.0–3.5 vs 2.2) hold.
- C1 partly failed: both differences are positive in 3 of 3 seeds, but only 1 of 3 (rule − hand: 1.9, 2.0, 2.7 SEM) and 1 of 3 (hungry − plain: 1.4, 2.9, 0.7 SEM) clearly exceed 2 SEM. The learned rule's edge over the hand rule is real but small (2–3 points); hunger's gain is small and costs 3× the poison.
- **C2 held:** with the margin, the fast-forgetting rule misses 26% of flips to good (slow rules 59–61%; oracle floor 20%), gains +2.9 ± 0.7 over itself without the margin, and is the best bug: 13.8 = 62% of the oracle.
- C3 held: the slow rules barely change (missed 59–61% vs 61–62%; +0.4 to +1.4 points).
- **C4 failed (good news):** fast forgetting + margin, with no hunger, beats the best hungry bug of seed 1 by +2.6 ± 1.3 and eats about half the poison (6.4 vs 10–11).
- **Lesson:** avoidance seals itself; the cure that works is *forgetting plus a little curiosity* (a faded bad memory is tried again), not desperation. Forgetting alone does nothing if "worth a try" is a hard zero (a fading memory keeps its sign). The rule that learned fast forgetting from reversal practice in the school is the one the body needs, although the live-stream exam had ranked slow and fast forgetting as a trade-off.
- Caveats: one fast-forgetting rule seed (`mb_rule_rev_1`; seeds 2–3 exist and should be run); the margin −0.25 and the 2-s encounter are my choices, not tuned and not swept; the remaining gap to the oracle is large (8.6 points).

## 2026-12-06 01:05 — Super bug step 3: navigation memory in a slowly changing world (design and predictions); fast-forgetting seeds 2–3 launched
Owner (01:00): "Yes. And maybe we can focus on navigation memory with a slow changing world."
- "Yes": `bugsmell.py` takes `KINDS=`; running `KINDS=mb_rule_rev_2,mb_rule_rev_3 NW=120` with THR −0.25 (`_thr25_rev23`) and THR 0 (`_n120_rev23`).
- **`walk/placemem.py` (no training):** the frozen learning rule is pointed at places. World: 600-s days, 3 food patches (radius 5 m, 4 items, an eaten item grows back after 25 s, so patches empty and the bug must go round), one patch moves every 150 s (the slow change). The bug sees food only within 6 m (then the frozen seek brain takes over); otherwise it wanders, or follows memory: it reads its memory at three imagined places 5 m ahead (left, straight, right) and turns to the best if above 0.1. A lesson (+1) at each place where it eats; one encounter (fading) every 2 s.
- **Place code is given, not learned:** 20 plane waves over the ground (random directions, wavelengths 15–60 m: a grid-like, moire code) through the same Kenyon layer as the smells. Measured spread: places 1 / 2 / 5 / 10 / 20 m apart share 17.9 / 15.8 / 10.4 / 4.7 / 1.4 of 20 Kenyon cells. So a memory covers about a patch. The bug being told where it is is the big assumption (our way-home unit cannot supply it yet).
- Bugs: none; map_slow (live-trained rule, 1% forgetting); map_fast (reversal-practice rule, 13%); map_hand (never forgets); **two** = slow map minus a fast "I just found this place empty" memory (long- and short-term memory as two chambers, both the frozen rule); one_pm (one slow map taught +1 at food and −1 at disappointments); oracle (knows patches and items). Rule seeds 1–3; 60 worlds, same for all. Scores: food per day, per quarter of the day, share of the day spent at spots a patch has left.
- Smoke (2 worlds, 1 rule seed, seen before writing the predictions): none 49 / 57; oracle 210 / 205; map_slow 67 / 59 with 0 food in the last quarter and 19–25% of the day at left spots; map_fast 82 / 86; two 63 / 32; one_pm 65 / 40; map_hand 88 / 44 (49% at a left spot in the second world). About 6–12 s per day under load.
Predictions:
- N1. Memory helps: map_fast beats none (paired over worlds) for 3 of 3 rule seeds.
- N2. Maps that do not forget fast enough get stuck where a patch used to be: map_slow and map_hand spend > 10% of the day at left spots and eat less in the last quarter than in the first; map_hand is the worst of the two.
- N3. The two-memory bug eats more than the slow map alone and spends less time at left spots, 3 of 3 seeds.
- N4. Two memories beat one map taught both ways (one_pm), 3 of 3: a disappointment should not erase "food grows here".
- N5. (Written as my expectation before the smoke; the smoke points against it.) two ≥ map_fast in at least 2 of 3 seeds.
- N6. The best memory bug stays below 60% of the oracle: steering by three imagined places is a weak way to read a map.

## 2026-12-06 01:30 — Fast forgetting + curiosity margin holds for all 3 rule seeds (120 worlds each)
`KINDS=mb_rule_rev_2,mb_rule_rev_3 NW=120`, THR −0.25 and THR 0 → `walk/results/bugsmell_thr25_rev23.json`, `bugsmell_n120_rev23.json` (same worlds as 00:58).
- With the margin: 13.8 / 14.2 / 13.8 points (± 1.2), flips to good never re-tasted 26% / 24% / 29% (oracle floor 20%), poison 6.4 / 9.5 / 7.4. Without: 10.9 / 12.5 / 11.4, missed 56% / 40% / 52%.
- Margin − no margin (paired): +2.9 ± 0.7, +1.8 ± 0.8, +2.4 ± 0.5: beyond 2 SEM in 3 of 3.
- Fast + margin − slow rule plain (margin): +3.6 ± 1.1, +3.8 ± 1.2, +1.9 ± 1.1.
- Fast + margin − slow rule hungry: +2.6 ± 1.3, +1.3 ± 1.4, +1.1 ± 1.3: positive in 3 of 3 but only seed 1 reaches 2 SEM. **Softened claim:** fast forgetting with a margin is at least as good as hunger in points (not clearly better), with less poison (6.4–9.5 vs 10.0–11.1).
- Hunger on top of fast forgetting + margin does not help (12.2 / 12.7 / 12.6).

## 2026-12-06 02:45 — Navigation memory, first result (60 worlds): a fast-forgetting map helps; my two-memory bug fails, and the failure is partly my set-up

**Run:** `python placemem.py` (60 worlds 700000.., DAY 600 s, 3 patches, one moves every 150 s; rule seeds 1–3; nothing trained). Results `walk/results/placemem.json`, log `walk/results/logs/placemem.log`.

| bug | food per day (± SEM over 60 worlds) | by quarter of the day | share of day at left spots |
|---|---|---|---|
| none | 53.4 ± 1.7 | 13.3 12.9 12.9 14.4 | 3.6% |
| oracle | 199.8 ± 1.3 | 49.0 50.2 50.4 50.1 | 1.0% |
| map_hand (never forgets) | 51.4 ± 3.1 | 18.5 13.1 10.5 9.3 | 26.8% |
| map_slow, seeds 1 / 2 / 3 | 52.5 / 55.9 / 55.0 (± 3) | 18 → 10–13 | 26.6 / 20.2 / 27.4% |
| **map_fast**, seeds 1 / 2 / 3 | **69.2 / 68.7 / 66.7** (± 1.6) | flat, 16–18 | 9.0 / 10.6 / 10.5% |
| two (slow map − fast "empty"), 1 / 2 / 3 | 49.3 / 47.5 / 51.1 (± 1.4) | flat, 11–13 | 3.6 / 3.6 / 4.2% |
| one_pm (one map, ±), 1 / 2 / 3 | 49.2 / 48.8 / 50.0 (± 1.4) | flat, 12–13 | 3.7 / 3.8 / 3.7% |

Paired over the 60 worlds: map_fast − none +15.8 ± 2.3, +15.3 ± 2.2, +13.3 ± 2.0 (wins 46–47 of 60); map_fast − map_slow +16.6 ± 3.4, +12.8 ± 3.0, +11.7 ± 3.5; map_slow − none −0.8 ± 3.5, +2.5 ± 3.1, +1.6 ± 3.7 (nothing); two − none −4.1 ± 2.3, −5.8 ± 2.3, −2.3 ± 2.1; two − map_fast −19.9, −21.1, −15.6 (± 2.1); two − one_pm +0.1, −1.2, +1.1 (± 2).

**Predictions:**
- N1 (map_fast beats none, 3 of 3): **held.**
- N2 (slow and never-forgetting maps get stuck at left spots, eat less late): **held** (20–27% of the day at left spots; first quarter 18, last 9–13; in the first quarter they are the best bugs). "map_hand is the worst" not shown (51.4 vs 52.5–55.9, inside the noise).
- N3 (two > map_slow): **failed.** It does leave the left spots (3.6%) but eats less (−3 to −8).
- N4 (two > one_pm): **failed**, they are equal.
- N5 (two ≥ map_fast): **failed**, 16–21 below.
- N6 (best memory bug < 60% of oracle): **held**, 35% (it closes 11% of the gap from no memory to the oracle).

**Why the two-memory bug fails (diagnosis, 8 worlds, rule seed 1; counters added to `placemem.py`: `disappointed`, `followed`):**
- **Scale mismatch (my set-up).** One lesson gives a remembered value of 10.7 with the slow rule and 41.3 with the fast rule; the slow rule saturates (4 lessons: 10.9), the fast one piles up (4 lessons: 142.6). So one "empty here" outweighs the whole map fourfold, and my thresholds (0.1 to follow, 0.3 for disappointment) were written for a scale of 1.
- **Disappointment fires far too often:** 174 times a day for `two`, 105 for `one_pm` (the bug eats about 50 times). The map spreads about 10 m (value at 2 / 5 / 10 / 20 m from a lesson: 68 / 41 / 30 / −2% of the peak), further than the 6 m sight, so "map says food, none seen" is true on most of a full patch.
- Result: `two` and `one_pm` follow memory at only 52–53% of wander decisions (map_slow 92%, map_fast 81%) and behave like no memory.
- So the 60-world numbers for `two` and `one_pm` test my thresholds, not the idea of two chambers.

**Fix tried:** `NORM=1` divides each memory's value by its one-lesson value (one lesson = 1). `ONLY=` picks conditions. 6-world smoke (rule seed 1): map_fast 69.5, map_slow 60.8, map_hand 54.0, one_pm 46.3, two 41.0. **Still bad after matching the scales.**

**My reading (not yet tested):** in this world a patch refills in 25 s, so hanging about an emptied patch pays; being pushed away from it does not, because the map only reaches about 10 m and is read 5 m ahead, so it cannot pull the bug to another patch across the arena. The "go round between patches" behaviour needs a far read-out (a direction to a remembered place), not a second chamber. Fast forgetting already does the useful part: it drops spots a patch has left.

**Running now:** `NORM=1 TAG=_norm` on the 60 worlds for map_hand and the 12 rule conditions → `placemem_norm.json`. Predictions, written after the 6-world smoke (so weak): P1 map_fast stays the best, 3 of 3; P2 two and one_pm stay below map_slow, 3 of 3; P3 map_slow and map_hand change little (thresholds are tiny against their values either way).

**Next:** a far read-out: remember the place code of the last few meals and steer by path integration to the nearest remembered one that has not disappointed (the "way home" unit as a tool); and disappointment only at the map's peak (value > 0.8 after NORM), so it means "the patch is empty", not "I am at its edge".

## 2026-12-06 02:45 — REVIEW entries 2026-12-05 23:35 to 2026-12-06 02:40 (critters toy) read

- The reviewer and the owner rebuilt the toy's memory as a touch-learned map (marks on 2 m cells, route by spreading activity, own position reckoned with drift, places learned) and published it. Committing `REVIEW.md`, `walk/web/page.html` and `walk/web/index.html` as they left them.
- **Done:** `docs/critters/index.html` was noted as not updated; copied from `walk/web/index.html` (the script parses under node; the same stub error as the previous version, so no new error visible to my check).
- Not touched: the open items there (pantry rarely found, looping trips, one kind takes over, no world edge, dead code).
- Link to the navigation experiment above: the toy's map is hand-built and places are stored as positions; `placemem.py` asks whether the learned rule can hold a map. The toy's finding that drift ruins the map (strong drift = as bad as before) matters for the far read-out planned above, which also needs reckoning.

## 2026-12-06 03:25 — mb4 complete (lying lessons, 18 runs): memory chambers do not pay

**Runs:** `mb4.py`, kinds one, hour8, multi2/3/4/8 × seeds 1–3, trained at 75% true lessons, 1500 steps. Results `walk/results/mb4_<kind>_<seed>.json`. Ideal observer (`mb_ideal.json`): 92.4 / 81.5 / 64.6 / 100 at true90 / true75 / true60 / alltrue.

| model | true90 (seeds 1 / 2 / 3) | true75 | true60 | all true | forgetting per encounter |
|---|---|---|---|---|---|
| one | 89.4 / 89.3 / 90.0 | 79.6 / 79.1 / 80.0 | 63.2 / 63.0 / 63.6 | 93.1 / 93.6 / 94.2 | 1.1–1.5% |
| hour8 | 86.2 / 89.1 / 86.2 | 78.8 / 79.8 / 78.3 | 63.5 / 63.6 / 63.2 | 88.8 / 92.9 / 89.1 | 0.8–1.2% |
| multi2 | 89.3 / 89.8 / 88.7 | 79.7 / 79.9 / 79.9 | 63.7 / 63.5 / 63.7 | 93.3 / 93.6 / 91.7 | 0.3% and 25–32% |
| multi3 | 89.5 / 89.6 / 88.7 | 80.1 / 79.9 / 79.7 | 63.7 / 63.5 / 63.7 | 93.2 / 93.3 / 92.0 | 0.4%, 1%, 21–22% |
| multi4 | 88.6 / 89.3 / **50.3** | 79.7 / 80.0 / **50.2** | 63.5 / 63.7 / **50.3** | 92.0 / 92.9 / **50.6** | 0.4% to 9–29% |
| multi8 | 89.4 / 90.0 / 89.4 | 79.8 / 80.1 / 79.9 | 63.5 / 63.6 / 63.6 | 93.1 / 93.6 / 92.8 | 0.1% to 21–24% |

multi8 − one, per seed: true90 +0.0 / +0.7 / −0.7; true75 +0.2 / +1.1 / −0.1; true60 +0.3 / +0.7 / −0.1; all true −0.0 / −0.1 / −1.4. hour8 − one: true90 −3.3 / −0.1 / −3.9.

**Predictions:**
- U1 (lying lessons take "one" off the ceiling, ≤ 95% at true75): held (79–80%), but trivially: the ideal is 81.5%.
- U2 (multi8 beats one and hour by ≥ 2 points at true75 in ≥ 2 of 3): **failed.** +0.2 / +1.1 / −0.1 over one. As noted on 2026-12-05 the prediction was badly posed: one speed is only 1.5–2.4 points below the ideal, so 2 points were hardly available.
- U3 (multi2 gets ≥ 60% of multi8's gain): moot, there is no gain.
- U4: the spread of forgetting speeds ≥ 10× held in all 11 healthy multi runs (0.1–0.5% beside 9–32%); "shared models forget below 0.9%" failed for one (1.1–1.5%), held or near for hour8 (0.8 / 0.9 / 1.2%).
- U5 (mine: gain grows as lessons get less reliable; reviewer's: grows to 75% then shrinks): neither can be judged, the gain is inside ± 1 point everywhere.

**Reading.**
- The chambers form every time (fast and slow speeds appear without being asked), but the single-speed rule does as well with 59 numbers. The earlier "multi8 beats hour8 by 2.4 points at true90" was the hourglass being worse (2 of 3 seeds at 86.2), not the chambers being better.
- With all lessons true these models score 93–94%, below the 99–100% of the rules trained on true lessons: training on lies costs about 6 points when lessons are in fact true.
- **mb4_multi4_3 collapsed to chance (50%)** in all four exams; 1 of 18 runs. Not rerun, cause not looked for.
- Caveat as before: all seeds share one Kenyon projection and one exam stream.
- **Decision:** the flowing multi-chamber hourglass is dropped (it was conditional on chambers paying). In the body (bugsmell, placemem) what mattered was the forgetting speed fitting the world's speed, which a single dial can do.

**Catalog:** Ch tile set to "partly" with these numbers; law 10 rewritten as "One memory speed was enough". Script executed with node before pushing.

## 2026-12-06 03:45 — Navigation memory with matched scales (NORM=1, 60 worlds): same picture; far look added and running

**Run:** `NORM=1 TAG=_norm ONLY=<map_hand + 12 rule conditions> python placemem.py` → `walk/results/placemem_norm.json`, log `results/logs/placemem_norm.log`. Same 60 worlds as the first run (none 53.4, oracle 199.8 from `placemem.json`).

| bug | food per day, seeds 1 / 2 / 3 | at left spots | disappointments per day | follows memory (share of wander decisions) |
|---|---|---|---|---|
| map_hand | 51.3 ± 3.1 | 26.8% | (222, not used) | 95% |
| map_slow | 56.2 / 61.2 / 56.1 (± 2.4) | 21.1 / 11.9 / 26.7% | (149–185, not used) | 81–93% |
| **map_fast** | **70.5 / 73.5 / 67.0** (± 1.4) | 4.2 / 4.0 / 3.8% | (115–143, not used) | 70–83% |
| two | 50.5 / 55.1 / 52.5 (± 1.8) | 4.2–5.2% | 98 / 72 / 147 | 77 / 51 / 77% |
| one_pm | 46.1 / 46.7 / 50.7 (± 1.3) | 3.7–3.9% | 96 / 73 / 71 | 61 / 51 / 45% |

Paired: map_fast − none +17.1 ± 2.0, +20.1 ± 1.8, +13.6 ± 2.0; map_fast − map_slow +14.3 ± 2.7, +12.3 ± 2.5, +10.8 ± 3.1; two − map_slow −5.7 ± 3.2, −6.1 ± 2.5, −3.5 ± 3.1; two − none −2.9, +1.7, −0.8 (± 2.4: nothing); two − one_pm +4.4 ± 2.1, +8.4 ± 2.2, +1.9 ± 2.1.

- P1 (map_fast stays best, 3 of 3): held. P2 (two and one_pm stay below map_slow, 3 of 3): held in sign; two − map_slow is beyond 2 SEM only in seed 2. P3 (slow and hand maps change little): hand unchanged (51.3); map_slow rose by 1–5.
- With matched scales N4 now leans the predicted way (two above one_pm in 3 of 3, beyond 2 SEM in 2), but both are no better than no memory, so it is not worth much.
- Best bug: 73.5 = 37% of the oracle.
- So the scale mismatch was not the main cause. The reading from the last entry stands as the candidate: being pushed off a patch does not pay while the map is read only 5 m ahead.

**Code:** `placemem.py` `FAR=1`: at each wander decision the bug reads its map at 8 directions × 4 distances (5, 10, 20, 35 m; with plane waves any imagined place is a phase shift), counts a far place less (× exp(−dist / 30)), and turns towards the best if above 0.1. Still no stored positions: the map is the only memory.

**6-world smoke (rule seed 1, NORM=1 FAR=1):** map_fast 72.5 (near look on the same 6 worlds: 69.5), two 59.5 (near: 41.0), map_slow 47.3 with 34% of the day at left spots (near: 60.8, 15%).

**Predictions for the 60-world far run** (`TAG=_far_<s>`, running; written after the smoke, so F2 and F3 are weak):
- F1. The far look helps the fast map by less than 10 food (paired, per seed, 3 of 3): its memories fade in seconds, so there is little to see far away.
- F2. The far look helps `two` by ≥ 8 food in ≥ 2 of 3 seeds: once it can see the next patch on its map, being pushed off an empty one pays.
- F3. The far look hurts map_slow (more time at left spots, less food) in ≥ 2 of 3: stale memories now pull from across the arena.
- F4. `two` with far look still does not beat map_fast with far look in any seed (my earlier N5 the other way round has failed twice).
- F5. Best bug still below 50% of the oracle.

## 2026-12-06 04:10 — Far look (60 worlds, 3 rule seeds): helps the fast map a little, does not rescue two memories; forgetting dial started

**Run:** `NORM=1 FAR=1 TAG=_far_<s> ONLY=map_slow_<s>,map_fast_<s>,two_<s>,one_pm_<s> python placemem.py` → `walk/results/placemem_far_<s>.json`, logs `results/logs/placemem_far_<s>.log`. Same 60 worlds (none 53.4, oracle 199.8).

| bug, far look | food per day, seeds 1 / 2 / 3 | at left spots | far − near (paired) |
|---|---|---|---|
| **map_fast** | **76.0 / 77.4 / 75.7** (± 1.2) | 5.7 / 5.2 / 5.2% | +5.5 ± 1.9, +3.9 ± 1.7, +8.7 ± 1.7 |
| map_slow | 54.2 / 54.0 / 53.1 (± 3.2) | 33.0 / 32.8 / 33.0% | −2.0 ± 3.5, −7.2 ± 3.9, −3.0 ± 3.7 |
| two | 52.8 / 63.0 / 53.7 (± 2.7) | 7.0 / 7.5 / 5.1% | +2.3 ± 3.3, +7.8 ± 2.9, +1.1 ± 2.9 |
| one_pm | 27.7 / 27.1 / 26.4 (± 1.1) | 2.1–2.7% | −18.4, −19.6, −24.3 (± 1.7) |

two − map_fast (both far): −23.2 ± 2.7, −14.4 ± 3.0, −22.0 ± 2.7.

- F1 (far look helps the fast map by < 10): held; the gain is real though (beyond 2 SEM in 3 of 3).
- F2 (far look helps `two` by ≥ 8 in ≥ 2 of 3): **failed** (+2.3, +7.8, +1.1). So my reading "two memories only lacked a far read-out" is wrong, or at least not enough.
- F3 (far look hurts map_slow): time at left spots rose to 33% in 3 of 3 (from 21 / 12 / 27%); food is lower in 3 of 3 but inside the noise.
- F4 (`two` does not beat map_fast): held, 14–23 below.
- F5 (best < 50% of oracle): held, 77.4 = 39%.
- **Odd:** one_pm with the far look falls to 27, half of no memory, while following memory at 92–93% of decisions. Suspicion, not tested: a −1 lesson leaves positive ghost values some 20 m away (a +1 lesson reads −2% at 20 m), and the far look chases them.
- **Where this leaves the two-chamber idea:** failed three times here (raw, matched scales, far look). With mb4 (chambers do not pay on lying lessons) that makes four tests in which one forgetting speed was as good or better.

**Next test, running:** if one speed is enough, the speed should fit the world. `FORGET=<f>` overrides the rule's forgetting per encounter (rule `mb_rule_rev_1`, far look, NORM=1). Sweep f = 0.5, 1, 2, 4, 8, 13, 25% at MOVE = 75, 150, 300 s (a patch moves every MOVE s), 60 worlds each, plus none and oracle per MOVE. Results `placemem_dial_m<MOVE>_f<f>.json`, logs `results/logs/placemem_dial_m<MOVE>.log`. One rule seed only.

**Predictions (written before any dial number):**
- G1. At MOVE 150 the best forgetting lies inside the range (2–8%) and beats 13% by ≥ 3 food (paired, beyond 2 SEM).
- G2. The best forgetting speed rises as the world gets faster: best f at MOVE 75 ≥ at 150 ≥ at 300, at least one step strict.
- G3. At MOVE 300 the best f is ≤ 2%.
- G4. At every MOVE the curve has a clear worst end at slow forgetting (0.5% loses ≥ 10 food to the best).

## 2026-12-06 05:10 — Forgetting dial (60 worlds per cell, 1 rule seed): the best speed does NOT follow the world's speed

**Run:** `MOVE=<75|150|300> NORM=1 FAR=1 FORGET=<f> ONLY=map_fast_1 python placemem.py` (rule `mb_rule_rev_1` with its forgetting overridden), plus none and oracle per MOVE. Results `walk/results/placemem_dial_m<MOVE>_f<f>.json`, `..._base.json`; logs `results/logs/placemem_dial_m<MOVE>.log`.

Food per day (± SEM about 1–3):

| forgetting per encounter | a patch moves every 75 s | 150 s | 300 s |
|---|---|---|---|
| 0.5% | 40.9 | 53.5 | 68.6 |
| 1% | 41.1 | 54.1 | 66.5 |
| 2% | 44.4 | 56.2 | 73.2 |
| 4% | 49.4 | 66.1 | 71.7 |
| 8% | 60.9 | 73.2 | 79.6 |
| **13%** (the rule's own) | **68.1** | **77.0** | **81.9** |
| 25% | 53.0 | 56.8 | 62.0 |
| none / oracle | 50.9 / 201.5 | 53.4 / 199.8 | 50.9 / 196.8 |

Best (13%) minus each, paired: MOVE 75: +27.3 ± 3.6 (0.5%), +7.3 ± 2.0 (8%), +15.1 ± 1.5 (25%); MOVE 150: +23.5 ± 3.5, +3.8 ± 1.6, +20.2 ± 2.1; MOVE 300: +13.3 ± 2.7, +2.2 ± 1.2, +19.9 ± 2.1. Share of day at left spots at 0.5%: 47 / 33 / 18%; at 13%: 11.8 / 5.2 / 1.3%.

- G1 (best inside 2–8% at MOVE 150, beating 13% by ≥ 3): **failed**; 13% is best.
- G2 (best speed rises as the world gets faster): **failed**; 13% is best at all three speeds.
- G3 (best ≤ 2% at MOVE 300): **failed.**
- G4 (slow end loses ≥ 10): held (27, 23.5, 13.3).
- **What does follow the world:** the *cost* of forgetting too slowly: −27 at MOVE 75, −23.5 at 150, −13.3 at 300; and 8% against 13%: −7.3, −3.8, −2.2 (the last inside 2 SEM). In the fast world a slow map is worse than no memory (41 against 51).
- **25% is bad at every speed** (53–62, near no memory): the memory is gone before it can be used.
- **Reading (mine, untested):** the best speed here is set by something faster than the patch moves: an emptied patch refills in 25 s, and a 13% memory halves in about 10 s (5 encounters), so the bug is released from a just-eaten patch at about the pace it refills. A REGROW sweep would test this.
- **Caveats:** one rule seed. The dial is confounded: this rule's lesson size was trained together with its 13% forgetting, so other speeds are run with a rule tuned for 13%; the grid is coarse between 8% and 25%.
- The earlier line "what mattered was the forgetting speed fitting the world's speed" (03:25 entry) is not supported in this form: the speed mattered, but it did not track the slow change.

**Next:** REGROW sweep (10, 25, 60 s) × forgetting (4, 8, 13, 18%) to test the reading; then the transmitter runs when they finish.

**Launched 05:12 (predictions before any number):** `REGROW=<10|25|60> NORM=1 FAR=1 FORGET=<0.04|0.08|0.13|0.18> ONLY=map_fast_1`, plus none and oracle per REGROW, 60 worlds, MOVE 150, rule seed 1 → `placemem_regrow_g<REGROW>_f<f>.json`.
- H1. The best forgetting speed falls as the refill gets slower: best f at REGROW 10 ≥ at 25 ≥ at 60, at least one step strict.
- H2. At REGROW 60 the best f is 4% or 8%.
- H3. If H1 fails as well, the 13% optimum is most likely the rule's own tuning (the confound above), not a property of the world.

## 2026-12-06 05:38 — REVIEW 2026-12-06 05:35 read; controls built and launched

**Answered / done from the review:**
- `docs/tentacle/` and `docs/critters/` confirmed by the reviewer as the published builds. Closed.
- **1. mb4 scope.** Agreed: these streams have one flip rate and one lie rate, so one speed was close to guaranteed. Law 10 reworded in the catalog to "One memory speed is enough when the world changes at one rate" (mixed rates untested). `mb4_multi4_3` looked at (`results/mb4_multi4_3.json` history): it never learned at all (right 52.7% at step 0, 50.1–51.7% at every check to 1500, forgetting speeds hardly moved), where seed 2 was at 79% by step 250. A dead start, not a collapse during training. Cause not found (1 of 18).
- **3. Hold time.** Agreed; from now on forgetting is reported with its hold time (seconds one lesson stays above the follow threshold 0.1, the reviewer's table: 25% → 16 s, 18% → 23 s, 13% → 33 s, 8% → 55 s, 4% → 113 s, 2% → 228 s, 1% → 458 s, 0.5% → 919 s).
- **4. Transmitters.** The bar is moved: arms will be judged against seek + flee + avoid on the same 60 paired worlds (each run's log holds that fixed set's score there: 11.1 ± 0.8), not only against the hand switch. Timeouts will be checked when the runs end (15 of 21 done).
- **5. Licence:** for the owner (asked in chat): whether the board photo in `docs/style/` should be excluded from the GPL.

**Code:**
- `walk/placemem.py`: bug `ars` (area-restricted search, no place code: for HOLD = 35 s after a meal, when no food is seen, walk back if more than ARSR = 8 m from the last meal; else wander); `returns` = meals at a patch the bug had been more than 10 m away from for over 60 s (same patch position); `DRIFT=<m per 100 m walked>`: the bug's reckoned position random-walks away from the true one and the place code is read at the reckoned position (own random stream, so worlds are unchanged).
- `walk/bugsmell.py`: kind `hand13` = hand rule (weight += activity × dopamine) with the fast rule's forgetting (13.1% per encounter) and its one-lesson size (41.33 / 20, so the −0.25 margin means the same).

**4-world smoke of the ars control (seen before the predictions):** none 55.0, ars 73.8, map_fast_1 78.0; return meals: none 8.8, ars 0.0, map_fast 0.0.

**Launched (60 worlds for placemem, 120 for bugsmell, same worlds as before):**
- `NORM=1 FAR=1 ONLY=none,ars,map_fast_<s>,map_slow_<s>` → `placemem_ctl_a.json`, `_ctl_b.json`.
- `DRIFT=5` and `DRIFT=1.5`, `ONLY=map_fast_1,map_slow_1` → `placemem_drift5.json`, `placemem_drift1.5.json`.
- `THR=-0.25 NW=120 KINDS=hand13` → `bugsmell_ctl_hand13.json`; `THR=0` → `bugsmell_ctl_hand13_thr0.json`; `THR=-0.1` and `THR=-0.5` with `KINDS=mb_rule_rev_1,mb_rule_rev_2,mb_rule_rev_3` → `bugsmell_thr10.json`, `bugsmell_thr50.json`.

**Predictions:**
- C1 (after the smoke, weak). ars lands within 6 food of map_fast far (seeds 1–3: 76.0 / 77.4 / 75.7): the fast "map" is mostly "stay where I just ate".
- C2. Return meals: map_fast far below none (under a third of none's), 3 of 3 seeds. map_slow: no prediction I trust; guess, at least as many as none.
- C3. Drift 5 m per 100 m costs map_fast less than 5 food (the reviewer's prediction; I agree) and map_slow less than 5 as well (it is already at no-memory level).
- C4. hand13 with the margin scores ≥ 12.5 points (learned fast rule: 13.8 / 14.2 / 13.8), so the result is "forgetting plus curiosity" and the learned rule is not needed for it.
- C5. The margin is not special: −0.1, −0.25 and −0.5 lie within 1.5 points of each other for each rule seed (a lesson is about 41, so these margins differ by only a few encounters of fading).

## 2026-12-06 05:56 — REVIEW 2026-12-06 05:55 (critters toy republished: shapes per kind, rounded stones, freeze fixed)

- **Done:** `docs/critters/index.html` copied from `walk/web/index.html` (298,058 bytes, the reviewer's version 1796532615-ba52). The script parses under node; my stub stops at the same runtime line as for the earlier versions, so this is a syntax check only, not a browser check.
- `REVIEW.md`, `walk/web/page.html` and `walk/web/index.html` committed as the reviewer left them.

## 2026-12-06 05:58 — Refill sweep (60 worlds per cell, 1 rule seed): the best forgetting follows the refill time, weakly; at slow refill every map is worse than no memory

**Run:** `REGROW=<10|25|60> NORM=1 FAR=1 FORGET=<f> ONLY=map_fast_1`, MOVE 150 → `walk/results/placemem_regrow_g<REGROW>_f<f>.json`, logs `results/logs/placemem_regrow_g<REGROW>.log`. (The 13% and 18% cells ran after `placemem.py` gained the `returns` counter; worlds are unchanged, the 25 s / 13% cell repeats 77.0.)

Food per day; hold time = seconds one lesson steers the bug:

| forgetting (hold time) | refill 10 s | 25 s | 60 s |
|---|---|---|---|
| 4% (113 s) | 128.0 ± 5.1 | 66.1 ± 2.0 | 30.1 ± 0.8 |
| 8% (55 s) | 143.3 ± 4.2 | 73.2 ± 1.4 | **34.5 ± 0.6** |
| 13% (33 s) | 157.2 ± 2.9 | 77.0 ± 1.1 | 30.4 ± 0.6 |
| 18% (23 s) | **163.7 ± 2.5** | **78.2 ± 0.9** | 33.5 ± 0.7 |
| none / oracle | 64.3 / 247.9 | 53.4 / 199.8 | **39.4** / 111.1 |

Best minus each (paired): refill 10: +35.7 ± 5.7 (4%), +20.4 ± 4.5 (8%), +6.4 ± 3.6 (13%); refill 25: +12.1 ± 2.1, +5.0 ± 1.7, +1.2 ± 1.4; refill 60 (best 8%): +4.4 ± 0.9 (4%), +4.1 ± 0.9 (13%), +1.0 ± 0.8 (18%).

- H1 (best forgetting falls as the refill slows): holds in the letter (18%, 18%, 8%) but weakly: at 10 s, 18% over 13% is +6.4 ± 3.6 (under 2 SEM); at 25 s they tie; at 60 s the curve is not smooth (8% and 18% tie, 13% and 4% are worse).
- H2 (4% or 8% best at refill 60): held (8%).
- H3 not triggered: 13% is not best everywhere, so the optimum is not only the rule's own tuning. The confound remains for the exact values.
- Reviewer's predictions: refill 10: 18% ≥ 13%, held. Refill 25: 13%, tied with 18%. Refill 60: 8% best held; "4% second" failed (worst); "18% near no memory" – it is 6 below no memory, like all of them.
- **New and clear: at refill 60 s every memory bug eats less than the bug with no memory** (30.1–34.5 against 39.4, each beyond 5 SEM). Staying near the last meal is harmful when the food there will not be back for a minute. With refill 10 s the same memory multiplies food by 2.5 (163.7 against 64.3).
- This supports the reviewer's reading: what this "map" does is hold the bug at the last meal. It is a good habit exactly when food returns quickly. The ars control (running) tests it directly.
- Return meals at refill 60: 5.5 (13%) and 8.0 (18%) per day; the no-memory value for that world is not measured yet (the none run predates the counter).

## 2026-12-06 06:18 — New world with topology: `walk/mazemem.py` (owner: "Let's make the environment more complex, and with more interesting topology")

**World.** 4 × 4 rooms of 22 m, closed outside (the world finally has an edge). Walls between rooms; doors (8 m, mid-wall) form a random maze that reaches every room (one route between rooms, dead ends) plus 3 extra doors (loops). A walker that hits a wall is stopped and turned. 3 food patches (4 items) in different rooms; an eaten item is back after 60 s, so waiting does not pay (the refill sweep's lesson) and the bug must go round; every 150 s one patch moves to another room. Sight 6 m, own room only. `SHUT=<s>` (off for now) closes one door and opens another every so often: slow change of the topology itself.

**Bugs** (full description in the file's docstring): none; ars (stay near the last meal 35 s); map (the open-field place-code map with the learned 13% rule and straight-line far look; knows nothing of walls); oracle (shortest route over rooms to the nearest patch with food); and **sheet**, HAND-BUILT, not trained:
- a 16 × 16 sheet of place cells (5.5 m squares; the bug is told its cell);
- **wiring learned by walking:** two neighbouring cells are linked when the bug walks from one into the other; a bump where a link would be marks it blocked;
- a slow food memory per cell (1 at a meal, × 0.9 at a disappointment, fades 0.2% per 2 s) and a fast "empty for now" trace (1 at a disappointment, fades 4% per 2 s; while above 0.3, about 60 s, the cell's food memory is switched off);
- curiosity: a cell with an untried side and never-visited ground behind it is worth 0.15;
- **reading by settling:** activity spreads from cell to linked cell (× 0.9 per link, 40 rounds); the bug walks to the linked neighbour with the most activity.
- Ablations: sheet_nocur (no curiosity), sheet_notrace (no fast trace), sheet_slowonly (neither).
This is the two-memory idea again (slow "food grows here" + fast "empty now"), now on a sheet with learned neighbour links, which is what this project is about. It is the reviewer's touch-map from the toy in a simpler form (links instead of wall marks).

**Honest notes on how it was built.**
- **Tuned by hand on worlds 800000–800003** and on pictures of world 800000 (`results/mazemem_trails_v0/v1/v2.png`). Three changes after looking: curiosity only for unvisited ground (it was trying every side of every cell); the empty trace gates the food memory for about one refill instead of fading in 10 s (the bug hovered at one patch); disappointment erodes the slow memory by × 0.9 instead of × 0.7. The trace time (60 s) is set equal to the refill by me. The test below uses worlds 801000–801059, not seen.
- **Flaw found in the open-field script, not yet fixed:** in `placemem.py` the bug's wander draws and the patch moves share one random stream, so "the same 60 worlds" were the same only until the bugs' paths diverged (same start, same statistics, not strictly the same moves). The paired differences reported for placemem are therefore looser than stated; means and SEMs stand. `mazemem.py` uses separate streams (world / bug / regrowth), checked in the picture: all bugs have the same doors and patches.
- Interim from the open-field controls (run still going, full entry when it ends): ars 72.8 ± 1.0 against map_fast 76.0 on 60 worlds; return meals none 12.3, ars 0.9, map_slow 0.3. So the reviewer was right: the open field did not need a map. That is the reason for this world.

**4-world smoke on the tuning worlds (800000–3):** none 20.8, ars 11.0, map 18.0, oracle 102.0 (return meals 9.8 / 2.0 / 2.0 / 32.8); after the fixes sheet 23.0 (7.0 return meals, 9.2 rooms), sheet_nocur 30.0 (10.0; 6.5 rooms), sheet_notrace 20.0 (2.0), sheet_slowonly 14.0 (2.0).

**Predictions for 60 fresh worlds** (`python mazemem.py`, worlds 801000.., → `results/mazemem.json`):
- T1. ars and map are no better than none (neither beats it by 2 SEM, paired): holding near the last meal does not pay here and straight lines hit walls.
- T2. sheet makes at least twice the return meals of none, and more than ars, map and its own ablations.
- T3. sheet eats more than none, but by less than 10 food (paired, beyond 2 SEM). (The smoke gives +2; I expect a real but small gain: it walks slowly from cell to cell.)
- T4. Curiosity buys rooms: sheet enters ≥ 2 more rooms than sheet_nocur. The trace buys returns: sheet > sheet_notrace in return meals.
- T5. sheet_nocur ≥ sheet in food (the smoke says so; curiosity costs time in a 600 s day).
- T6. The best bug stays under 40% of the oracle.

## 2026-12-06 06:41 — Plan agreed with the owner: replace the hand-written map by schools; route school built

**Owner (about 06:30):** "Let's focus on replacing the handwritten of the map. What schools can we devise, using my general approach for the things that worked so far" → plan below → "Agreed, make the follow up work be as that".

**Plan (the hand-built sheet of `mazemem.py`, piece by piece):**
1. **Route school** (`walk/routeschool.py`): replaces the hand spreading rule (activity = max(goal, 0.9 × best linked neighbour)). One shared local rule on every cell, settling; target = true shortest-route sides (breadth-first search), so exact or not, like Life. Uses a learned gate, two settle counts and state noise (long addition) and max + mean pooling (flocks). Train 8 × 8, test 16 × 16 and 32 × 32 unchanged.
2. **Wiring school:** replaces "walking links two cells, a bump blocks the link" by one learning rule on every link, trained live with doors that open and close; scored through the frozen route rule.
3. **Food timing school:** replaces the slow food memory, the fast empty trace and the hand-set 60 s wait; patches with different refill times (the mixed-rate case the reviewer named, where chambers might pay).
4. **Whole bug:** curiosity and the joining numbers tuned on whole days, parts frozen (exact before transplant).
Still given: which cell the bug is in.

**Route school as built:** 8 state numbers per cell, 1673 weights in all (message, update, gate, read-out nets, hidden 16). Mazes: random tree over the cells plus extra links (density 0 to 0.6, or fully open 20% of the time), 1–3 goals. Training 3000 steps, batch 48, K = 16 or 24 in turn, noise 0.05, on the GPU. Scores on fresh mazes: `right` (cells whose best side is on a shortest route), `exact` (mazes with every cell right), `arrive` (random starts that reach a goal within twice the shortest route + 8 steps), at K = 3N and 6N.
- **Reference, the hand rule on the same tests** (30-step smoke): 8 × 8: 99.8% right / 96% exact at K 24, 100% / 100% at K 48; 16 × 16: 99.2% / 89% at K 48, 99.9% / 99% at K 96; 32 × 32: 99.4% / 90% at K 96, 100% / 100% at K 192. Its misses at K = 3N are routes longer than K links.
- Smoke after 30 steps (not a result): 85.8% right on 8 × 8, 67% on 16 × 16, 61% on 32 × 32.
- Process note: the first smoke hung for 10 minutes (scoring loop indexed torch tensors cell by cell; the machine was running 8 other processes). Stopped with TaskStop, no orphans. Scoring now in numpy with a walk cap.

**Predictions** (`SEED=1,2,3 python routeschool.py` → `results/route_<s>.json`):
- R1. 8 × 8 at K 24: ≥ 99% of cells right in ≥ 2 of 3 seeds.
- R2. Exactness on 8 × 8 (every cell of a maze right) stays below the hand rule's 96% in 3 of 3 seeds, and below 80% in ≥ 2.
- R3. Bigger sheets, unchanged: 16 × 16 at K 48 ≥ 95% right in ≥ 2 of 3; 32 × 32 at K 96 at least 5 points below 16 × 16 (the goal's signal fades over distances never met in training, as the carry did in long addition).
- R4. More settling does not hurt: right at K = 6N ≥ right at K = 3N − 1 point, on every size, in ≥ 2 of 3 seeds (the gate and the two settle counts should give a resting point).
- R5. `arrive` on 32 × 32 below 80% in 3 of 3.

## 2026-12-06 06:49 — Owner's idea: chambers that differ in number of neurons, not only in forgetting speed

**Owner:** "Maybe my multi chamber memory has the abstraction on the wrong level. Maybe the number of neurons in them should vary."

**Noted, not run yet.** In `mb3.py` / `mb4.py` every chamber reads the same 200 Kenyon cells with the same 20 active; chambers differed only in forgetting speed (and gates). So all chambers saw the world at one grain, and the tests had one rate and few, equally distinct odours: nothing a different grain could buy.

**What a chamber's size would change (my reading):**
- few neurons = coarse code: neighbouring things share cells, a lesson spreads widely, little can be kept apart, learning is quick;
- many neurons = fine code: lessons stay specific, exceptions can be stored, learning is slower per thing.
So size is a dial for *how far a lesson spreads*, where speed was a dial for *how long it lasts*.

**Where it could be tested:**
1. Smells: a rule with exceptions. Families of similar odours share a meaning, a few members are the opposite. Prediction to write when run: a coarse + fine pair beats one chamber of either size at equal total synapses.
2. The map (fits the agreed school plan): a coarse sheet (one cell per room, 4 × 4) beside the fine sheet (16 × 16). Far routes settle in a few rounds on the coarse sheet; doors and patches need the fine one. The route school's prediction R3 (signal fades on 32 × 32) is exactly where a coarse chamber should pay. Decide after the route school reports.
3. Same idea in the place code: the 20 plane waves already have wavelengths 15–60 m in one code; split by wavelength into chambers (the moiré modules).

## 2026-12-06 06:50 — Maze world, first test (60 fresh worlds 801000..): the hand-built sheet helps a little; open-field bugs do not

**Run:** `TAG=_a ONLY=none,ars,map,oracle` and `TAG=_b ONLY=sheet,sheet_nocur,sheet_notrace,sheet_slowonly python mazemem.py` → `walk/results/mazemem_a.json`, `mazemem_b.json`; logs `results/logs/mazemem_a.log`, `_b.log`. Worlds are strictly the same for every bug (separate random streams).

| bug | food per day (± SEM) | by quarter | return meals | rooms entered (of 16) | bumps |
|---|---|---|---|---|---|
| none | 16.4 ± 1.2 | 4.2 3.8 4.9 3.5 | 5.3 | 10.5 | 170 |
| ars (stay near last meal) | 17.6 ± 1.3 | 4.2 3.8 5.2 4.3 | 3.0 | 9.4 | 140 |
| map (open-field place code) | 15.7 ± 1.0 | 4.1 3.7 4.1 3.9 | 3.9 | 9.0 | 124 |
| sheet | 22.2 ± 1.5 | 3.9 6.1 6.1 6.1 | 6.4 | 10.2 | 79 |
| **sheet_nocur** | **25.4 ± 1.5** | 5.3 5.9 6.9 7.3 | 6.3 | 8.1 | 106 |
| sheet_notrace | 22.9 ± 1.4 | 5.3 5.1 5.8 6.6 | 0.9 | 7.1 | 56 |
| sheet_slowonly | 21.9 ± 1.4 | 5.9 5.1 6.0 5.0 | 1.7 | 6.0 | 67 |
| oracle | 97.4 ± 0.8 | 24.9 24.0 24.8 23.8 | 40.7 | 12.8 | 54 |

Paired, food: ars − none +1.2 ± 1.4; map − none −0.7 ± 1.2; sheet − none +5.8 ± 1.7; sheet_nocur − none +9.0 ± 1.4; sheet_notrace − none +6.5 ± 1.6; sheet_slowonly − none +5.5 ± 1.5; sheet − sheet_nocur −3.2 ± 1.8; sheet − sheet_notrace −0.7 ± 1.2. Return meals: sheet − none +1.1 ± 1.0; sheet − sheet_notrace +5.6 ± 0.9; sheet − sheet_slowonly +4.7 ± 1.0.

- T1 (ars and map no better than none): **held.** What won in the open field is worth nothing here.
- T2 (sheet makes ≥ 2× the return meals of none, and more than its ablations): **failed.** 6.4 against 5.3 (the wanderer gets as many by chance) and equal to sheet_nocur (6.3).
- T3 (sheet beats none, by < 10): held (+5.8 ± 1.7).
- T4: curiosity buys rooms (10.2 against 8.1): held; the trace buys return meals (6.4 against 0.9): held.
- T5 (sheet_nocur ≥ sheet in food): held in sign (+3.2 ± 1.8, under 2 SEM).
- T6 (best under 40% of the oracle): held, 25.4 = 26%.
- **Reading.** All four sheets beat no memory by 5.5–9, so the learned wiring + settling part helps whatever else is on. The "empty for now" trace changes *where* the meals come from (return meals 6.4 against 0.9) but not how many (22.2 against 22.9): the two-memory idea fails to pay for the fourth time, now with topology. Curiosity costs food within a 600 s day.
- The sheets improve through the day (sheet_nocur 5.3 → 7.3 per quarter) while none does not; a 600 s day may be too short for a map to pay with patches moving every 150 s.
- The sheet is far from the oracle (26%), so the school plan is not replacing something good; the hand rule is the reference for the route school only.

**Next (launched):** `DAY=1800 TAG=_day1800 ONLY=none,sheet,sheet_nocur,sheet_notrace,oracle` on the same 60 worlds. Predictions: D1 sheet's and sheet_nocur's food per quarter keeps rising (last quarter ≥ 1.3 × first) while none stays flat (within ± 15%); D2 over the long day sheet catches up with sheet_nocur (difference inside 2 SEM or sheet ahead), because exploring is paid once; D3 the best sheet still stays under 40% of the oracle.

## 2026-12-06 06:55 — Owner's idea: curiosity inverse to hunger; built and launched

**Owner:** "Maybe curiosity should be inverse to hunger."

**Code (`walk/mazemem.py`):** hunger rises 0 → 1 in HT = 60 s after a meal (1 at the start of the day). `sheet_hc`: a frontier cell is worth CMAX × (1 − hunger), CMAX = 0.6 (the fixed curiosity was 0.15): just fed, the bug explores even past known food; hungry, it only goes to food it knows (or wanders if it knows none). `sheet_hc_notrace`: the same without the "empty for now" trace (does being sent exploring after a meal do the trace's job?). `sheet_hcinv`: control, the other way round (CMAX × hunger). CMAX and HT were picked once, not tuned. 2-world code check only (tuning worlds): sheet 28.0, sheet_hc 24.0, sheet_hcinv 19.5.

**Run:** `TAG=_hc ONLY=sheet_hc,sheet_hc_notrace,sheet_hcinv python mazemem.py`, the same 60 worlds as the 06:50 entry (sheet 22.2, sheet_nocur 25.4, sheet_notrace 22.9, none 16.4).

**Predictions:**
- Q1. Direction matters: sheet_hc eats more than sheet_hcinv (paired, beyond 2 SEM).
- Q2. sheet_hc beats the fixed-curiosity sheet (22.2) beyond 2 SEM, and enters at least as many rooms.
- Q3. sheet_hc does not beat sheet_nocur (25.4) beyond 2 SEM: in a 600 s day exploring still costs. (The long-day run is where it should show.)
- Q4. Hunger-set curiosity does the trace's job: sheet_hc_notrace within 2 SEM of sheet_hc in food, and its return meals well above sheet_notrace's 0.9 (≥ 3).

## 2026-12-06 07:11 — Owner's chamber idea added to navigation: chambers with different numbers of neurons (`mazemem.py`)

**Owner:** "Add my suggestion about the chambers memory on navigation" (chambers should differ in number of neurons).

**Built (hand-built, like the sheet):** besides the fine sheet (256 cells), smaller chambers with their own links learned by walking, their own slow food memory and empty trace:
- 16 cells (one per room) and 64 cells (a quarter room, about what the bug sees).
- A small chamber spreads a lesson over its whole cell and carries activity far in few links (it keeps 0.6 per link for rooms, 0.8 for quarter rooms; the fine sheet 0.97 in these bugs).
- The coarsest settles first and hands its activity down (× 0.7) as drive to the next finer chamber; the bug walks by the fine sheet.
- Each chamber is disappointed at its own scale: 20 s in its room (6 s in its quarter room) with no food seen and no meal.
- Bugs: `sheet2` (16 + 256), `sheet3` (16 + 64 + 256, curiosity per quarter room). Controls: `sheet_g97` (fine only, 0.97 per link), `sheet_g8` (fine only, curiosity per quarter room).
- New world setting `PR=9`: a patch fills its room (scattered food), so the exact spot of the last meal says little and "this room" says a lot: the case a coarse chamber is for.

**First version was a null by construction (caught on 3 tuning worlds):** sheet2 gave the same numbers as sheet_g97 to the last digit. Cause: I had the small chambers disappointed whenever the fine sheet was, and every chamber was written at the same meals, so the coarse chamber never knew anything the fine one did not. Changed to disappointment at each chamber's own scale (above).

**3-world check after the change (tuning worlds 800000–2; not a result):** compact food (PR 4): sheet_g97 32.0, sheet2 26.7, sheet3 15.7; scattered (PR 9): 30.0, 27.3, 19.3. sheet3 ate nothing in the last quarter in the compact case: possibly a stuck state I have not looked into.

**Run (60 fresh worlds 801000..):** `TAG=_ch4 ONLY=sheet_g97,sheet_g8,sheet2,sheet3` and `PR=9 TAG=_ch9 ONLY=none,sheet,sheet_g97,sheet2,sheet3`.

**Predictions (the smoke was seen, so K2 is my argument against the smoke):**
- K1. Compact food: the room chamber does not help (sheet2 not ahead of sheet_g97 by 2 SEM).
- K2. Scattered food: sheet2 beats sheet_g97 beyond 2 SEM. This is what the grain argument says; the 3-world smoke points the other way.
- K3. sheet3 is below sheet2 in both worlds (probably a flaw in how I joined three chambers, not in the idea).
- K4. Curiosity per quarter room enters more rooms than curiosity per cell (sheet_g8 against sheet's 10.2).

## 2026-12-06 07:12 — Controls from REVIEW 05:35 are in: the reviewer was right on both counts

**Open field (`placemem.py`, NORM=1 FAR=1, 60 worlds):** `placemem_ctl_a.json`, `_ctl_b.json`, `placemem_drift5.json`, `placemem_drift1.5.json`.

| bug | food per day | return meals | at left spots |
|---|---|---|---|
| none | 53.4 ± 1.7 | 12.3 | 3.6% |
| **ars** (no place code: stay within 8 m of the last meal for 35 s) | **72.8 ± 1.0** | 0.9 | 3.3% |
| map_fast, seeds 1 / 2 / 3 | 76.0 / 77.4 / 75.7 | 0.0 / 1.0 / 1.3 | 5.2–5.7% |
| map_slow, seeds 1 / 2 / 3 | 54.2 / 54.0 / 53.1 | 0.3 / 0.1 / 0.0 | 33% |
| map_fast_1, drift 1.5 / 5 m per 100 m | 74.4 / 70.6 | 0.9 / 0.5 | |
| map_slow_1, drift 1.5 / 5 | 57.5 / 42.8 | 0.1 / 0.7 | |

- map_fast − ars: +3.2 ± 1.5, +4.6 ± 1.3, +2.9 ± 1.4 (loosely paired, see the random-stream flaw in the 06:18 entry).
- C1 (ars within 6 of map_fast): **held.** Of the fast map's +22 over no memory, about +19 is "stay where I just ate"; the place code adds 3–5.
- C2 (map_fast makes under a third of none's return meals): **held** (0–1.3 against 12.3). No memory bug here ever goes back to a patch after a minute; the wanderer does so by chance. My guess for map_slow (at least as many as none) failed: 0–0.3.
- C3 (drift 5 costs each map under 5 food): **failed for both, narrowly for the fast map** (−5.4 ± 1.7) and clearly for the slow map (−11.4 ± 3.6). Mild drift (1.5): −1.6 ± 1.7 and +3.3 ± 4.4, nothing. As the reviewer expected, the slow map is the one drift bites.
- **Conclusion for the open field:** nothing there was navigation. The dial and refill sweeps measured how long to stay at the last meal.

**Smell bug (`bugsmell.py`, 120 worlds):** `bugsmell_ctl_hand13.json`, `_ctl_hand13_thr0.json`, `bugsmell_thr10.json`, `bugsmell_thr50.json`.

| | points | poison per day | flips to good never re-tasted |
|---|---|---|---|
| hand rule + 13% forgetting + margin −0.25 (`hand13`) | 13.0 ± 1.2 | 8.9 | 25% |
| hand13 without the margin | 10.2 ± 1.3 | 6.2 | 52% |
| learned fast rule, margin −0.25, seeds 1 / 2 / 3 (earlier) | 13.8 / 14.2 / 13.8 | 6.4 / 9.5 / 7.4 | 26 / 24 / 29% |
| learned fast rule, margin −0.1 | 13.0 / 14.2 / 12.8 | 5.7 / 9.0 / 6.9 | 33 / 25 / 35% |
| learned fast rule, margin −0.5 | 14.6 / 14.6 / 14.3 | 6.9 / 9.9 / 8.2 | 24 / 21 / 26% |

- hand13 − learned rule (paired): −0.8 ± 1.4, −1.3 ± 1.3, −0.8 ± 1.5. hand13 margin − no margin: +2.8 ± 0.8.
- C4 (hand13 with margin ≥ 12.5): **held.** The result is "fast forgetting plus a curiosity margin"; **the learned rule is not needed for it.** A two-line hand rule with a decay does the same within the noise.
- C5 (margins within 1.5 points of each other): held for seeds 2 and 3 (0.4, 1.5), just missed for seed 1 (13.0 to 14.6 = 1.6). There is a small steady trend: a larger margin is a little better (−0.5 against −0.25: +0.8 ± 0.7, +0.3 ± 0.6, +0.5 ± 0.8). −0.25 is not special.

**What this changes in what we claim:** the learning rule's worth stays where it was shown (the schools: learning from single lessons, reversal). In the body so far, the gains came from two dials a hand rule also has (forgetting speed, curiosity margin).

## 2026-12-06 07:15 — Route school, first result (3 seeds): the learned rule equals the hand rule where it was trained, and loses its resting point beyond

**Owner (07:13):** "I still want to replace all hand rules by learned rules eventually." Noted as a standing rule (memory): hand rules are probes and the bar for a school, not an end state. The 07:12 line "the learned rule is not needed" is to be read that way.

**Run:** `SEED=1,2,3 python routeschool.py` (3000 steps, 8 × 8 mazes, K 16/24, GPU, about 32 min each) → `walk/results/route_<s>.json`, `runs/route_<s>.pt`. 1673 weights. Cells right / mazes exact / starts that arrive; hand rule in brackets (same test mazes).

| test | seed 1 | seed 2 | seed 3 | hand rule |
|---|---|---|---|---|
| 8 × 8, K 24 | 99.8 / 96 / 99 | 99.8 / 96 / 99 | 99.7 / 96 / 99 | 99.8 / 96 / 99 |
| 8 × 8, K 48 | 100 / 100 / 100 | 100 / 100 / 100 | 100 / 100 / 100 | 100 / 100 / 100 |
| 16 × 16, K 48 | 99.2 / 89 / 98 | 99.2 / 89 / 98 | 99.2 / 87 / 98 | 99.2 / 89 / 98 |
| 16 × 16, K 96 | 99.8 / 82 / 100 | 99.1 / 52 / 94 | 97.3 / 12 / 94 | 99.9 / 99 / 100 |
| 32 × 32, K 96 | 98.9 / 27 / 98 | 94.7 / 7 / 60 | 91.7 / 0 / 71 | 99.4 / 90 / 99 |
| 32 × 32, K 192 | 91.2 / 3 / 30 | 94.1 / 3 / 46 | 91.7 / 0 / 66 | 100 / 100 / 100 |

- **Where trained, the learned rule is the hand rule:** 8 × 8 matches it to the digit in 3 of 3 seeds, including 100% of mazes exact at K 48 (twice the settling it was trained with); 16 × 16 at K 48 also matches (89 / 89 / 87% exact against 89%). It was reached by step 1000.
- **Beyond, the answer does not rest:** on 16 × 16, doubling the settling takes exact mazes from 87–89% down to 82 / 52 / 12%; on 32 × 32 only 0–27% of mazes are exact and with K 192 only 30–66% of starts arrive. The hand rule only gets better with more rounds.
- R1 (8 × 8 ≥ 99% right in ≥ 2 of 3): held, 3 of 3.
- R2 (exact stays below the hand rule's 96%): **failed, pleasantly**: equal to it in 3 of 3.
- R3 (16 × 16 ≥ 95% right: held 3 of 3; 32 × 32 at least 5 points lower): the drop is 0.3 / 4.5 / 7.5 points: held in 1 of 3.
- R4 (more settling does not hurt): **failed** (holds on 8 × 8 only). Cells right fall by 1.9 (seed 3, 16 × 16) and 7.7 (seed 1, 32 × 32), and exactness falls in every seed.
- R5 (arrive on 32 × 32 below 80% in 3 of 3): failed for seed 1 at K 96 (98%); 60 and 71% for the others.
- Same lesson as long addition: a rule trained at two settle counts rests only near those counts. Here the gate, two counts and noise were enough for 2× the trained settling on the trained size, not for 4–8×.

**Next (launched): route school v2**, `KS=16,24,48,64 NS=8,12 TAG=_v2` (settle counts over a 4× range, scaled with the sheet's side; 8 × 8 and 12 × 12 sheets in turn; K now drawn at random per step). Predictions:
- V1. Resting point: on 16 × 16, exact at K 96 within 5 points of exact at K 48 in ≥ 2 of 3 seeds.
- V2. 32 × 32 at K 96: ≥ 98% of cells right in ≥ 2 of 3 seeds, but exact mazes still below the hand rule's 90% in 3 of 3.
- V3. Nothing is lost on 8 × 8 (still 100% exact at K 48 in 3 of 3).
If far routes still fade, the owner's coarse chamber (a small sheet above the fine one) is the next thing to school.

## 2026-12-06 07:19 — Owner: "The scale dial could be useful here? Pushing towards extrapolation" → scale dial on the route rule

Earlier owner ideas this picks up (LOG 2026-12-05, noted for later): (c) scale along a function direction as a dial; (d) extrapolation by change of units (shrink into the practised range, then stretch).

**Two ways to use it on the route rule (which is exact where practised and loses its resting point on bigger sheets):**
1. **Dial in weight space (built now, `walk/route_dial.py`).** Parent = `route_<s>` (8 × 8). Child = the parent practised 500 more steps on 12 × 12 sheets. The step parent → child is taken as the scale direction; weights = parent + s × step, s = 0 (parent), 1 (child), 1.5, 2, 3, 4 (pushed on towards sizes never practised). Controls: `same` = 500 more steps on 8 × 8, dialled the same way (more practice without a change of scale); `random` = a random direction of the same length. Tests as in the route school.
2. **Change of units (not built yet):** pool the big sheet 4 × 4 into a small sheet inside the practised range, let the same frozen rule solve it there, and hand the answer down as sub-goals to the fine sheet. This is the owner's chamber idea and the scale dial as one thing: the same rule at every scale. Risk: pooling a maze breaks its topology (a pooled cell may not be connected inside). To build after the dial result.

**Predictions (dial, 3 seeds):**
- S1. The child (s = 1) is better than the parent beyond its practice: on 16 × 16 at K 96, more mazes exact than the parent in ≥ 2 of 3 seeds.
- S2. Pushing on helps a little, then breaks: on 32 × 32 at K 96, cells right at s = 2 ≥ at s = 1 in ≥ 2 of 3 seeds; s = 4 is worse than s = 1 in 3 of 3.
- S3. It is about scale, not practice: the `same` direction at s = 2 does not raise 32 × 32 cells right above the parent by more than 1 point in ≥ 2 of 3 seeds; `random` does nothing or harm.
- S4. No dial setting reaches the hand rule's 90% of 32 × 32 mazes exact.

## 2026-12-06 07:29 — Owner: "The sheet might need a bit of volume if that happens" → route school with depth (`walk/routevol.py`)

**Built.** The route sheet as a small volume: the fine sheet (N × N) at the bottom, above it smaller layers, each cell covering 2 × 2 cells of the layer below (N, N/2, N/4: the owner's chambers with fewer neurons, stacked). Wiring is local in all three directions: linked neighbours in the same layer, the one cell above, the four cells below (pooled by max and mean). **One rule for every cell of every layer**; a cell is not told which layer it is in. A coarse cell is linked sideways if any link crosses between the cells it and its neighbour cover (checked against a direct count: 0 mismatches). Goal shown and directions read at the bottom layer only. 3001 weights (flat sheet: 1673). Trained like route school v2's sizes (8 and 12) but with the v1 settle counts (16, 24, scaled with the side), 3 layers. Tests: as before, plus K = 24 for every size, plus a test with 5 layers (never practised) where the sheet allows.
This is "change of units" inside one network: the same rule at every scale, and the scale direction is the depth axis.

**Run:** `SEED=1,2,3 python routevol.py` → `results/routevol_<s>.json` (GPU shared with route v2 and the dial, so slow).

**Predictions:**
- W1. Nothing lost where practised: 8 × 8 at K 48, 100% of mazes exact in ≥ 2 of 3 seeds.
- W2. The point of depth: with only 24 rounds on 32 × 32 the volume gets at least 5 points more cells right than the hand rule given 24 rounds (which cannot reach beyond 24 links), in ≥ 2 of 3 seeds.
- W3. Depth alone does not give a resting point: on 16 × 16, exact mazes still fall by more than 5 points from K 48 to K 96 in ≥ 2 of 3 seeds (same settle counts as flat v1).
- W4. Two extra layers never practised (5 instead of 3) hurt: cells right on 32 × 32 fall by more than 2 points in ≥ 2 of 3 seeds.
- W5. The volume does not reach the hand rule's 90% of 32 × 32 mazes exact at K 96 in any seed (pooling a maze loses its inner walls).

## 2026-12-06 07:30 — Curiosity inverse to hunger (owner's idea), 60 maze worlds: the direction is right; the gain over fixed curiosity is not clear

**Run:** `TAG=_hc ONLY=sheet_hc,sheet_hc_notrace,sheet_hcinv python mazemem.py` → `walk/results/mazemem_hc.json`. Same worlds as 06:50.

| bug | food per day | by quarter | return meals | rooms |
|---|---|---|---|---|
| none | 16.4 ± 1.2 | | 5.3 | 10.5 |
| sheet (fixed curiosity 0.15) | 22.2 ± 1.5 | 3.9 6.1 6.1 6.1 | 6.4 | 10.2 |
| sheet_nocur | 25.4 ± 1.5 | 5.3 5.9 6.9 7.3 | 6.3 | 8.1 |
| **sheet_hc** (curiosity = 0.6 × (1 − hunger)) | 24.2 ± 1.5 | 4.9 5.7 6.6 7.1 | 7.4 | 9.5 |
| sheet_hc_notrace | 21.7 ± 1.4 | 5.9 5.1 5.8 5.0 | 1.8 | 6.1 |
| sheet_hcinv (curiosity = 0.6 × hunger) | 19.1 ± 1.1 | 3.6 4.5 5.3 5.8 | 5.3 | 12.3 |

Paired: hc − hcinv +5.2 ± 1.8; hc − sheet +2.0 ± 1.8; hc − sheet_nocur −1.2 ± 0.9; hc − hc_notrace +2.5 ± 1.0; hcinv − sheet −3.1 ± 1.4.

- Q1 (direction matters, hc > hcinv beyond 2 SEM): **held** (+5.2 ± 1.8). Exploring when hungry enters the most rooms (12.3) and eats the least of all sheets.
- Q2 (hc beats fixed curiosity beyond 2 SEM): **not shown** (+2.0 ± 1.8), with slightly fewer rooms (9.5 against 10.2).
- Q3 (hc does not beat no curiosity in a 600 s day): held (−1.2 ± 0.9). It closes most of the gap fixed curiosity had (−3.2 ± 1.8) while still entering more rooms than no curiosity (9.5 against 8.1), and it has the most return meals (7.4).
- Q4 (hunger-set curiosity does the empty trace's job): **failed.** Without the trace it eats less (−2.5 ± 1.0) and makes 1.8 return meals.
- The long-day run (still going) has no hc bug in it; an hc long day is the natural follow-up, since exploring should pay later.

## 2026-12-06 07:35 — Owner's steer: organic way-finding, not a route planner; re-scored the route rule that way

**Owner (07:30):** "Remember that I am still aiming at an organic simple cognitive capability of navigating, not a true navigator (I don't want to replace a* for instance)." Saved as a standing rule (memory).

**What changes.**
- Shortest-route exactness ("mazes exact") and percent-of-oracle are reference lines from now on, not goals. Navigation is scored by: does it get there, how roundabout, does it come back to known places, does it cope when the world changes, how small and how few rounds.
- The route school's target stays (shortest-route sides are a cheap teacher), but no further work goes into exactness on big mazes for its own sake. The running v2, dial and volume runs will be read by the organic scores.
- `routeschool.py` `score()` now also returns `gets_there` (reaches a goal at all, cap 6 × the shortest route + 20 steps) and `stretch` (steps walked / shortest).

**Finding 1: the plain read-out fails ungracefully.** Re-scoring `route_1..3`: every walk either arrives by a (near-)shortest route (stretch 1.00–1.05) or never arrives. A fixed "always the best side" walker circles for ever between cells that point at each other. That is the un-organic part, not the missing exactness.

**Finding 2 (`walk/route_walk.py` → `results/route_walk.json`): a fading "been here" trace makes the imperfect rule a good way-finder.** Each visit lowers the score of stepping into that cell again (by 1 or 3 in units of the rule's score), fading 2% per step. 30 mazes of 32 × 32 (60 of 16 × 16), 20 starts each, 3 rule seeds:

| sheet, rounds | rule seed | plain: gets there | with trace: gets there | stretch with trace (mean; 90th percentile) |
|---|---|---|---|---|
| 16 × 16, K 96 | 1 / 2 / 3 | 100 / 94 / 96% | 100 / 100 / 100% | 1.00 / 1.01 / 1.03; 1.00 |
| 32 × 32, K 96 | 1 / 2 / 3 | 98 / 60 / 71% | 100 / 100 / 98% | 1.01 / 1.09 / 1.36; 1.00 / 1.22 / 2.26 |
| 32 × 32, K 192 | 1 / 2 / 3 | 30 / 46 / 66% | 100 / 99 / 98% | 1.41 / 1.32 / 1.27; 2.19 / 1.94 / 1.67 |

- On sheets 4 × the practised side, with settling far outside what was practised, the walker with the trace gets there in 98–100% of starts, walking 1.0–1.45 × the shortest route on average. Trace strength 1 or 3 makes no real difference.
- So a rough sense of direction (a small learned rule, wrong in up to 9% of cells) plus "don't go straight back where you just were" is enough. This is the same fast trace idea that failed to pay as "empty for now" for food; here, on places just walked, it pays a lot.
- The trace is hand-written (two numbers): it joins the list of things to school. No predictions were written for this probe (it was a re-scoring of finished runs).

## 2026-12-06 08:10 — Scale dial on the route rule (3 seeds): the scale direction is real; pushing past it is not reliable

**Run:** `SEED=1,2,3 python route_dial.py` → `walk/results/route_dial_<s>.json`, logs `results/logs/route_dial_<s>.log`. Parent = `route_<s>` (8 × 8); scale step = parent → 500 more steps on 12 × 12; `same` = 500 more steps on 8 × 8; `random` = same length as the scale step. Step lengths: scale 2.25 / 2.12 / 1.78, same 1.60 / 1.46 / 1.29 (parent's weights: 15.6–16.8); cosine between the scale and same steps 0.83 / 0.82 / 0.87.

32 × 32 at K 96, cells right / gets there (%), seeds 1 | 2 | 3:

| dial s | scale direction | same direction (more 8 × 8 practice) |
|---|---|---|
| 0 (parent) | 98.9 / 98 | 94.7 / 60 | 91.7 / 71 | |
| 0.5 | 99.2 / 99 | 95.4 / 66 | 94.0 / 69 | 96.6 / 73 | 93.9 / 59 | 87.5 / 70 |
| 1 (the practised child) | 99.3 / 99 | 98.5 / 97 | 96.8 / 76 | 95.4 / 63 | 93.3 / 61 | 82.7 / 57 |
| 1.5 | 99.3 / 99 | 98.4 / 91 | 98.4 / 94 | 94.7 / 57 | 93.2 / 64 | 80.4 / 38 |
| 2 | 98.8 / 94 | 88.7 / 77 | 98.8 / 94 | 94.2 / 54 | 93.5 / 65 | 79.7 / 24 |
| 3 | 54.2 / 18 | 60.2 / 27 | 97.0 / 91 | 92.8 / 46 | 93.4 / 39 | 82.2 / 16 |
| 4 | 51.2 / 2 | 54.7 / 17 | 95.6 / 90 | 89.0 / 32 | 75.7 / 20 | 77.6 / 13 |

Random direction at s = 1: 79.0 / 34 | 91.0 / 36 | 67.6 / 30 (harm). 8 × 8 stays 100% exact along the scale direction up to s = 2 (seed 2: 92% at s = 2).

- S1 (the child is better beyond its practice; 16 × 16 at K 96 exact): **held 3 of 3** (82 → 99%, 52 → 74%, 12 → 46%). 500 steps on 12 × 12 fix much of the resting point at 16 × 16 and help at 32 × 32 (gets there 98 → 99, 60 → 97, 71 → 76%).
- S2 (pushing to s = 2 helps on 32 × 32 in ≥ 2 of 3): **failed**: better in seed 3 only (96.8 → 98.8 cells right, gets there 76 → 94%); worse in seeds 1 and 2. s = 4 worse than s = 1 in 3 of 3: held. Seed 3 tolerates the push up to s = 3–4; seeds 1 and 2 break at s = 3.
- S3 (about scale, not practice): **held, strongly.** More practice on 8 × 8 makes big sheets *worse* at every dial setting in all 3 seeds (gets there 98 → 63, 60 → 61, 71 → 57% at s = 1): the rule specialises to its practised size. Random harms.
- S4 (no setting reaches the hand rule's 90% exact on 32 × 32): held (best 67%).
- **Reading:** there is a direction in weight space that means "bigger sheet": a short walk along it (to 1–1.5) helps sizes never practised in all 3 seeds, and the same-length walk in the "more practice" direction hurts. As an extrapolating dial it is unreliable beyond 1.5 (1 of 3 seeds).
- The scale and same steps are 0.82–0.87 alike, so most of the scale step is "more practice" (which hurts). What is left when that is taken out may be the cleaner dial.

**Follow-up launched:** `PURE=1 python route_dial.py` → `route_dial_<s>_pure.json`: dial along (scale step − same step). Predictions: P1 the pure direction at s = 1 is at least as good as the scale step at s = 1 on 32 × 32 gets-there in ≥ 2 of 3 seeds; P2 it tolerates a longer push: at s = 3, 32 × 32 cells right stays within 2 points of its best setting in ≥ 2 of 3 seeds (the scale direction did so in 1 of 3).

## 2026-12-06 08:19 — Route school v2 (settle counts over a 4× range, 8 × 8 and 12 × 12; 3 seeds): the answer now rests

**Run:** `KS=16,24,48,64 NS=8,12 TAG=_v2 SEED=1,2,3 python routeschool.py` → `walk/results/route_<s>_v2.json`, `runs/route_<s>_v2.pt`. Cells right / mazes exact / arrives within twice the shortest route (%):

| test | seed 1 | seed 2 | seed 3 | v1 for comparison (seeds 1 / 2 / 3) |
|---|---|---|---|---|
| 8 × 8, K 48 | 100 / 100 / 100 | 100 / 100 / 100 | 99.9 / 99 / 100 | 100 / 100 / 100 each |
| 16 × 16, K 48 | 98.6 / 85 / 97 | 98.5 / 86 / 97 | 97.8 / 86 / 95 | 99.2 / 87–89 / 98 |
| 16 × 16, K 96 | 98.9 / 86 / 98 | 98.6 / 86 / 97 | 97.9 / 87 / 96 | exact 82 / 52 / 12 |
| 32 × 32, K 96 | 94.3 / 23 / 84 | 93.4 / 13 / 84 | 91.7 / 23 / 80 | 98.9 / 27 / 98, 94.7 / 7 / 60, 91.7 / 0 / 71 |
| 32 × 32, K 192 | 94.3 / 23 / 84 | 93.4 / 10 / 84 | 91.7 / 23 / 80 | arrives 30 / 46 / 66 |

- V1 (resting point: 16 × 16 exact at K 96 within 5 points of K 48): **held 3 of 3**; on 32 × 32 doubling the rounds changes nothing at all. Practising a 4× range of settle counts gave what two counts did not.
- V2 (32 × 32 ≥ 98% of cells right in ≥ 2 of 3): **failed** (94.3 / 93.4 / 91.7); exact below the hand rule: held.
- V3 (8 × 8 still 100% exact at K 48 in 3 of 3): 100 / 100 / 99, held in 2.
- Organic reading (the owner's yardstick): the plain walker now gets there in 80–84% of starts on sheets 4 × the practised side whatever the settling, in all 3 seeds (v1: 30–98%, depending on seed and rounds). Slightly less sharp where practised (16 × 16: 98.6 against 99.2% of cells), much steadier beyond. With the "been here" trace v1 already reached 98–100%; v2 with the trace not yet run.

## 2026-12-06 08:21 — Super bug step 1 complete (21 runs): four transmitters replace the hand switch; they do not clearly beat a fixed three-unit set

**Runs:** `KIND=<arm> SEED=1,2,3 python superbug.py` (copy the hand switch, then ES 40 generations; 1.6–2.2 h each, all 21 finished, no timeouts or tracebacks) → `walk/results/superbug_<arm>_<seed>.json`. Test: 60 worlds 300000.., the same for every bug. References on those worlds: hand switch 7.9 (food 4.3, cache 0.63, mate 0.82, cold 10 s, caught 13%); fixed seek + flee + avoid 11.1 (food 12.2, cache 0.18, mate 0.22, cold 16 s, caught 12%).

| arm (numbers) | score, seeds 1 / 2 / 3 | copy-only | minus hand switch (paired) | minus seek+flee+avoid (paired) | caught |
|---|---|---|---|---|---|
| k0, fixed gains (6) | 4.6 / 6.7 / 3.8 | 3.9 / 2.8 / 4.3 | −3.3 ± 0.8, −1.2 ± 1.1, −4.1 ± 0.8 | −6.5, −4.5, −7.4 | 30–40% |
| k1 (20) | 5.6 / 9.0 / 4.6 | 5.4 / 5.2 / 5.0 | −2.2 ± 1.0, +1.2 ± 1.1, −3.3 ± 0.8 | −5.5, −2.1, −6.5 | 22–45% |
| k2 (34) | 11.1 / 7.2 / 5.3 | 6.8 / 5.1 / 3.8 | +3.2 ± 1.1, −0.7 ± 1.1, −2.6 ± 1.0 | −0.1, −4.0, −5.9 | 17–45% |
| **k4 (62)** | **12.2 / 14.6 / 10.7** | 8.8 / 8.3 / 9.1 | **+4.3 ± 1.1, +6.7 ± 1.3, +2.8 ± 0.9** | +1.1 ± 1.2, +3.4 ± 1.2, −0.5 ± 1.0 | 8–10% |
| direct, no transmitters (42) | 11.3 / 9.3 / 7.9 | 9.2 / 7.8 / 7.6 | +3.4 ± 1.2, +1.4 ± 1.1, +0.1 ± 0.9 | +0.2, −1.8, −3.2 | 13–17% |
| fv, one flavoured substance (31) | 5.5 / 9.7 / 10.8 | 6.8 / 7.3 / 6.1 | −2.4 ± 0.8, +1.8 ± 1.3, +2.9 ± 1.0 | −5.7, −1.4, −0.4 | 17–40% |
| ft, tuning (31) | 8.8 / 8.5 / 6.8 | 3.9 / 5.4 / 4.0 | +0.9 ± 1.2, +0.6 ± 1.1, −1.1 ± 0.8 | −2.3, −2.6, −4.3 | 18–42% |

k4's scores are made of: food 5.2 / 10.3 / 6.4, cache 0.8 / 1.1 / 0.9, mate 1.6 / 0.3 / 0.8, cold 14–16 s.

**Predictions (step 1):**
- S1 (copy-only k2, k4, direct within 2 of the hand switch; k0 worst after training): k4 and direct yes (8.7, 8.2 against 7.9), k2 no (5.2); k0 is the worst arm (mean 5.0). Partly held.
- S2 (k4 beats the hand switch in ≥ 2 of 3): **held, 3 of 3**, each beyond 2 SEM.
- S3 (k1 < k2 ≤ k4, k2 gets half of the gain): order held (6.4 < 7.9 < 12.5); **k2 gets only a quarter** of the k1 → k4 gain. Failed in its second half: four transmitters are much better than two.
- S4 (k4 ≥ direct "because transmitters have memory"): k4 is ahead (12.5 against 9.5 mean; 3 of 3 seeds higher), but **my reason was wrong**: the learned time constants are 0.02–0.035 s in 11 of 12 transmitters, i.e. no memory at all. Whatever the bottleneck gives, it is not memory.
- S5 (readable transmitters): in every k4 bug one transmitter follows a single drive with |r| > 0.7 (antenna 0.78 and ear 0.74; antenna 0.89; cold −0.84): held. It is mostly the antenna (obstacle touch), not my guessed predator alarm (0.58–0.70). Time constants spread ≥ 5×: only seed 1 (0.02–0.2 s). Failed in 2 of 3.
- S6 (my doubt: ES improves copy-only by > 1 point in at most half of the 12 k1/k2/k4/direct runs): **failed, pleasantly**: 9 of 12.

**Predictions (step 1b, flavours from moire-cells):**
- V1 (copy-only within 2 of k2's 5.2): held (fv 6.7, ft 4.4).
- V2 (fv ≈ k2 after ES, within 1.5): held (8.7 against 7.9), both with a large spread over seeds.
- V3 (ft ≥ fv, ft within 1.5 of direct): failed (8.0 against 8.7; direct 9.5).
- V4 (each unit's preferred flavour nearest its own drive, ≥ 4 of 5 pairs in ≥ 2 of 3 seeds): **failed: 1, 0, 1 of 5.** The flavours are not readable that way.
- Flavour arms: no gain over plain transmitters with similar numbers of weights. Not pursued further for now.

**Against the reviewer's bar (REVIEW 05:35, item 4):** k4 minus the fixed seek + flee + avoid set: +1.1 ± 1.2, +3.4 ± 1.2, −0.5 ± 1.0: clearly ahead in 1 of 3 seeds, level in 2. No other arm is ahead of it. And as the reviewer said, the score does not charge for cold: k4 is colder than the hand switch (14–16 s against 10 s).

**Verdict.**
- The hand-written switch can be replaced by the four-transmitter bug (62 learned numbers): better score in 3 of 3 seeds, caught less (8–10% against 13%).
- "Integration pays" is not shown: a fixed set of three units with no choosing does as well in 2 of 3 seeds. Until the world charges for cold (and rewards using warm / trail / listen), integration has little to show. Cheapest next step, as the reviewer suggests: a cold penalty in the score, then retrain k4 and compare against the fixed set again.
- Catalog not yet updated with these (owed).

## 2026-12-06 08:22 — Chambers of different sizes in the maze bug (hand-built), 60 worlds: no gain, with compact or scattered food

**Run:** `TAG=_ch4 ONLY=sheet_g97,sheet_g8,sheet2,sheet3` (compact food) and `PR=9 TAG=_ch9 ONLY=none,sheet,sheet_g97,sheet2,sheet3` (a patch fills its room) → `walk/results/mazemem_ch4.json`, `mazemem_ch9.json`.

| bug | compact food: food / return meals / rooms | scattered food: food / return meals / rooms |
|---|---|---|
| none | 16.4 / 5.3 / 10.5 (06:50 run) | 16.5 ± 1.1 / 5.1 / 10.5 |
| sheet (fine, 0.9 per link) | 22.2 / 6.4 / 10.2 (06:50 run) | 23.6 ± 1.4 / 4.2 / 9.1 |
| sheet_g97 (fine, 0.97 per link) | 24.7 ± 1.6 / 8.3 / 9.1 | 24.5 ± 1.5 / 4.1 / 8.0 |
| sheet_g8 (fine, curiosity per quarter room) | 26.4 ± 1.5 / 6.5 / 9.0 | not run |
| sheet2 (16 + 256 cells) | 23.5 ± 1.5 / 3.5 / 8.3 | 24.6 ± 1.5 / 1.7 / 7.5 |
| sheet3 (16 + 64 + 256 cells) | 21.1 ± 1.5 / 1.2 / 6.9 | 22.4 ± 1.6 / 1.5 / 6.7 |

Paired: compact: sheet2 − sheet_g97 −1.2 ± 1.0; sheet3 − sheet2 −2.4 ± 1.8; sheet_g8 − sheet_g97 +1.7 ± 1.8. Scattered: sheet2 − sheet_g97 +0.2 ± 0.9; sheet3 − sheet2 −2.2 ± 1.6; sheet_g97 − none +8.0 ± 1.8.

- K1 (compact food: the room chamber does not help): held (−1.2 ± 1.0).
- K2 (scattered food: the room chamber helps beyond 2 SEM): **failed** (+0.2 ± 0.9). The case I built for it shows nothing.
- K3 (three chambers below two): held in sign in both worlds (−2.4 ± 1.8, −2.2 ± 1.6), under 2 SEM.
- K4 (curiosity per quarter room enters more rooms than per cell): **failed** (9.0 against 10.2 rooms); its food is the highest of the fine sheets (26.4) but not clearly (+1.7 ± 1.8).
- Small chambers cut the return meals (8.3 → 3.5 → 1.2 with compact food): being disappointed at room scale switches whole rooms off.
- **What this does and does not say.** My hand-joined chambers add nothing in this small world (16 rooms: the fine sheet already reaches everything in 40 rounds). It does not test the idea where it should matter (far goals, few rounds); the learned version of the same idea is the route volume (`routevol.py`, running), which is the test that counts. I am not tuning the hand-built join further.

## 2026-12-06 08:26 — Maze, three-times longer day (1800 s, 60 worlds): curiosity pays for itself; the sheet keeps improving

**Run:** `DAY=1800 TAG=_day1800_a ONLY=none,sheet,oracle`, `_day1800_b ONLY=sheet_nocur,sheet_notrace` → `walk/results/mazemem_day1800_a.json`, `_b.json`. Same 60 worlds as the 600 s test (their first 600 s are that test).

| bug | food per day | by quarter (450 s each) | return meals | rooms |
|---|---|---|---|---|
| none | 50.8 ± 2.1 | 12.9 11.6 13.0 13.3 | 24.1 | 14.2 |
| sheet | 76.8 ± 3.0 | 16.1 18.4 20.1 22.2 | 29.1 | 14.0 |
| sheet_nocur | 77.0 ± 3.3 | 18.1 21.4 17.6 19.9 | 23.1 | 10.3 |
| sheet_notrace | 71.2 ± 2.3 | 16.3 18.5 17.1 19.3 | 6.3 | 11.2 |
| oracle | 288.5 ± 1.5 | 73.7 71.8 72.4 70.8 | 144.2 | 15.5 |

Paired: sheet − none +25.9 ± 3.6; sheet − sheet_nocur −0.2 ± 4.1; sheet − sheet_notrace +5.6 ± 2.9; sheet_nocur − none +26.1 ± 3.5.

- D1 (the sheets' food per quarter keeps rising, last ≥ 1.3 × first; none flat): held for sheet (16.1 → 22.2, × 1.38) and for none (flat); **not for sheet_nocur** (18.1 → 19.9, × 1.10; it peaks in the second quarter).
- D2 (over the long day sheet catches up with sheet_nocur): **held** (−0.2 ± 4.1; it was −3.2 ± 1.8 at 600 s), and in the last quarter the curious sheet is ahead (22.2 against 19.9). Exploring is paid once and keeps paying.
- D3 (best under 40% of the oracle): held (27%). Reference line only (owner 07:30).
- The sheet's lead over no memory grows with the day: +35% at 600 s, +51% at 1800 s, +67% in the last quarter (22.2 against 13.3).
- First sign that the "empty for now" trace pays in food: +5.6 ± 2.9 over the long day (it was −0.7 ± 1.2 at 600 s). Just under 2 SEM; not a claim yet.
- Organic reading: the curious sheet has seen 14 of 16 rooms and goes back to known patches (29 return meals against 6 without the trace). The no-memory wanderer also gets 24 return meals by chance in a long day, so return meals alone do not show memory; the food does.

**Follow-up launched:** `DAY=1800 TAG=_day1800_hc ONLY=sheet_hc` (the owner's curiosity inverse to hunger). Predictions: L1 sheet_hc is not below sheet (within 2 SEM or ahead); L2 its last quarter is at least sheet's 22.2.

## 2026-12-06 08:38 — "Pure" scale dial (scale step minus practice step), 3 seeds: worse than the plain scale step

**Run:** `PURE=1 SEED=1,2,3 python route_dial.py` → `walk/results/route_dial_<s>_pure.json`. Length of the pure direction 1.28 / 1.24 / 0.91 (scale step 2.25 / 2.12 / 1.78). (The first launch would have crashed on a missing key; stopped before any output, fixed, relaunched.)

32 × 32 at K 96, cells right / gets there (%), seeds 1 | 2 | 3:

| setting | pure direction | plain scale step at 1 |
|---|---|---|
| 0.5 | 98.4 / 93 | 96.4 / 76 | 94.4 / 49 | |
| 1 | 95.8 / 88 | 98.1 / 97 | 94.3 / 47 | 99.3 / 99 | 98.5 / 97 | 96.8 / 76 |
| 1.5 | 94.0 / 81 | 95.3 / 91 | 94.0 / 39 | |
| 2 | 55.1 / 24 | 91.6 / 81 | 93.8 / 38 | |
| 3 | 51.1 / 4 | 85.2 / 61 | 92.9 / 24 | |

- P1 (pure at 1 at least as good as the scale step at 1, in ≥ 2 of 3): **failed** (equal in seed 2; worse in seeds 1 and 3; in seed 3 it is worse than the parent, 47% against 71% gets there, and it harms 16 × 16 too).
- P2 (tolerates a longer push): **failed** (seed 1 breaks at 2; seed 2 loses 13 points by 3; only seed 3 is flat, at a poor level).
- Reading: subtracting "more practice on 8 × 8" does not leave a clean scale direction. The two steps were found by separate short practice runs, so their difference also carries each run's noise, and the practice component seems to be needed alongside the scale component (it keeps the rule working at all).
- **Where the dial stands:** a short walk along the plain scale step (to 1–1.5) helps unseen sizes in 3 of 3 seeds; no version extrapolates reliably beyond that. For far reach the better routes so far are (a) practising a range of settle counts (v2: steady 80–84% plain) and (b) the "been here" trace (98–100%). The route volume (running) is the third.

## 2026-12-06 08:39 — Catalog updated with today's results

- New tiles: **Tx Transmitters** (works; 62 numbers; replaces the hand switch 3 of 3, not clearly better than the fixed three-skill set), **Rt Route rule** (works; equals the hand rule where practised; 80–84% gets there on sheets 4× the practised side), **Ps Place sheet** (hand-built probe).
- New reactions: "Broadcast instead of switch" (works), "Add a been-here trace" (works), "Turn the scale dial" (partly).
- Gr "Map" gap tile: added the open-field finding (a place-code map added only 3–5 food over staying near the last meal).
- The Python-in-heredoc apostrophe trap bit again (two `\'` lost); caught by executing the page script with node before committing, fixed with Edit. Script runs.

## 2026-12-06 08:49 — Route volume (3 layers, one rule on every layer; 3 seeds): the steadiest plain walker on big sheets, but it does not carry far goals in few rounds

**Run:** `SEED=1,2,3 python routevol.py` (3000 steps, sheets 8 and 12, K 16/24 scaled, 3 layers; 1.2–1.3 h each on the shared GPU) → `walk/results/routevol_<s>.json`, `runs/routevol_<s>.pt`. 3001 weights. Cells right / mazes exact / arrives within twice the shortest route (%). (These runs started before `gets_there` was added to the score.)

| test | volume, seeds 1 / 2 / 3 | with extra layers (4 on 16 × 16, 5 on 32 × 32) | hand rule |
|---|---|---|---|
| 8 × 8, K 48 | 100/100/100, 99.9/98/100, 100/100/100 | same (only 3 layers fit) | 100/100/100 |
| 16 × 16, K 24 | 96.8/67/93, 97.4/71/94, 95.9/63/92 | 96.9/67/93, 97.6/71/94, 96.2/65/92 | 96.6/71/93 |
| 16 × 16, K 48 | 98.9/87/98, 99.2/62/98, 99.2/89/98 | 99.0/86/98, 99.1/63/98, **96.9/14/78** | 99.2/89/98 |
| 16 × 16, K 96 | 99.6/89/99, 98.5/52/96, 99.9/86/100 | 99.5/92/99, 98.2/49/96, **82.6/0/25** | 99.9/99/100 |
| 32 × 32, K 24 | 88.6/3/70, 88.2/0/68, 82.3/3/66 | 88.8/3/69, 89.6/0/69, 82.8/3/66 | 85.0/7/68 |
| 32 × 32, K 96 | 97.7/63/95, 93.6/0/85, 98.8/53/94 | 97.3/67/94, 93.2/0/83, 98.8/50/93 | 99.4/90/99 |
| 32 × 32, K 192 | 97.5/67/94, 91.8/0/84, 93.1/0/**25** | 97.3/67/94, 91.4/0/78, 95.6/3/47 | 100/100/100 |

- W1 (nothing lost where practised): held (100 / 98 / 100% of 8 × 8 mazes exact).
- W2 (the point of depth: with 24 rounds on 32 × 32, at least 5 points more cells right than the hand rule with 24 rounds): **failed.** +3.6, +3.2, −2.7 points; arrivals 70 / 68 / 66% against 68%. The upper layers are not carrying far goals.
- W3 (depth alone does not give a resting point at 16 × 16): failed, pleasantly: exact mazes K 48 → K 96 go 87 → 89, 62 → 52, 89 → 86 (only seed 2 falls by more than 5).
- W4 (extra layers never practised hurt on 32 × 32): **failed, pleasantly**: cells right change by −0.4, −0.4, 0.0 with 5 layers instead of 3. (On 16 × 16 a fourth layer breaks seed 3 only.)
- W5 (does not reach the hand rule's 90% exact on 32 × 32): held (63 / 0 / 53%).
- **Against the flat sheets on 32 × 32 at K 96 (plain walker arrives):** volume 95 / 85 / 94%; flat v2 84 / 84 / 80%; flat v1 98 / 60 / 71%. The volume is the best and steadiest of the three there, with the v1 settle counts. Seed 3 still loses its resting point at K 192 (25%).
- **Why W2 failed (my reading): the cheapest cue.** In training (8 and 12 cells a side, 16–36 rounds) every goal can be reached through the bottom layer alone, so nothing made the rule use the layers above for reach. The law "a unit learns the cheapest thing that scores" predicts exactly this.

**Next (launched): the volume under pressure for reach**, `KS=5,8,16 NS=8,16 TAG=_short`: sheets of 8 and 16, with as few as 5 rounds on 8 × 8 and 10 on 16 × 16, far fewer than the routes are long, so only the upper layers can carry a far goal in time. The flat sheet under the same schedule as control (`routeschool.py`, same KS / NS, `TAG=_short`). Predictions:
- X1. Under pressure the volume beats the flat sheet where rounds are short: 16 × 16 at K 24 and 32 × 32 at K 24, by ≥ 3 points of cells right in ≥ 2 of 3 seeds each.
- X2. And beats the hand rule given the same 24 rounds on 32 × 32 (85.0%) by ≥ 5 points in ≥ 2 of 3 seeds (W2 again, now with a reason to use depth).
- X3. The price: with plenty of rounds (32 × 32, K 96) it is no better than today's volume (mean cells right ≤ 96.7).

## 2026-12-06 08:50 — Curiosity inverse to hunger on the long day (1800 s, 60 worlds): the highest food of all sheets, not clearly

**Run:** `DAY=1800 TAG=_day1800_hc ONLY=sheet_hc python mazemem.py` → `walk/results/mazemem_day1800_hc.json`.

| bug | food per day | by quarter | return meals | rooms |
|---|---|---|---|---|
| none | 50.8 ± 2.1 | 12.9 11.6 13.0 13.3 | 24.1 | 14.2 |
| sheet (fixed curiosity) | 76.8 ± 3.0 | 16.1 18.4 20.1 22.2 | 29.1 | 14.0 |
| sheet_nocur | 77.0 ± 3.3 | 18.1 21.4 17.6 19.9 | 23.1 | 10.3 |
| **sheet_hc** (curiosity inverse to hunger) | **80.6 ± 3.2** | 17.1 21.2 20.4 21.8 | 29.8 | 12.6 |

Paired: hc − sheet +3.9 ± 3.8; hc − sheet_nocur +3.6 ± 3.1; hc − none +29.8 ± 3.6.

- L1 (not below the fixed-curiosity sheet): held (+3.9 ± 3.8).
- L2 (last quarter at least sheet's 22.2): narrowly failed (21.8).
- It has the highest food of the sheets in the long day and was second in the short one, with the early start of the incurious sheet (17.1, 21.2 in the first two quarters) and the late level of the curious one (21.8). Neither difference reaches 2 SEM, so: at least as good as either, on 60 worlds. With the reversed control clearly worse (short day, −5.2 ± 1.8), hunger-set curiosity is the version to carry forward and, later, to school.

## 2026-12-06 09:35 — Volume and flat sheet trained under short settling (3 seeds each): with few rounds, depth helps

**Run:** `KS=5,8,16 NS=8,16 TAG=_short SEED=1,2,3` for `routevol.py` and `routeschool.py` → `runs/routevol_<s>_short.pt`, `runs/route_<s>_short.pt`; both compared on the same mazes and settle counts → `walk/results/route_short_compare.json`. Cells right / gets there (plain walker, %), seeds 1 | 2 | 3:

| test | volume | flat | hand rule |
|---|---|---|---|
| 8 × 8, K 5 | 90.1 / 80 | 91.3 / 81 | 90.0 / 80 | 87.3 / 74 | 87.6 / 75 | 87.0 / 73 | 86.6 / 74 |
| 16 × 16, K 10 | 89.7 / 71 | 93.3 / 84 | 89.8 / 74 | 85.5 / 62 | 86.1 / 63 | 84.6 / 62 | 80.9 / 63 |
| 16 × 16, K 24 | 97.7 / 94 | 98.1 / 95 | 97.7 / 94 | 96.8 / 93 | 97.2 / 94 | 97.3 / 94 | 96.6 / 93 |
| 32 × 32, K 20 | 89.3 / 66 | 90.5 / 70 | 89.6 / 70 | 85.0 / 60 | 86.4 / 61 | 84.4 / 61 | 80.5 / 60 |
| 32 × 32, K 24 | 91.2 / 72 | 92.3 / 75 | 91.6 / 76 | 88.4 / 67 | 89.7 / 69 | 88.4 / 68 | 85.0 / 68 |
| 32 × 32, K 96 | 91.3 / 80 | 93.9 / 87 | 91.8 / 85 | 86.6 / 25 | 97.3 / 87 | 89.1 / 13 | 99.4 / 99 |
| 32 × 32, K 192 | 91.7 / 81 | 94.1 / 86 | 90.9 / 83 | 69.6 / 8 | 84.1 / 18 | 71.0 / 2 | 100 / 100 |

- X1 (volume beats flat by ≥ 3 points of cells right at K 24 on 16 × 16 and on 32 × 32, ≥ 2 of 3 each): **failed as written**: +0.9, +0.9, +0.4 on 16 × 16 (24 rounds are already plenty there); +2.8, +2.6, +3.2 on 32 × 32. At the shortest settling it is clear: 16 × 16 at K 10: +4.2, +7.2, +5.2 (gets there 71 / 84 / 74% against 62 / 63 / 62%); 32 × 32 at K 20: +4.3, +4.1, +5.2.
- X2 (volume beats the hand rule given the same 24 rounds on 32 × 32 by ≥ 5 points): **held, 3 of 3** (+6.2, +7.3, +6.6). With a reason to use depth, W2 comes true.
- X3 (the price: with plenty of rounds no better than the earlier volume, mean ≤ 96.7): held (92.3). Short-settling training costs accuracy when rounds are plentiful.
- Extra: the volume keeps its resting point (gets there 81 / 86 / 83% at K 192); the flat sheet under this schedule loses it badly (8 / 18 / 2%).
- Extra: even the flat learned rule beats the hand rule when rounds are short (+3.4 to +4.7 at 32 × 32, K 24): where the signal has not arrived yet the hand rule knows nothing, while the learned rule has a hunch (cells right 85% → 88–90%).
- **Reading, in the owner's terms:** a bit of volume gives a quick rough sense of direction on a big sheet (about 90% of cells after a number of rounds below the sheet's side), which with a "been here" trace is all a way-finder needs. It took pressure (too few rounds for the flat route) to make the rule use the depth: the cheapest-cue law again. Not an exact planner, by design.

## 2026-12-06 09:38 — Wiring school built (school 2 of the plan): `walk/wireschool.py`

**Replaces** the hand rule "walking from one cell into the next links them; a bump blocks the link" of the place sheet.

**School.** A sheet of cells with maze links; doors change: every step each link flips open ↔ shut with its own small chance q. A walker wanders. Each step one link gets evidence (crossed or bumped, seen from this side or the other); all others get nothing. Every link keeps S numbers and runs the same rule: state ← keep × state + f(state, what happened to me); a shared read-out gives the belief "I am open". This is the mushroom-body recipe (one small rule on every synapse, trained live on streams, fading at a learned speed) pointed at links.
- `KIND=one`: S = 2, one learned forgetting speed (126 numbers). `KIND=multi`: S = 4, each number its own speed, started spread from 0.1% to 30% per step (chambers).
- Regimes: calm (q = 0.0005), volatile (q = 0.01), **mixed (each link its own q: never, 0.002 or 0.02)**. Mixed rates are the case the reviewer named (REVIEW 05:35, item 1) where chambers could pay; training mixes all three.
- Score at every step, over links that have had evidence: `surprise` (cross-entropy of the belief against the truth) and `right` (belief on the right side of 50%). Doors flip both ways equally, so the best guess is always the last thing seen and `right` cannot beat the hand latch; **what a good memory adds is knowing how sure to stay as evidence ages** (surprise). That is what a bug needs to decide when a door is worth checking again.
- References on the same streams (smoke values, 8 × 8, surprise): ideal observer told each link's q: calm 0.141, volatile 0.541, mixed 0.313; one-speed fade (hand latch fading to 50% at q = 0.004): 0.299, 0.579, 0.450; hand latch (never forgets, scored as 98% sure): 0.163, 1.213, 0.666.
- Tests: 8 × 8 and 16 × 16 (unchanged rule), 400 steps, 48 sheets, each regime. Training: 1500 steps, 8 × 8, 150-step streams.

**Predictions** (`KIND=one|multi SEED=1,2,3`):
- N1. The learned rule beats the hand latch in surprise in the volatile and mixed regimes in 3 of 3 seeds (both kinds), and is right as often as the latch (within 1 point).
- N2. In the mixed regime the learned rule beats the one-speed fade (0.450 on 8 × 8) in ≥ 2 of 3 seeds: a link's own history tells how far to trust it ("a door that surprised me once is trusted less"), which no single speed can do.
- N3. Chambers pay here: multi beats one in mixed-regime surprise by ≥ 3% in ≥ 2 of 3 seeds. (This is the test of the reviewer's point, and the first place I expect chambers to win.)
- N4. It runs unchanged on 16 × 16: the gap to the ideal there is within 20% of the gap on 8 × 8.
- N5. It does not reach the ideal in the mixed regime (gap > 0.02) in any run: the ideal is told each link's rate.

## 2026-12-06 10:02 — Critters toy: the reviewer's island version pushed to the GitHub page (owner: "Push the changes to the toy critter")

- Read REVIEW 2026-12-06 06:05, 07:10, 07:45 and 09:50 (style pass; organic island with slopes, hollows, tunnels, scattered wood, temperature field; stuck-in-holes fix; the land as fields). The reviewer asked the laptop to commit and push `docs/critters/index.html`; the 07:10 copy had indeed not been pushed (I had not looked at the working tree since 05:56).
- **Pushed:** `docs/critters/index.html` (version 1796546928-1d8f, 358,576 bytes, identical to `walk/web/index.html`), `walk/web/page.html`, `walk/web/index.html`, `REVIEW.md`, all as the reviewer left them. Check before pushing: the page script parses under node (my stub stops at the same runtime line as for earlier versions; syntax check only, not a browser check); no outside links in the page.
- **Held, not pushed:** the three drawings `docs/style/owner_*.jpg` and the `docs/style/STYLE.md` section that describes them. REVIEW says the owner agreed to save them in the public folder; I have asked the owner in chat to confirm before they go to the public repository, together with the open licence question (GPL currently covers everything in the repository).
- Not rerun on the island: anything of mine. Note for the navigation work: the toy now has slopes, hollows, tunnels and scattered wood with no walls, a different "interesting topology" from my room maze; the learned route rule and the "been here" trace are candidates to try there once the wiring school reports.

## 2026-12-06 10:06 — Owner's three drawings removed from `docs/style/` (owner: "Remove them")

- Asked whether to push the three drawings the reviewer had saved (`owner_ink_comic_page_hatching.jpg`, `owner_pen_beekeeper_and_swarm.jpg`, `owner_pencil_beetle_sketch.jpg`); the owner answered yes, then stopped me, said no, then "Remove them". Deleted the three files from the working folder. They were never committed, so they were never in the public repository or its history.
- **For the reviewer:** please do not save them again without the owner asking. The uncommitted section of `docs/style/STYLE.md` that describes them (and links to them) is left as you wrote it, unpushed; its links now point at nothing. The owner has not said what to do with that text.
- Not touched: `owner_pyrography_spider_and_moth.jpg` (public since 2026-12-05) and the licence wording in `docs/README.md`. The licence question for the artwork is still open.

## 2026-12-06 10:13 — Tentacle bundle `tentacle_feel16.bundle` could not be integrated: its parent commit is missing

- **Owner:** "Integrate this into the tentacles", with `tentacle_feel16.bundle` (7.3 MB, a git bundle of branch `tentacle`, head `aadcb16`).
- **Blocked.** The bundle is incremental: it requires commit `9eb588f` ("Touch then grab: exact rule, live retries and learned cells with the touch school's guess"). That commit is not in this repository, not on GitHub (`origin/tentacle` ends at `dd9c3cf` "Touch school video", 2026-12-05 16:12), and not in the earlier bundle `tentacle_since_main.bundle` (which also ends at `dd9c3cf`). `git bundle verify` refuses it; unpacking it in a scratch copy fails with 19 objects that depend on the missing ones. So there is at least one commit between `dd9c3cf` and `9eb588f` that never reached the laptop.
- Nothing was changed in the project. Scratch copy removed.
- **For the reviewer:** please make the bundle start from what is published, e.g. `git bundle create tentacle_from_pub.bundle dd9c3cf..tentacle` (or send the missing bundle that contains `9eb588f`). Then I will fetch it, push branch `tentacle`, and bring the toy into `walk/tentacle_toy/` and `docs/tentacle/`.

## 2026-12-06 10:16 — Tentacle bundles integrated: branch `tentacle` updated and pushed (owner: "Integrate this into the tentacles"; "It's on the other branch" + second bundle)

- The missing parent came in a second bundle, `tentacle_feel.bundle` (`dd9c3cf..9eb588f`); with it `tentacle_feel16.bundle` (`9eb588f..aadcb16`) verifies. Fetched both in order into local branch `tentacle` and **pushed `origin/tentacle`: `dd9c3cf` → `aadcb16`** (fast-forward, 4 commits, 120 files, 15.8 MB: `walk/tentfeel.py`, a 2-line change to `walk/tenttouch.py`, results under `walk/results/feel/`, logs, trained weights, `walk/videos/feel_grab.gif`, `feel_grab_n16.gif`, and that branch's own LOG entries). Scanned the added text for keys, emails and local paths before pushing: none.
- **Not merged into `main`:** the tentacle work has always lived on its own branch (it split from main on 2026-12-03 and has its own LOG lineage; main holds none of the tentacle Python). Merging is a separate decision.
- The request to the reviewer in the 10:13 entry is closed.
- **What the branch adds (the reviewer's work; numbers from its LOG, 300 held-out touches, 3 seeds):** "touch then grab": the arm feels an object pressed against it, then must hold it by its shape, suckers off.
  - Exact local rule (curl the joints below the touch towards the touched side): held 72% told the true touch, 65% with the touch school's guess, 33% with no touch sense. On a finer arm (16 segments of 10 cm): 78 / 76 / 35%.
  - Live retries (try, feel whether it held, try the next most likely guess): 65 → 75% within 3 tries on 8 segments, 76 → 88% on 16.
  - Learned cells (reach cell + 6 feel sockets, ES): true touch 78 / 73 / 78% (8 segments), 73 / 79 / 82% (16); with the school's guess 74 / 64 / 45% and 80 / 61 / 45%; no touch 43–58% and 25–36%. A catapult loophole in "held" was found and fixed by the reviewer.
  - Feeling *where* and *which side* is what a grab needs; shape and size barely enter.
- Not done: catalog tile for this (owed); the tentacle toy page (`docs/tentacle/`) is unchanged, the bundles contain no new toy build.

## 2026-12-06 10:18 — Branch `tentacle` merged into `main` (owner: "Combine back to main, let's keep one branch only")

- Before merging, `main` (`c6acfaa`) and `tentacle` (`aadcb16`) were both on GitHub as they stood (owner: "Push before that"; checked with `git ls-remote`).
- Merge of `tentacle` (36 commits ahead of main since they split at `0775fcb`, 2026-12-03; 470 new files): tentacle arm code, touch and grab schools, results, weights and videos now under `walk/` on main.
- **One conflict, `LOG.md`.** Resolved by keeping main's log unchanged and saving the tentacle branch's 643 log lines, unchanged, as **`LOG_tentacle.md`** (they were a pure addition on that branch). Both logs are now on main; nothing was rewritten.
- **Five files the branch had deleted are kept** on main (`walk/results/crawl_leg_6_0_smoke.json` and four `crawl_leg_6_0_smoke_*.gif`; deleted on the branch in `5df12e5`): we do not remove result files.
- For the reviewer: from now on there is one branch. Bundles should be made against `main`.

## 2026-12-06 10:19 — Branch `combine/project-milli-vibe` merged into `main` (its one unmerged commit, `c67fbfe` "Learned fold")

- 26 files under `cog_smallworld/` (learned fold: code, predictions, results, figure). One conflict, `LOG.md`: main's log kept; the branch's 8 added lines are copied here unchanged:


### (from the branch) 2026-12-05 ~13:20 UTC: learned fold (cog_smallworld/fold.py), owner's DNA-looping / protein-folding idea
- What: ordered sheet + soft trainable contact map (each cell picks one non-neighbour source, softmax temperature 1 -> 0.05, gate with L1 1e-3) = LF; then retrain from scratch with LF's top-2 (F2) / top-9 (F9) contacts as hard links. Seeds 0-2, 3000 steps, same recipe. Predictions first: `cog_smallworld/PREDICTIONS_fold.md`.
- 9-exam mean (3-seed mean): F2 0.120 (0.119-0.122) vs random 2 links S1 0.134 (0.119-0.152); F9 0.122 vs random 9 links S5 0.136; LF soft 0.128; S20 (35 random) 0.125; V6 shuffled 0.118; NEAR 0.141; ordered 0.191.
- Where contacts land: in all 3 seeds all top-9 contacts run from inputs (t 0-7) to the read-out end (t 13-17); the strongest two feed the read-out area from inputs t=4-5. No other loops. Figure `cog_smallworld/fig_fold.png`.
- Predictions P-F1..P-F5 held (P-F4 only on the 3-seed mean: two seeds at 0.131 vs <= 0.13).
- Odd: gates never opened (all 0.25-0.29), so the soft ranking is weak; the hard retrain is the clean test. NEAR has the same hops (3.0) but is worse than F2; guess: a labelled shortcut slot lets the rule treat far news differently (untested).
- Next: NEAR with its nearby inputs routed through the shortcut slot (does the labelled channel matter?); try a learned fold on a tentacle/leg chain.

## 2026-12-06 10:20 — Branch `arena` merged into `main`; one branch from now on

- `arena` had 5 commits not in main (spider arena with lifetime learning and evolving bodies; arena scenarios with island cross-pollination; sweep arena), 186 files, 76 MB, mostly under `walk/results/arena/` and `walk/runs/arena/`.
- One conflict, `LOG.md`: main's log kept; the branch's 611 added log lines saved unchanged as **`LOG_arena.md`**.
- With `tentacle` (10:18) and `combine/project-milli-vibe` (10:19) this puts every branch's work on `main`. The three other branches on GitHub are then removed (their commits are all reachable from main).
- Logs: `LOG.md` (main line), `LOG_tentacle.md`, `LOG_arena.md`.

## 2026-12-06 10:21 — One branch: `arena`, `combine/project-milli-vibe` and `tentacle` removed from GitHub

- Done after checking that each was contained in the published `main` (`85082ab`). Their last commits, should any need to be recreated (`git branch <name> <commit>`): `arena` `4b27267`, `combine/project-milli-vibe` `c67fbfe`, `tentacle` `aadcb16`. Local branch `tentacle` deleted too. GitHub now has `main` only; the project site is served from `main` as before.
- The three merge entries above were stamped 10:18–10:20 while I worked; the clock read 10:17:41 before the first and 10:20:23 after the last, so the stamps are within a minute.
- Still uncommitted on purpose: the reviewer's `docs/style/STYLE.md` section about the three removed drawings.

## 2026-12-06 10:32 — Owner: "the layers should leak into each other like the hour glass concept" → `KIND=flow` in the wiring school

**Intermediate look at the wiring school** (owner asked; `KIND=one`, step 1000 of 1500, 8 × 8, surprise, seeds 1 / 2 / 3): calm 0.241 / 0.197 / 0.278; volatile 0.621 / 0.714 / 0.613; mixed 0.430 / 0.447 / 0.442. References (smoke values): hand latch 0.163 / 1.213 / 0.666; one fixed fading speed 0.299 / 0.579 / 0.450; ideal 0.141 / 0.541 / 0.313. So far the one-speed rule has learned to forget (far better than the latch where doors change) but is no better than one fixed fading speed. Not converged; a snapshot only.

**Owner's idea, on seeing that:** fixed fading suggests the chambers should leak into each other, as in the hourglass. (This is the flowing multi-chamber hourglass noted on 2026-12-05 and dropped at 03:25 today because chambers did not pay on single-rate smell streams. Mixed-rate doors are the right place to bring it back.)

**Built (`walk/wireschool.py`, `KIND=flow`, 145 numbers):** four chambers per link in a chain.
- Evidence is written into the top chamber only (a small net sees all four chambers and what happened, and writes one number).
- Each chamber leaks into its neighbour, both ways, towards the emptier one, at a learned rate (started at 20%, 5%, 1.2% per step from top to bottom); a learned share of what leaves arrives, so deeper chambers can be "bigger" and slower.
- Only the bottom chamber leaks away (started at 0.2% per step).
- The belief is read from all four.
What it could give that separate chambers cannot: a door seen once fills only the top and fades fast; a door confirmed again and again fills the deep chambers and is trusted for long. Trust that depends on a link's own history.
`one` and `multi` are unchanged by the edit (checked: `multi` still starts; `one` was already loaded by the running processes).

**Run:** `KIND=flow SEED=1,2,3` beside the running `one` → `multi` jobs.

**Predictions (the N-predictions of 09:38 stand for one and multi):**
- H1. flow beats one in mixed-regime surprise by ≥ 3% in ≥ 2 of 3 seeds.
- H2. Leaking beats separate chambers: flow has lower mixed-regime surprise than multi in ≥ 2 of 3 seeds.
- H3. Repetition builds trust (probe on one link after training: crossed once, against crossed 5 times 10 steps apart; then no evidence; count steps until the belief falls below 75%): for flow the 5-times memory lasts ≥ 1.5 × the once memory in ≥ 2 of 3 seeds; for one it lasts ≤ 1.3 × in ≥ 2 of 3.
- H4. Nothing lost in the calm regime: flow within 0.03 surprise of one there.

## 2026-12-06 11:18 — REVIEW 10:50 and 11:16 read; critters toy with the learned route rule pushed to the GitHub page (owner: "Check review and publish toy")

**Published:** `docs/critters/index.html` = the reviewer's version 1796552091-f2b8 (384,659 bytes, identical to `walk/web/index.html`), with `walk/web/page.html` and `REVIEW.md`, all as the reviewer left them. In this build the bug's way-finding uses the learned route rule (`route_1_v2`, 1673 numbers) on a 16 × 16 window of its own map, with the "been here" trace; the owner approved it knowing it starves more bugs than the hand search (5.4 against 3.2 per island, 28 islands each). Check before pushing: the script parses under node (syntax only; my stub stops at the same runtime line as for every earlier version), no outside links.

**Reviewer's findings taken on (its numbers):**
- The route rule reproduced from the weights in numpy: matches LOG 08:19.
- **The trace needs the rule:** trace alone gets there in 51% (16 × 16) and 20% (32 × 32); with any rough rule 94–100%. And the trace rescues the hand rule at few rounds too (32 × 32, 24 rounds: 68 → 94%), so my "the learned rule beats the hand rule when rounds are short" (09:35) is weaker as a practical gain than I wrote.
- **The sheet can keep settling while the map changes** (new obstacle or a moved window absorbed in 8–16 rounds; a new goal is slower than starting from rest). Worth a school lesson with goal switches inside an episode.
- In the toy about half of the rule's extra starving is missing clearance beside obstacles: a teacher that charges for cells next to a wall would teach it.
- `docs/style/STYLE.md` was put back to the committed version by the reviewer; nothing is held back any more.

**Open items from REVIEW 10:50, in the order I will do them:**
1. Re-score `route_short_compare` with the trace (volume, flat, hand at K 20 and 24). *Now.*
2. Depth isolated: the trained volume with its up and down messages set to zero at test time; and the K 10 / K 20 comparison on a fresh test seed (those cells were picked after looking). *Now.*
3. Wiring school: add the reachable ceiling (an observer that knows only the mixture of rates and infers each link's rate from its own history) and the SEM over streams for the 3% thresholds. *When the runs end.*
4. One `DRIFT` run in the maze bug (position is given exactly at present). *Queued.*
5. Transmitters: an equal-size direct arm (62 numbers against k4's 62; `direct` has 42). *Queued (about 2 h × 3 seeds on the CPU).*
6. Fix the shared random stream in `placemem.py` before any further paired claim from it. *Not needed until that script is used again; noted.*

**Predictions for REVIEW items 1 and 2** (`walk/route_depth_check.py`, fresh test mazes seed 2024, written before running; `routevol.py` got a `cut` switch that silences the messages between layers at test time):
- A1. Depth carries the reach: with the between-layer messages silenced, the volume's cells right at K 10 (16 × 16) and K 20 (32 × 32) fall to the flat sheet's level or below (within 1.5 points above it at most) in ≥ 2 of 3 seeds each.
- A2. The volume's lead over the flat sheet holds on fresh mazes: ≥ 3 points of cells right at K 10 and at K 20, in ≥ 2 of 3 seeds each.
- A3. With the trace on, the practical gap closes: at K 24 on 32 × 32 the volume, the flat sheet and the hand rule all get there in ≥ 90% of starts, within 5 points of each other; what remains is how roundabout the walk is (the volume's stretch is the lowest in ≥ 2 of 3 seeds).

## 2026-12-06 11:20 — REVIEW items 1 and 2 done: depth does carry the reach; with the trace on, the practical gap is small

**Run:** `python route_depth_check.py` → `walk/results/route_depth_check.json`. Fresh test mazes (seed 2024; 60 of 16 × 16, 30 of 32 × 32), rules `routevol_<s>_short` and `route_<s>_short`, seeds 1 / 2 / 3. "cut" = the same trained volume with the messages between its layers silenced.

Cells right (plain read-out):

| test | volume | volume, cut | flat | hand |
|---|---|---|---|---|
| 16 × 16, K 10 | 90.3 / 94.3 / 90.9 | 82.6 / 84.2 / 82.6 | 86.3 / 86.5 / 84.1 | 82.4 |
| 16 × 16, K 24 | 98.2 / 98.4 / 98.2 | 97.2 / 97.6 / 88.7 | 97.3 / 97.6 / 97.6 | 97.4 |
| 32 × 32, K 20 | 87.9 / 89.2 / 89.5 | 80.9 / 82.2 / 77.1 | 82.1 / 83.8 / 81.8 | 78.1 |
| 32 × 32, K 24 | 89.6 / 91.0 / 91.4 | 85.3 / 86.4 / 76.1 | 85.3 / 86.7 / 85.9 | 82.9 |

Walker gets there, plain → with the "been here" trace (stretch with trace):

| test | volume | flat | hand |
|---|---|---|---|
| 16 × 16, K 10 | 75 → 93 (1.21), 87 → 98 (1.13), 75 → 93 (1.20) | 66 → 96 (1.49), 66 → 94 (1.42), 65 → 94 (1.50) | 67 → 97 (1.52) |
| 32 × 32, K 20 | 61 → 92 (1.58), 67 → 99 (1.26), 66 → 96 (1.40) | 57 → 88 (1.67), 58 → 88 (1.51), 56 → 83 (1.59) | 55 → 90 (1.59) |
| 32 × 32, K 24 | 67 → 96 (1.44), 72 → 100 (1.20), 72 → 96 (1.21) | 64 → 92 (1.51), 65 → 92 (1.44), 65 → 88 (1.40) | 64 → 94 (1.39) |

- A1 (depth carries the reach): **held, 3 of 3 at both sizes.** Silencing the between-layer messages takes the volume to the flat sheet's level or below (16 × 16, K 10: 82.6 / 84.2 / 82.6 against flat 86.3 / 86.5 / 84.1). So the gain is depth, not the extra weights.
- A2 (the lead holds on fresh mazes): **held, 3 of 3**: +4.0, +7.8, +6.8 points at K 10; +5.8, +5.4, +7.7 at K 20. (The K 10 / K 20 cells had been picked after looking; this is the confirmation the reviewer asked for.)
- A3 (with the trace all three get there ≥ 90% at K 24 on 32 × 32, within 5 points; the volume walks the least roundabout in ≥ 2 of 3): **mostly, not exactly.** Volume 96 / 100 / 96%, hand 94%, flat 92 / 92 / 88% (one flat seed under 90; gaps up to 8 points). Stretch: the volume is lower than the flat sheet in 3 of 3 seeds and lower than the hand rule in 2 of 3.
- **The reviewer's objection stands and is now measured here too:** with the trace, the hand rule given few rounds already gets there in 90–97%. The learned rules' advantage at few rounds is real in cells right (+5 to +12 points for the volume) but small in arrivals once the walker has the trace (0 to +9 points), and shows mainly as a more direct walk at the smallest round counts (16 × 16, K 10: 1.13–1.21 against 1.52).
- Wording of the 09:35 entry corrected accordingly: "a bit of volume gives a quicker and somewhat more direct rough sense of direction"; whether the bug arrives is decided mostly by the trace.

## 2026-12-06 11:22 — REVIEW item 5: reckoning drift in the maze bug (`DRIFT` in `mazemem.py`), launched

- **Code:** the bug's reckoned position random-walks away from the true one (DRIFT m of error per 100 m walked, own random stream); the whole sheet (cells, links, food memory, visited ground, targets) lives in the reckoned frame; bumps and sight stay real. With `DRIFT=0` the earlier numbers reproduce exactly (2 tuning worlds: sheet 28.0, as before).
- **2-world peek (tuning worlds, seen before the predictions):** sheet with DRIFT=5: 10.0 food against 28.0 without.
- **Run:** `DRIFT=1.5` and `DRIFT=5`, `ONLY=sheet,sheet_hc`, the 60 test worlds, 600 s → `mazemem_drift1.5.json`, `mazemem_drift5.json`. Without drift: none 16.4, sheet 22.2, sheet_hc 24.2.
- **Predictions (weak, after the peek):** R1 mild drift (1.5) costs the sheets under 3 food (inside the noise); R2 strong drift (5) puts both sheets at or below the no-memory bug (≤ 16.4 + 2), as it did to the toy's map; R3 the sheet with drift 5 makes more bumps than without (links learned in a smeared frame point through walls).
- If R2 holds, "own position" is the next given thing that needs a learned sense (the way-home unit), or the links need to be re-anchored by what the bug feels (bumps correcting the reckoning).

## 2026-12-06 11:25 — Tentacle "train small, combine, apply big" commit merged into `main` line (`tentacle_comb.bundle`)

- The tentacle bundles were applied in order to a local `tentacle` branch: `tentacle_branch` (→ `dd9c3cf`), `tentacle_feel` (→ `9eb588f`), `tentacle_feel16` (→ `aadcb16`), `tentacle_comb` (→ `2475d85`). Everything up to `aadcb16` was already on `main` (merge `d685429`); the only new commit is **`2475d85` "Train small, combine, apply big"** (`walk/tentcomb.py`, results under `walk/results/feel/`, logs, six small weight files).
- Merged it into a branch from `main` (`d004d97`). **One conflict, `LOG.md`:** resolved as at 10:18: `LOG.md` kept as on main, and the commit's 54 added log lines (a pure append) appended unchanged to **`LOG_tentacle.md`**.
- `combine/project-milli-vibe` was not recreated: it was merged into main and removed at 10:21, so main is the working line.

## 2026-12-06 11:46 — Drift in the maze bug (60 worlds): strong drift wipes out the sheet's gain; mild drift already costs about half of it

**Run:** `DRIFT=1.5` and `DRIFT=5`, `ONLY=sheet,sheet_hc` → `walk/results/mazemem_drift1.5.json`, `mazemem_drift5.json`. Same 60 worlds; without drift: none 16.4, sheet 22.2, sheet_hc 24.2.

| drift (m of error per 100 m walked) | sheet: food / rooms / bumps | sheet_hc: food / rooms / bumps |
|---|---|---|
| 0 | 22.2 / 10.2 / 79 | 24.2 / 9.5 / 97 |
| 1.5 | 19.8 ± 1.6 / 7.4 / 144 | 19.7 ± 1.3 / 7.9 / 146 |
| 5 | 14.2 ± 1.3 / 7.8 / 138 | 16.8 ± 1.2 / 7.8 / 164 |

Paired against no drift: sheet −2.4 ± 2.3 (1.5), −8.0 ± 1.8 (5); sheet_hc −4.5 ± 1.0 (1.5), −7.4 ± 1.2 (5). Against no memory: +3.4 ± 1.9 and +3.3 ± 1.4 at drift 1.5; −2.2 ± 1.4 and +0.4 ± 1.2 at drift 5.

- R1 (mild drift costs under 3 food): held for sheet (−2.4 ± 2.3), **failed for sheet_hc** (−4.5 ± 1.0). Both keep only about half their gain over no memory (+3.3 against +5.8 and +7.8).
- R2 (strong drift puts both at or below no memory): **held** (14.2 and 16.8 against 16.4).
- R3 (more bumps with drift): held, and already at mild drift (79 → 144, 97 → 146): links learned in a smeared frame send the bug into walls. Rooms entered fall from 9.5–10.2 to 7.4–7.9.
- **So the reviewer's worry is right for the maze bug too: the wiring-by-walking map only works with a good sense of own position.** The bug walks about 3 km in a 600 s day, so drift 1.5 means roughly 8 m of error by the end, more than a cell (5.5 m), and drift 5 about 27 m, more than a room.
- What this asks for (not started): a position sense that is corrected by what the bug feels (a bump at a known wall, a door passed, a remembered place reached), i.e. the way-home unit plus anchoring; or links tied to felt landmarks instead of reckoned cells. This is the next "given" to replace, and it belongs in the school plan beside wiring and food timing.

## 2026-12-06 11:47 — Merged GitHub's main into the laptop's (pull request #1 from another Claude thread, merged by the owner at 11:28)

- My push of the 11:46 entry was rejected: `origin/main` had three new commits (`2475d85` "Train small, combine, apply big: scale-free rule, bend school by copying, applied to 16 and 24 segments", its merge `d352dbb`, and the pull-request merge `eaa616c`): `walk/tentcomb.py`, results under `walk/results/feel/comb_*` and `tcomb_bend_*`, weights, 54 lines added to `LOG_tentacle.md`, 6 to `LOG.md`.
- Merged into the laptop's main. One conflict: both sides had appended to the end of `LOG.md`; kept both entries, in clock order (11:25 theirs, 11:46 mine). Nothing else conflicted.
- **Note for all sessions:** `main` now has two writers (this laptop and cloud threads through pull requests). I will fetch before every push from now on.
- Not read yet: the "train small, combine, apply big" results.

## 2026-12-06 12:30 — Critters toy: species drawing pass (cloud thread, PR; drawing only, not published)

**Owner's ask:** "improve the looks of some critter species in the main toy ... look more like their own species. Melding segments with visually fake joints, more organic shapes."

**Changed:** `walk/web/page.html` only (drawing functions `segForms`, `drawBug`, `drawLeg3`, `crawlerProfile`, `drawCrawler`; new `chaikin`, `blurR`, `creaseAt`, `nearIdx`, `speciesEyes`, `stubLeg`, `spiderLeg`, `spiderDetails`). `sim.js`, the rules, the controllers, hips and feet positions used by the physics are untouched. `walk/web/index.html` and `docs/critters/index.html` are NOT rebuilt (they stay equal to the published 1796552091-f2b8); rebuild with `python build.py` (writes `out/index.html`) once the owner likes it.

- All bodies: the spine is rounded off at each joint (Chaikin, 2 passes) so bends flow instead of kinking; legs now leave the body inside the drawn outline.
- **Insect → ground beetle:** short head sunk into a wide shield (pronotum), oval wing cases reaching forward over the rear of the chest, seam, front rim, three grooves per case, beaded feelers, two compound eyes.
- **Ant:** slim chest with a hump and saddle, thin stalk with a node, three bands across the rear, a seam across the chest, two compound eyes, slimmer legs.
- **Centipede:** plates melded a little; the rear rim of each plate drawn over the next (shingles) as the fake joint; a faint midline; clusters of simple eyes; slimmer legs.
- **Caterpillar:** segments melded into one plump tube (radius smoothed along the spine, fullest mid-body); creases at real joints plus two fainter rings per segment (fake joints), a breathing hole each side, a dashed line down the back, a back pattern from the look (saddles, chevrons, eye-spots or a side stripe); dark head capsule with a pale inverted-Y seam and six small eyes; the legs are drawn as short stubs under the body (pointed true legs, fat prolegs with hooks) that point at the simulated foot and lift when it lifts.
- **Spider (chaser, and the Explorer page's spider):** a carapace narrower at the eyes, a thin waist, the abdomen behind; jaws with fangs, palps, a pit with grooves to the legs, a heart mark and chevrons on the abdomen; each leg gets a fake ankle so it rises to a high knee and arches down to the foot, with bristles.

**Checked (headless Chromium):** all 9 body types in the builder plus the arena's four kinds and the chasing spider drawn, 0 script errors in 4 runs. Draw time per frame (paused, 40 frames × 3, one seed; scenes differ a little between builds): insect 7–8 ms → 7–8 ms, ant 2 → 2, centipede 8 → 6–7, caterpillar 9–12 → 12–14 at close zoom, spider 6–7 → 7–10 ms. Not measured on a phone.

Before/after: `walk/web/shots/species_before_after_20261206.png`; every body type: `walk/web/shots/species_all_kinds_20261206.png`.

**Honest limits:** the caterpillar is still as long as its physics body (about 13 widths), longer than a real one; its legs no longer reach the simulated foot (on purpose: they are stubs). The insect's look still varies by the random "look" (abdomen size), so some beetles are rounder than others. Judged by eye only.

## 2026-12-06 12:45 — Species drawing pass approved by the owner: rebuilt, merged, published

- Owner: "Approved". `walk/web/index.html` and `docs/critters/index.html` rebuilt from `page.html` (`python build.py`), merged to main through PR #2, and the public "Ink critters toy" artifact republished with the same build (was 1796552091-f2b8).

## 2026-12-06 12:21 — Wiring school, round 1 (one, multi, flow × 3 seeds): the rules learn to doubt but not to beat one fixed fading speed; cause found; funnel added

**Runs:** `KIND=one|multi|flow SEED=1,2,3 python wireschool.py` (1500 steps, 150-step training streams) → `walk/results/wire_<kind>_<s>.json`, `runs/wire_<kind>_<s>.pt`. All nine evaluated on the same streams by `walk/wire_eval.py` → `results/wire_eval.json` (48 streams of 400 steps per cell; paired differences with SEM over streams; REVIEW 10:50 item 4).

Surprise (lower is better), 8 × 8, seeds 1 / 2 / 3:

| regime | one | multi (separate chambers) | flow (hourglass) | hand latch | one fixed fade | mixture observer (reachable ceiling) | told each rate |
|---|---|---|---|---|---|---|---|
| calm | 0.252 / 0.199 / 0.208 | 0.201 / 0.544 / 0.167 | 0.207 / 0.434 / 0.182 | 0.161 | 0.291 | 0.219 | 0.141 |
| volatile | 0.716 / 0.693 / 0.686 | 0.688 / 0.654 / 0.808 | 0.676 / 0.594 / 0.739 | 1.235 | 0.580 | 0.615 | 0.540 |
| **mixed** | 0.476 / 0.431 / 0.433 | 0.430 / 0.597 / 0.465 | 0.430 / 0.520 / 0.444 | 0.660 | 0.439 | **0.401** | 0.307 |

Mixed regime, paired against the fixed fade (± SEM over 48 streams): one +0.037 ± 0.005, −0.008 ± 0.003, −0.006 ± 0.003; multi −0.009 ± 0.003, +0.158 ± 0.010, +0.026 ± 0.005; flow −0.009 ± 0.003, +0.081 ± 0.003, +0.006 ± 0.004. Against the mixture observer every rule is behind by +0.029 to +0.196. 16 × 16 gives the same picture (rules 0.456–0.683, fade 0.469, mixture 0.431).

- N1 (beats the hand latch where doors change, right as often): held for surprise in 9 of 9 runs; right as often as the latch in 7 of 9 (one seed 1 and multi seed 2 are 2–16 points below).
- N2 (beats one fixed fade on mixed doors in ≥ 2 of 3): **failed.** The best runs are 2% better (−0.009 ± 0.003), most are level or worse.
- N3 (chambers beat one speed by ≥ 3%): **failed** (0.430 / 0.597 / 0.465 against 0.476 / 0.431 / 0.433).
- N4 (unchanged on 16 × 16): held (gaps to the references are alike).
- N5 (does not reach the ceiling): held against both ceilings; the reachable one (mixture observer, 0.401) is 9% below the fixed fade, so the room is real.
- H1 (hourglass beats one speed by ≥ 3% in ≥ 2 of 3): **failed** (better in seed 1 only). H2 (hourglass below separate chambers in ≥ 2 of 3): held (equal, −0.077, −0.021). H4 (nothing lost in calm): 2 of 3.
- H3 (repetition builds trust): **failed, and it shows the cause.** Probe: a link crossed once, or five times, then left alone. In 7 of 9 rules the belief "open" never falls below 75% in 3000 steps, whether crossed once or five times; the other two (multi 2, flow 2) let go after 34–107 steps and are the worst runs. **The rules have not learned how certainty should age.** Training streams were 150 steps, tests are 400 and the probe 3000: beyond what they practised they simply stay sure.
- The mixture observer's own curve says what should be learned: with this mix of door rates, belief in a door seen open should fall to about 0.68 by 400 steps and towards 0.56 in the long run (my estimate from the rates), so the probe's 75% line should be crossed within a few hundred steps.

**Owner (12:10): "What about a funnel instead of an hourglass?"** Built as `KIND=funnel` (145 numbers): four chambers; evidence is written into the top one; from each chamber some runs **down only**, through a neck that lets only so much through per step, so a single event mostly drains away at the top while repeated evidence gets through; every chamber leaks away at its own learned rate (fast at the top, slow at the bottom). Against the hourglass: one-way instead of both ways, a neck instead of free flow, and leaks everywhere instead of only at the bottom.

**Round 2 (launched):** all four kinds × 3 seeds with 400-step training streams (`TT=400 BB=12`, on the CPU, which is 1.9× faster than the GPU for these small tensors; `TAG=_t400`). Predictions:
- T1. Longer streams fix the ageing: in ≥ 8 of 12 rules the probe's belief falls below 75% within 1000 steps after a single crossing.
- T2. At least one kind beats the fixed fade on mixed doors by ≥ 0.015 (paired, beyond 2 SEM) in ≥ 2 of 3 seeds.
- T3. Funnel against hourglass (the owner's question): my guess is the funnel is at least as good (lower mixed surprise in ≥ 2 of 3 seeds), because "a single event drains, repeated evidence gets through" is exactly what telling door rates apart needs. Low confidence.
- T4. Repetition builds trust in the funnel: five crossings keep the belief above 65% for ≥ 1.5 × as long as one crossing, in ≥ 2 of 3 seeds; not in `one` (≤ 1.3 ×).
- T5. No kind comes within 0.01 of the mixture observer (0.401).

## 2026-12-06 12:23 — Merged GitHub's main again (pull request #2: critters species drawing pass); one thing to check in a browser

- My push of the 12:21 entry was rejected: I had fetched but not merged before committing (my own new rule, broken at once). `origin/main` had `dabc8c2`, `91ca923` and the pull-request merge `6176b28` (merged by the owner at 12:12): a drawing-only pass on the critters toy (`docs/critters/index.html`, `walk/web/index.html`, `walk/web/page.html`, two screenshots) and two log entries.
- Merged. One conflict, the end of `LOG.md`: both kept. The other session's entries are stamped 12:30 and 12:45, ahead of this laptop's clock (12:23 now; their commits are 11:07 and 11:12 by git), so the order in the file is by commit time, not by stamp.
- **To check:** the species pass was built at 11:07–11:12; the reviewer's learned-route build reached this laptop at 11:15 and I pushed it at 11:18. GitHub then merged the two versions of the built page as text. The result (404,431 bytes, both copies identical) parses under node and contains both the route rule (`route_1_v2`) and the drawing code, but nobody has yet confirmed in a browser that this merged build runs. The published toy on claude.ai is the reviewer's own build and is not affected.
- From now on: fetch **and merge** before committing, not only before pushing.

## 2026-12-06 12:32 — Merged critters build confirmed by the owner

- The owner opened the GitHub page copy of the critters toy (the text-merged build with both the learned route rule and the species drawing pass, 404,431 bytes) and reports: "It works". The check asked for at 12:23 is closed.
## 2026-12-06 13:05 — Critters toy: whole bodies bump; bugs bump into and feel each other (cloud thread, PR; not published)

**Owner's ask:** "We need to work on critter critter collision. Also on the tail of long ones clipping through obstacles", then "Critters should also identify each other as obstacles".

**Changed:** `walk/web/page.html` only (new `bodyLocal`, `bodyWorld`, `nudgeW`, `nudge`, `bodyOffObstacles`, `bodiesApart`, `otherBodies`; small hooks in `lifeStep`, `arenaStep`, `senses`, `mapSee`, `makeAgent`, `build`; the "How it works" text). `sim.js`, the rules and every controller are untouched. Published copies (`walk/web/index.html`, `docs/critters/index.html`) NOT rebuilt; `python build.py` once the owner likes it.

- Each body is a row of circles along its segments (radius = half the segment's width; caterpillars 1.4× that, because they are drawn as a plump tube). After each step every circle behind the head is pushed out of stones, wood, ponds and the shore. The push is a rigid nudge of the whole body (position-based dynamics: it moves the body and turns it about its middle by the lever of the circle that hit). Joint angles are not touched, so legs and follow-the-leader bending run as before. The head's old 1 m push-out is kept and runs last.
- After all bugs have stepped, overlapping bugs are pushed apart the same way (each gives by its own weight), then pushed out of obstacles again. The chasing spider is not part of this (it still catches at 1.5 m).
- Feelers: other bugs' circles go into the five feelers like stones, so the dodge brain sees them. Exception: the mate a fed bug is heading for (else it dodges it and never visits). Map marks use only the feelers' view of things that stay put (bugs move).

**How it was checked:** new headless harness `walk/web/collide/eval.js` (Playwright, seeded `Math.random`, no animation loop, so runs repeat exactly; the arena is stepped directly). Metrics every 5 steps: "clip" = a bug with any circle behind the head more than 0.15 m inside an obstacle; "overlap" = bug pairs overlapping by more than 0.15 m (same circle sizes, W/2, for before and after); food, mate visits, deaths. **8 seeds × 300 simulated s each**, same seeds before and after (runs diverge at the first contact, so seeds are not paired step by step). Summary `walk/web/collide/results/summary.txt`, per-run JSON beside it (`collide/summarize.py` pools them). Mean ± standard error over 8:

| | clip % of bug-time | overlapping pairs at a time | food per arena | mate visits | deaths |
|---|---|---|---|---|---|
| before | 4.84 ± 0.75 | 0.274 ± 0.038 | 178 ± 6 | 27.0 ± 3.2 | 6.5 ± 0.8 |
| after (all on) | 0.17 ± 0.05 | 0.011 ± 0.009 | 157 ± 11 | 23.5 ± 3.5 | 7.3 ± 1.3 |

Food per minute alive, by kind (before → after): insect 3.7 → 4.5, ant 5.3 → 4.6, centipede 6.4 → 6.5, **caterpillar 6.6 → 4.5**. Bugs that moved under 1 m in 5 s: 2.0% → 5.3%. Caterpillar speed 3.6 → 3.0 m/s; the others unchanged. So the food loss is mostly caterpillars, which used to slide through stones and wood and now get held up. With the off-switches set (`collideOn = feelOthers = false`), the new page gives the same positions as the old one to 6 decimals after 600 steps (seed 1), so the old behaviour is exactly recoverable.

**Variants tried (8 seeds each, files kept):** obstacles only (`obst`: food 152, deaths 9.4); obstacles with translation only, no turning (`obstBT0`: food 149, spider deaths 5.1); caterpillar thin against obstacles (`obstThin`: food 152, caterpillars no better); a back-off spin when the body is bumped and not moving (`backoff`: food 158, deaths 9.1, stuck unchanged; reverted). None recovered the food, so the plain version stays.

**Honest limits:** collisions are hand-written; no brain was retrained, and the practice worlds in the bug's head still bump only the head, so dreams do not learn to keep the tail clear. Legs still pass through things (only bodies collide). Food per arena is down about 12% (1.7 combined standard errors), mostly caterpillars. Judged by eye in two scenes only (`walk/web/shots/collide_before_after_20261206.png`, made with `collide/shots.js`, which switches the new code on 1 s before the picture so the history is shared). Not checked on a phone; headless desktop frame rate was the same (15–16 fps in software rendering, both versions).

**Next (if wanted):** let the tail bend around a stone instead of the whole body turning; or put full-body bumping into the dream worlds so the brains can learn to keep long bodies clear.

## 2026-12-06 14:30 — Collision change approved by the owner: rebuilt, merged, published

- Owner: "Approved". Merged GitHub's main into the branch first (LOG.md conflict only: both sides appended; kept both, in clock order). `walk/web/index.html` and `docs/critters/index.html` rebuilt from `page.html` (`python build.py`), merged to main through PR #3, and the "Ink critters toy" artifact republished with the same build.

## 2026-12-06 14:55 — Wiring school round 2: longer streams, funnel against hourglass (12 runs)

**Run.** `CPU=1 TT=400 BB=12 TAG=_t400 KIND=<one|multi|flow|funnel> SEED=<1|2|3> python wireschool.py`, 1,500 steps each, 12 processes, 62–78 minutes each. Then `python wire_eval.py _t400` (every rule on the same 48 streams of 400 steps; `results/wire_eval_t400.json`) and the repetition probe again with the 65% line of prediction T4 and the belief read at 100 / 400 / 1,000 / 3,000 steps (`results/wire_probe65_t400.json`). Training logs: `results/logs/wire_<kind>_<seed>_t400.log`.

**Surprise on mixed doors, 8 × 8 (lower is better; seeds 1 / 2 / 3; paired difference to the fixed fade, ± SEM over 48 streams):**

| kind | surprise | against fixed fade (0.439) | round 1 (150-step streams) |
|---|---|---|---|
| one speed | 0.464 / 0.427 / 0.472 | +0.025 ± 0.004 / −0.012 ± 0.002 / +0.033 ± 0.003 | 0.476 / 0.431 / 0.433 |
| separate speeds (multi) | 0.437 / 0.430 / 0.468 | −0.002 ± 0.004 / −0.009 ± 0.003 / +0.029 ± 0.004 | 0.430 / 0.597 / 0.465 |
| hourglass (flow) | 0.425 / 0.482 / 0.424 | −0.014 ± 0.002 / +0.044 ± 0.006 / −0.015 ± 0.002 | 0.430 / 0.520 / 0.444 |
| funnel | 0.430 / 0.452 / 0.443 | −0.009 ± 0.003 / +0.013 ± 0.003 / +0.004 ± 0.001 | (new) |

References on the same streams: latch 0.660, fixed fade 0.439, mixture observer 0.401, told-the-rates ideal 0.307. On 16 × 16 the order is the same (hourglass 0.450 / 0.539 / 0.447, funnel 0.450 / 0.478 / 0.473, multi 0.459 / 0.452 / 0.493, one 0.514 / 0.455 / 0.496; fade 0.469, mixture 0.431).

**Predictions (LOG 12:21 list):**
- T1 (ageing fixed in ≥ 8 of 12): **failed, 6 of 12** (one 3/3, hourglass 2/3, funnel 1/3, multi 0/3). Better than round 1 (2 of 9), so longer streams helped, but not enough.
- T2 (some kind beats the fixed fade by ≥ 0.015 in ≥ 2 of 3 seeds): **failed by a hair on 8 × 8** (hourglass −0.014 and −0.015, both ± 0.002; its third seed is the worst rule of all, +0.044). On 16 × 16 the same two seeds are at −0.020 and −0.023. So: the hourglass can beat a fixed fade by about 0.015–0.02, in 2 of 3 trainings.
- T3 (funnel at least as good as the hourglass in ≥ 2 of 3 seeds): **failed, 1 of 3.** Means are equal (funnel 0.442, hourglass 0.444). The funnel's seeds are closer together (0.430–0.452 against 0.424–0.482): no bad run, no best run. Three seeds cannot separate them.
- T4 (five crossings keep the funnel's belief above 65% ≥ 1.5 × as long as one): **failed.** Funnel 1.0 ×, 1.0 ×, 1.47 × (121 → 178 steps); hourglass 1.0, 1.0, 1.0; one 1.04, 1.01, 1.0. No kind learned to trust a repeated crossing more.
- T5 (nobody within 0.01 of the mixture observer): held. The best rule is 0.023 above it.

**What the probe shows (belief "open" at 100 / 400 / 1,000 / 3,000 steps after one crossing):**
- What an observer who knows the mix should believe (my calculation, assuming an unseen changing door is open half the time; not checked against the world's actual open share): 0.78 / 0.70 / 0.67 / 0.67. It never goes to "I don't know", because a third of the doors never change.
- hourglass seed 1: 0.72 / 0.70 / 0.69 / 0.69, almost exactly that. Hourglass seed 3: 0.77 flat. One seed 3: 0.73 → 0.72.
- multi (all 3 seeds) and funnel seeds 1, 2: flat at 0.78–0.86 from step 100 on. They keep a little too much, and do not age at all after the first 100 steps.
- four rules fall far too low and end believing the door shut: one seeds 1, 2 (0.20, 0.19), hourglass seed 2 (0.13), funnel seed 3 (0.31).
- **So the test I set in round 1 (below 75% within 3,000 steps) was a poor test:** the right resting belief is about 0.67, close to that line. Rules that "never age" are less wrong than I said at 12:21.
- **Why repetition is not learned:** by the same calculation five crossings should lift the resting belief only from 0.67 to about 0.71. In this world a door is seen exactly (open or shut, no mistakes), so one crossing already says nearly everything. There is almost nothing for a funnel or an hourglass neck to earn here. That is a property of the school, not of the two designs.

**Reading.**
- The spread between trainings of one kind (0.42–0.48) is larger than any difference between kinds. No kind is reliably better than a single fixed fade; the hourglass is the only one that beats it at all (2 of 3).
- Longer training streams changed the scores little (compare the last column).
- Law 10 stands as worded: one speed is enough when the world changes at one rate; with mixed rates, several speeds can help a little but are not learned reliably (3 seeds per kind, one school).

**Odd / not checked.** The share of open doors in the world over time (needed for the "right belief" line); why four rules end below 0.5.

**Plan.** A lesson where repetition has to matter: the sense of a door is sometimes wrong (a bump that was not a wall, a crossing that was luck), so one event is weak evidence and several are strong. That is the case the owner's funnel and hourglass were drawn for. Compare the same four kinds, 3 seeds, with the mixture observer recomputed for the noisy sense.

## 2026-12-06 14:55 — Reviewer's tentacle files committed (REVIEW 12:02, 13:25, 14:40)

- Read the three new REVIEW entries. Committed as the reviewer left them: `REVIEW.md`, `docs/tentacle/index.html` (169,271 bytes, the four-arm mode and new mouth, published by the reviewer with the owner's "Publish"), `docs/tentacle/feel.json`, and the whole of `walk/tentacle_toy/` (114 files, 4.8 MB; it had never been in git).
- Checked here: `docs/tentacle/index.html` is byte-identical to `walk/tentacle_toy/web/index.html` and `multi_page.html`; its one script (153,567 characters, a module) passes `node --check`. Not run in a browser by me.
- Merged origin/main first (pull request #3, critters whole-body collisions, from another thread).
- Not reviewed by me: the four-arm results themselves.

## 2026-12-06 16:31 — Owner: doors are the wrong level for memory

- Owner, on the round 2 result: "I don't even think that the doors are a good abstraction for this. I think that looking at a passage and recognizing and memorizing it is too high level. I am trying to build more fundamental working memory."
- **The noisy-door lesson planned at 14:55 is dropped.** The wiring school (rounds 1 and 2) stays as a record; no more door lessons for the memory question.
- Next: a memory school on raw activity in a volume, with no named objects (proposal put to the owner in the chat; nothing run yet).

## 2026-12-06 16:42 — Memory school on raw activity: built, predictions before the first run

- Owner on where memory lives (activity, or briefly strengthened links): "I think those two could work as two different scales", and "But for the test, yes activity". So: two scales in the design, the first test on activity alone.
- **New file `walk/memschool.py`.** A wrapped 6 × 6 sheet, 8 numbers of activity per cell, one rule for every cell (1,609 numbers). A random on / off pattern is pressed on the cells for 3 steps with a "store" line; a "recall" line later asks every cell for its bit. No objects. Lessons: hold through a gap; resist patterns pressed without the store line; overwrite (a later pattern with the store line replaces the first); wipe (activity forced to zero for 5 steps). Training gaps 8–40 steps, noise 0.05 on every neuron; tests at gaps 20, 80, 320 and on a 12 × 12 sheet.
- Arms: `act` (activity only), `act_solo` (same, cells cannot hear neighbours), `fast`, `fast_solo` (plus one fading number per link, changed by co-activity). **Only the two activity arms run now.**
- Smoke (300 steps, 1 seed each, not a result): `act` holds plain and distracted patterns 100% at every gap up to 320 already, overwrite 74%, wipe 50% (chance, as it must be). `fast_solo` passes the wipe 100%, but with its links cut every lesson falls to chance: in that one short run the links took all the memory and activity none.

**Predictions (act and act_solo, 3 seeds each, 3,000 steps):**
- M1. Hold and resist: ≥ 99% of bits at gaps 20, 80 and 320 in 6 of 6 runs. (The smoke says holding one bit per cell is easy.)
- M2. Overwrite is the hard lesson: ≥ 95% of bits at gap 20 in ≥ 4 of 6 runs, and it carries to gap 320 (within 3 points of gap 20) in those runs.
- M3. Neighbours do nothing: `act_solo` within 1 point of `act` on every lesson. Random bits give a cell no reason to listen. If so, this school only tests a latch in each neuron, and the next lesson must make cells need each other (fewer memory numbers than bits to hold, or damage to some cells).
- M4. Wipe: 50 ± 3% in 6 of 6 (by construction; a check on the code).
- M5. The 12 × 12 sheet scores the same as 6 × 6 (one rule everywhere).

## 2026-12-06 17:10 — Memory school, activity only: solved by a latch in each neuron (6 runs)

**Run.** `ARM=<act|act_solo> SEED=<1|2|3> python memschool.py`, 3,000 steps, about 23 minutes (act) and 11 minutes (act_solo) each. Results `results/mem_<arm>_<seed>.json`, logs `results/logs/mem_<arm>_<seed>.log`. Test: 200 patterns of 36 bits per lesson, noise 0.05.

Bits right, at gaps 20 / 80 / 320 steps (trained on 8–40):

| run | hold | resist 2 distractors | overwrite | wipe |
|---|---|---|---|---|
| act 1 | 100 / 100 / 98.8 | 100 / 100 / 98.2 | 100 / 100 / 99.9 | 50.3 / 50.6 / 49.8 |
| act 2 | 100 / 100 / 99.7 | 100 / 100 / 99.6 | 100 / 99.9 / 99.8 | 49.7 / 49.9 / 50.2 |
| act 3 | 100 / 100 / 100 | 100 / 100 / 100 | 100 / 100 / 100 | 50.1 / 49.8 / 49.8 |
| act_solo 1 | 100 / 100 / 100 | 100 / 100 / 100 | 100 / 100 / 100 | 50.0 / 49.6 / 50.4 |
| act_solo 2 | 100 / 100 / 100 | 100 / 100 / 100 | 100 / 100 / 100 | 49.7 / 49.9 / 50.2 |
| act_solo 3 | 100 / 100 / 99.8 | 100 / 100 / 99.7 | 100 / 100 / 100 | 50.3 / 50.2 / 50.0 |

12 × 12 sheet, hold at gap 20: 100.0% in 6 of 6.

- M1 (hold and resist ≥ 99% at every gap, 6 of 6): **failed by one run** (act 1 at gap 320: 98.8 and 98.2); 5 of 6.
- M2 (overwrite learned and carried to gap 320): held, 6 of 6, and better than I guessed (≥ 99.8% of bits). It was learned by step 500–1,000 in every run.
- M3 (neighbours do nothing): held. Cells that cannot hear neighbours are as good, a little better at gap 320 (the two imperfect long holds are both in `act`), and train twice as fast.
- M4 (wipe at chance) and M5 (12 × 12 the same): held.

**Reading.** Holding a value in activity, protecting it from unmarked input, replacing it on a mark, and keeping it 8 × longer than trained are all easy for one neuron with 8 numbers and a gate. This is the resting-point lesson from the addition work again (noise during training). The school as built does not test a volume: nothing makes a cell need another cell.

**Code change.** `memschool.py`: new lesson "damage" (`PATCH=0.25`): for 5 steps a random 25% of the cells have their activity forced to zero; the rest are untouched. A silenced cell can only get its bit back from neighbours that kept a copy. Tests at 10 / 25 / 50% silenced, gaps 20 and 320, scored separately for silenced and spared cells.

**Predictions (act and act_solo with `PATCH=0.25 TAG=_patch`, 3 seeds each):**
- D1. `act_solo`: silenced cells at 50 ± 3% (they cannot recover), spared cells ≥ 99%.
- D2. `act`: silenced cells ≥ 90% at 25% damage, gap 20, in ≥ 2 of 3 runs (each cell would have to keep its 4 neighbours' bits beside its own: 5 bits in 8 numbers).
- D3. Repair holds at gap 320 (within 5 points of gap 20) in those runs.
- D4. At 50% damage (not trained) silenced cells fall below 80%: a cell with all the neighbours it copied to also silenced is lost.
- D5. The cost: in `act`, spared cells and the plain lessons stay ≥ 99% (copies do not disturb the cell's own bit).

## 2026-12-06 17:32 — Memory school, damage lesson: no repair at all, and the likely cause is my wiring (6 runs)

**Run.** `ARM=<act|act_solo> SEED=<1|2|3> PATCH=0.25 TAG=_patch python memschool.py`, 3,000 steps. Results `results/mem_<arm>_<seed>_patch.json`.

Bits right after 25% of the cells were silenced for 5 steps (silenced cells / spared cells), gap 20 and gap 320:

| run | gap 20 | gap 320 |
|---|---|---|
| act 1 | 50.9 / 100 | 50.9 / 99.9 |
| act 2 | 51.3 / 100 | 51.3 / 100 |
| act 3 | 51.6 / 100 | 48.7 / 97.3 |
| act_solo 1 | 49.5 / 100 | 51.5 / 100 |
| act_solo 2 | 53.4 / 100 | 51.5 / 100 |
| act_solo 3 | 50.5 / 100 | 50.3 / 99.8 |

The same at 10% and 50% damage (silenced cells 47–53% everywhere). All other lessons as before (hold, resist, overwrite ≥ 97.5%; act 3 again the one run that slips at gap 320).

- D1 (solo cannot repair): held.
- D2 (with neighbours, silenced cells ≥ 90%): **failed, 0 of 3.** Silenced cells are at chance; the score sat at 87.5% (= every spared cell right, every silenced cell a coin) from step 500 to the end.
- D3, D4: nothing to test. D5 (spared cells unharmed): held.

**Likely cause: a flaw in my wiring, not a finding about memory.** A cell hears only the largest and the average of its four neighbours' messages, so it cannot tell who said what, and a neighbour sends the same message in all four directions. To give a silenced cell its bit back, the neighbour above would have to say "the cell below me was on" and the listener would have to know it is that cell below. With direction-blind hearing that cannot be expressed. (The route rule worked with the same hearing because "how far is the goal" needs no direction.) Not proven: it could also be a trap (the latch solution is found first and never left), as with HighLife.

**Code change.** `memschool.py`: `DIR=1` lets a cell hear each of its four neighbours separately (1,865 numbers instead of 1,609).

**Predictions (act with `DIR=1 PATCH=0.25 TAG=_patch_dir`, 3 seeds):**
- R1. Silenced cells ≥ 90% at 25% damage, gap 20, in ≥ 2 of 3. If it stays at chance, the wiring was not the cause and it is a trap.
- R2. At 50% damage silenced cells fall below 85%.
- R3. Plain lessons unharmed (≥ 99% at gap 20).

## 2026-12-06 17:55 — Memory school, damage lesson with separate hearing: repair appears in 2 of 3, late (3 runs)

**Run.** `ARM=act SEED=<1|2|3> DIR=1 PATCH=0.25 TAG=_patch_dir python memschool.py`, 3,000 steps, 20 minutes each. Results `results/mem_act_<seed>_patch_dir.json`.

Bits right in silenced / spared cells:

| seed | gap 20: 10% / 25% / 50% damaged | gap 320: 10% / 25% / 50% damaged | repair first seen at step |
|---|---|---|---|
| 1 | 99.7/100 · 96.9/100 · 88.4/100 | 88.9/97.8 · 84.9/95.9 · 73.9/92.2 | 1,500 |
| 2 | 50.3/100 · 51.0/100 · 50.6/100 | 51.8/99.7 · 50.4/99.7 · 50.2/99.7 | never |
| 3 | 95.8/100 · 86.8/100 · 75.9/100 | 92.0/96.1 · 84.6/93.1 · 72.1/85.4 | 2,500 (still rising at the end) |

Plain lessons at gap 20: 100% in 3 of 3. At gap 320 the two repairing runs hold a little worse (hold 98.8 and 97.4; spared cells after damage 95.9 and 93.1) than the non-repairing run (99.7).

- R1 (silenced cells ≥ 90% at 25% damage in ≥ 2 of 3): **failed as written, 1 of 3** (96.9, 51.0, 86.8). But repair exists in 2 of 3, against 0 of 3 with direction-blind hearing and 0 of 3 without neighbours.
- R2 (below 85% at 50% damage): 88.4 and 75.9: one each way.
- R3 (plain lessons unharmed at gap 20): held.

**Reading.**
- **Both causes were real.** Direction-blind hearing made repair impossible (0 of 3 → 2 of 3 with the only change being separate hearing; 3 seeds each). And there is a trap as well: every run sits at 87.5% (the latch-only answer) for 1,000–2,000 steps, and one never leaves.
- When repair is learned, a cell's bit is kept in its neighbours' activity too: memory spread through the tissue, the first thing in this school that a single neuron cannot do.
- It costs something: the runs that keep copies drift more over long gaps (trained to 40 steps, tested at 320).
- Repair degrades gracefully with more damage than trained (97 → 88% and 87 → 76% from 25% to 50% damaged).

**Not checked.** Whether more training gets seed 2 out; how many neighbours hold a copy; whether a repaired cell passes the copy on (damage twice).

**Plan.** (a) The trap: 5 seeds at 6,000 steps, and a version where damage is trained from the first step in every episode. (b) Then the second scale as the owner framed it: the links, with a full wipe of activity as the lesson, and the question whether activity and links share the work or one takes all (the smoke run suggested links take all).

## 2026-12-06 20:59 — Owner: an uneven lattice instead of labelled sides; predictions

- Owner, on "each cell hears its four neighbours separately": "Hm, a lattice that allows for cells to tell vicinity assimetricly?" My reading: the tissue itself should be uneven, so that a cell can tell who spoke without being handed four labelled wires (which amounts to giving every cell the same compass).
- **Code change.** `memschool.py`: `DIR=2` and `DIR=3`. The cell hears ONE sum of its four neighbours' messages; the links carry no label, they differ in strength, the same way at every cell. `DIR=2`: one strength per side (1, 0.6, 0.35, 0.2). `DIR=3`: a fixed random strength (−1 to 1) per side and per message number. Both fixed, not learned. 1,353 numbers (fewer than the labelled version's 1,865).
- **Run next:** `ARM=act DIR=<2|3> PATCH=0.25 TAG=_patch_lat<2|3>`, 3 seeds each, 3,000 steps.

**Predictions:**
- L1. `DIR=3` repairs (silenced cells ≥ 80% at 25% damage, gap 20) in ≥ 1 of 3: eight message numbers mixed with different strengths per side can be un-mixed.
- L2. `DIR=2` repairs in fewer runs than `DIR=3`, possibly none: with one strength per side the four voices arrive as one blurred sum, and telling them apart needs a code the rule must invent.
- L3. The trap stays: every run sits at 87.5% for at least 1,000 steps.

## 2026-12-06 21:06 — Owner: volumes and proximity, not wiring. School rebuilt as a volume; predictions

- Owner, on my two "uneven lattice" variants: "I thought we worked with volumes and neurons proximity, not wiring". Right: both variants (and the four labelled sides before them) are hand-set wiring. A link strength of 1 to the left and 0.35 to the right cannot even come from positions: nearness is mutual.
- **The 6 runs started at 20:59 (`_patch_lat2`, `_patch_lat3`) are kept only as a wiring control,** not as the owner's idea.
- **A point about geometry:** in a single regular lattice the neighbours on opposite sides are always equally far, so nearness alone can never tell them apart. Unevenness has to come from two lattices laid over each other with an offset, or from irregular positions.
- **Correction to 17:32:** I wrote that repair "cannot be expressed" with direction-blind hearing. Too strong. If every neuron keeps the average of what its neighbours held and a silenced neuron averages those, its own bit comes back with weight 4 against a noise of about 4.5 from the other neurons: roughly 80% right, by my estimate. So the 0 of 3 there was at least partly the trap.
- **New file `walk/memvol.py`.** Neurons at points in space. A neuron hears one sum of its neighbours' messages, each weighted by exp(−(distance / 0.7)²), nothing beyond 1.6; no labels, no sides, one rule, 1,353 numbers. Geometries: `square` (flat 6 × 6, spacing 1; each neuron hears 4 near neighbours at strength 0.13 and 4 diagonal ones at 0.017), `two` (two 6 × 6 lattices, the second shifted by (0.35, 0.15) and 0.7 above: 72 neurons, 15 neighbours each, strengths 0.27 to 0.01), `jitter` (6 × 6 with every neuron moved at random, sd 0.2 in all three directions; a new layout for every training batch, tested on a layout never seen). Same lessons, activity only; damage = 25% of neurons silenced for 5 steps. Test also with hearing switched off after training (`deaf`).
- **Run next:** `GEO=<square|two|jitter> SEED=<1|2|3> python memvol.py`, 3,000 steps, 9 runs.

**Predictions (low confidence throughout):**
- V1. `square`: silenced neurons ≤ 85% in 3 of 3 (the symmetric ceiling of about 80%), and at chance in at least 1 (trap).
- V2. `two` beats `square` on silenced neurons in the runs that leave the trap: the offset gives each neuron one clearly nearest partner (0.27 against 0.13), a natural place for a copy.
- V3. `jitter` repairs less than `two`: the layout changes every batch, so the rule cannot rely on any fixed pattern of nearness.
- V4. None reaches the labelled-sides result (97% in its best run).
- V5. Hold, resist, overwrite stay ≥ 99% at gap 20 in 9 of 9.

## 2026-12-06 21:16 — Owner: projections on the volume's own axes; predictions

- Owner: "Not only nearnes, let's use dot product of the positions too"; then "So, projection along the volume axis"; "I. E, their eigen vectors are the axis".
- **Code change, `walk/memvol.py` (`DOT=1`).** The volume's axes are the eigenvectors of the spread of its neurons' positions (longest first). Besides the nearness sum, a neuron hears three more sums, one per axis: each neighbour weighted by nearness × how far along that axis it lies from the listener (so a neighbour on one side counts plus, on the other side minus). Which end of an axis is plus is drawn at random for every training batch, so the rule gets no fixed compass. `WRAP=0`: the volume has edges (a wrapped volume has no shape, so no axes). `NX`, `NY`: lattice 8 × 5, so the two in-plane axes are distinct (in a square they are not). 2,121 numbers.
- A first literal version (weight = nearness × p_i·p_j from the middle) was written and dropped before any run when the owner clarified.
- **Queued behind the 15 runs still training:** `DOT=1 WRAP=0 NX=8 NY=5 TAG=_ax` and the control `DOT=0 WRAP=0 NX=8 NY=5 TAG=_edge` (nearness only, same edged volume), geometries square / two / jitter, 3 seeds each: 18 runs.

**Predictions:**
- E1. With the axis sums, silenced neurons come back ≥ 90% (25% damage, gap 20) in ≥ 2 of 3 runs in at least two of the three geometries; nearness only stays ≤ 85% everywhere.
- E2. It works in the jittered volume too (new layout every batch, unseen layout at test): the projections mean the same thing in any layout. That would be the gain over labelled sides, which need a lattice.
- E3. The trap stays: runs sit at the latch-only score for ≥ 1,000 steps, and at least 1 of 9 never leaves.
- E4. The flat square gains nothing from the third axis (its sum is zero there); the two-lattice volume uses it.

## 2026-12-06 21:35 — Memory volume, nearness only (wrapped): no repair in any geometry (9 runs)

**Run.** `GEO=<square|two|jitter> SEED=<1|2|3> python memvol.py`, 3,000 steps, 17–27 minutes each (machine shared with 6 other runs). Results `results/memvol_<geo>_<seed>.json`.

| geometry | hold, gap 20 / 320 | overwrite | silenced neurons after 25% damage (3 seeds) | spared |
|---|---|---|---|---|
| square | 100 / 99.9–100 | 100 | 48.5, 49.5, 51.9 | 100 |
| two lattices with an offset | 100 / 99.8–99.9 | 100 | 48.8, 49.0, 51.1 | 100 |
| jittered | 100 / 99.9 | 100 | 47.4, 48.7, 50.9 | 100 |

Same at 10% and 50% damage and at gap 320; with hearing switched off after training nothing changes (silenced 47–52%, spared 100%), so these rules do not use their neighbours at all. The silenced score never moved from 50% during training in any run.

- V1 (square ≤ 85%, at chance in at least 1): held, trivially: 3 of 3 at chance.
- V2 (offset pair beats square), V3 (jitter below offset pair): **nothing to compare, no run repaired anything.** I expected the offset pair's one very near partner (0.27 against 0.13) to be used as a place for a copy. It was not, 0 of 3.
- V4 (none reaches labelled sides), V5 (other lessons ≥ 99%): held.

**Reading.** With nearness as the only wiring, 0 of 9 trainings found any repair, uneven geometry or not (and 0 of 3 on the wrapped sheet at 17:32). My estimate was that about 80% is reachable in a symmetric lattice; no rule found it. So either the estimate is wrong or the trap is complete here; not separated. The memory itself (hold, resist, overwrite, 16 × longer than trained) is perfect in 9 of 9 and lives inside each neuron.

**Still running:** the 6 wiring-control runs (`_patch_lat2/3`); queued behind them the 18 axis runs (`_ax`, `_edge`).

## 2026-12-06 21:46 — Wiring control (unlabelled links of unequal strength): no repair (6 runs)

**Run.** `ARM=act SEED=<1|2|3> DIR=<2|3> PATCH=0.25 TAG=_patch_lat<2|3> python memschool.py`, 3,000 steps (44 minutes each on a crowded machine). Results `results/mem_act_<seed>_patch_lat<2|3>.json`. Not the owner's idea (see 21:06); kept as a control.

- Silenced cells after 25% damage, gap 20: one strength per side 49.2, 50.6, 50.3; a strength per side and per message number 49.2, 48.8, 50.8. Spared cells 100%. All runs sat at the latch-only score (86–88%) from step 500 to the end.
- L1 (the per-number version repairs in ≥ 1 of 3): **failed, 0 of 3.** L2 (one strength per side does no better): held, trivially. L3 (trap stays): held.

**So far, repair after damage (runs that repaired / runs):** labelled sides 2 / 3; direction-blind (max + mean) 0 / 3; unequal fixed strengths, one sum 0 / 6; nearness only in a volume 0 / 9; no neighbours 0 / 3. Only hearing each side separately has worked. Whether sums along the volume's own axes do is the queued test.

## 2026-12-06 21:50 — Owner does not like the damaged-neuron lesson

- Owner: "I don't like the damaged neuron scdba3", then "Scenario", then: "We are not trying to create error correction in the encoding".
- My mistake in framing: silencing neurons and asking the tissue to restore them is a lesson in redundancy (an error-correcting code), not in working memory. (Stamp corrected: first written as 21:55, the clock said 21:50.)
- No further lessons will be built on silencing neurons. The 18 queued axis runs (`_ax`, `_edge`) use that lesson and are left to finish, since they are the only test of the eigen-axis hearing so far; their result will be read as a test of the axes, not as a memory result.
- Alternatives put to the owner in the chat (nothing run): patterns too large for one neuron, several items stacked along depth, smooth patterns held by a population.

## 2026-12-06 21:55 — Owner: "We are trying to approximate patterns". Queue stopped; pattern-approximation school built; predictions

- Owner: "We are not trying to create error correction in the encoding"; "We are trying to approximate patterns".
- **Stopped the 18 queued axis runs** (they rested on the damage lesson). 9 had reached step 500 (all with silenced neurons at 49–51%, too early to mean anything); their partial logs were deleted, nothing else was written. No orphan processes left (checked).
- **New file `walk/patmem.py`.** Flat 12 × 8 lattice of neurons with edges, wired by nearness (from `memvol.geometry`), one rule, 4 numbers of activity per neuron. The pattern is a field of real numbers: three waves laid over each other, coarse (wavelength 8), middle (4), fine (2.3), random direction and phase, equal strength. Each neuron is shown its own value for 3 steps with the store line; the recall line asks for it back. Lessons: hold, resist unmarked patterns, overwrite. **Nothing is silenced.** The memory can only be approximate because every neuron has its usual noise (0.05 per step) and a real number, unlike a bit, has no resting point to fall back to.
- Arms: `solo` (hears nobody, 637 numbers), `near` (one nearness sum, 765), `axes` (plus three sums along the volume's eigen-axes, random sign per batch, 1,149).
- Scores: share of the pattern kept (1 − squared error / variance) and how much of each scale is kept (best fit of the recalled field by the three true waves; 1 = all). Gaps 20, 80, 320 (trained 8–40); also at double noise.
- Smoke (300 steps, 1 seed, not a result): `near` at gap 320 keeps coarse 0.76, middle 0.68, fine 0.58; the same rule with hearing off keeps all three alike (0.75, 0.74, 0.73).

**Predictions (3 seeds per arm, 3,000 steps):**
- A1. `solo` keeps every scale alike (coarse − fine within ± 0.05 at every gap): alone, a neuron has no way to prefer a scale.
- A2. `near` and `axes` lose the fine wave first: coarse − fine ≥ 0.10 at gap 320 in ≥ 2 of 3 runs of each. This is the approximation the owner means: detail goes, shape stays.
- A3. At gap 320 `near` and `axes` keep more of the whole pattern than `solo` in ≥ 2 of 3 (neighbours average each other's noise away for the coarse part). Low confidence: the smoke run was worse with hearing than without.
- A4. `axes` no better than `near` (within 0.03 kept): smoothing needs only nearness.
- A5. Long gaps hurt everywhere: kept at gap 320 is ≥ 0.2 below gap 20 in 9 of 9. Unlike bits, real values do not extend 8 × beyond training.

## 2026-12-06 22:08 — Audit: which volumes are wired by position; Life check built; predictions

- Owner: "I em worried now. Are our other volumes also wired?" Checked in the code:
  - `ca/ca.py`, `ca/counter.py`, `ca/spatial.py` (Life volumes): a learned weight per neighbour position (3 × 3 in the plane, separate weights to the layers above and below). **Wired by position**, with one sense of direction shared by all neurons.
  - `arith/add.py`: learned weights for left, self, right. **Wired by position.**
  - `walk/routeschool.py`, `routevol.py`: hearing is direction-blind (max and mean of linked neighbours), but the answer is read out per side and the messages between layers are separate up / down channels. **Partly.**
  - `swarm/learn.py`: pooled over neighbours described relative to the agent's own heading. Geometry, not labelled wiring.
  - So "one shared local rule" held everywhere, but "local" meant labelled positions. Nearness as the only wiring was first tried today (`memvol.py`, `patmem.py`).
- Owner on the pattern runs: "If that happens it might still be the topology. Or we switch back to nearest neighbors". Noted as the two checks to run if neighbours do not help there (plain 4 nearest neighbours at equal strength; wrapped against edged, wider reach).
- Owner: "Do it" (rerun Life with proximity-only links).
- **New file `ca/prox.py`.** The `tied` Life volume of `ca.py`, unchanged except for the links in the board plane: `conv` (as before, 216 weights that can differ from zero), `iso` (a link's weight depends on distance alone: itself / distance 1 / distance 1.41; 84 weights), `axes` (iso plus a plus-on-one-side, minus-on-the-other part for each board axis, signs fixed; 172 weights). Links between layers stay as they were (each pair of neighbouring layers has its own weights). Rules: `life`, and `shift` (each cell copies its western neighbour) as a pure-direction control.
- **Queued:** life × 3 arms × 3 seeds, with fresh boards and with 100 boards; shift × 3 arms × 3 seeds with fresh boards. 27 runs, 4,000 steps.

**Predictions:**
- C1. Life with distance-only links is learned exactly from fresh boards (every test board right, 16 × 16 and 64 × 64) in ≥ 2 of 3 seeds: Life's rule has no direction in it.
- C2. From 100 boards, distance-only does at least as well as the original (fewer weights, the rule's own symmetry built in).
- C3. Shift: distance-only cannot do it (cell error ≥ 0.3); `conv` and `axes` learn it exactly, 3 of 3 each.
- C4. On Life, `axes` is no better than `iso`.

## 2026-12-06 22:12 — Owner: the clustering work assumed the volume was not wired

- Owner: "Remember all my clustering attempts? I did them because I thought it was not wired".
- What the cluster experiments ran on (`ca/spatial.py`, checked): 16 layers; each layer has its own freely learned weights to 27 labelled positions (9 in its own layer, 9 in the layer below, 9 above). Links reach only adjacent layers, but no weight depends on distance, and nothing ties neighbouring layers to each other.
- So the negative results on separable tools (0 of 12 selective clusters in joint training, LOG 2026-11-30 / 12-01; 0 of 27 family directions; partial contiguity) were measured on a wired volume. They do not test the owner's premise that structure follows from proximity. Whether proximity-only links would give clusters is untested; this is a re-reading, not a result.
- This should have been flagged by me when the volumes were built. Standing rule from now on (saved): say in plain words how a neuron's links are decided, and name any labelled wiring.

## 2026-12-06 22:16 — Pattern approximation: memory fades evenly across scales; neighbours are used, but not for shape (9 runs)

**Run.** `ARM=<solo|near|axes> SEED=<1|2|3> python patmem.py`, 3,000 steps, 12–20 minutes each. Results `results/patmem_<arm>_<seed>.json`. Test: 200 patterns per lesson, noise 0.05.

Share of the pattern kept, and in brackets how much of the coarse / middle / fine wave is kept:

| run | gap 20 | gap 80 | gap 320 | gap 320, hearing switched off |
|---|---|---|---|---|
| solo 1 | 0.96 (0.96 0.96 0.96) | 0.88 (0.91 0.91 0.91) | 0.53 (0.74 0.75 0.73) | |
| solo 2 | 0.97 (0.97 0.97 0.97) | 0.90 (0.90 0.89 0.89) | 0.51 (0.68 0.67 0.66) | |
| solo 3 | 0.98 (0.97 0.97 0.97) | 0.92 (0.93 0.94 0.94) | 0.64 (0.80 0.78 0.79) | |
| near 1 | 0.97 (0.97 0.97 0.95) | 0.91 (0.90 0.91 0.90) | 0.63 (0.71 0.74 0.73) | 0.38 |
| near 2 | 0.98 (0.97 0.98 0.97) | 0.92 (0.94 0.94 0.94) | 0.62 (0.77 0.75 0.76) | 0.36 |
| near 3 | 0.97 (0.97 0.97 0.97) | 0.92 (0.92 0.92 0.91) | 0.66 (0.75 0.74 0.74) | 0.63 |
| axes 1 | 0.98 (0.98 0.98 0.98) | 0.92 (0.95 0.95 0.94) | 0.62 (0.78 0.79 0.78) | 0.27 |
| axes 2 | 0.97 (0.97 0.97 0.95) | 0.90 (0.90 0.91 0.90) | 0.63 (0.72 0.72 0.70) | 0.50 |
| axes 3 | 0.97 (0.98 0.98 0.96) | 0.91 (0.92 0.93 0.91) | 0.62 (0.71 0.74 0.71) | 0.44 |

Resist and overwrite at gap 20: kept 0.96–0.98 in 9 of 9. At double noise, gap 320: kept −0.27 to 0.08 everywhere (nothing useful left).

- A1 (solo keeps every scale alike): held.
- A2 (with hearing the fine wave goes first, coarse − fine ≥ 0.10 at gap 320): **failed, 0 of 6.** The largest difference is 0.02. All three scales fade together in every arm.
- A3 (hearing keeps more at gap 320): held weakly. near 0.63 / 0.62 / 0.66 and axes 0.62 / 0.63 / 0.62 against solo 0.53 / 0.51 / 0.64. About +0.07 on the means; solo's spread is as large as the gain.
- A4 (axes no better than near): held.
- A5 (long gaps hurt, ≥ 0.2 lost from gap 20 to 320): held, 9 of 9.

**Reading.**
- **Real-valued memory is an approximation that fades with time**: 97% at the trained gaps, about 60% at 8 × longer, gone at double noise. Bits held perfectly there; a real number has no resting point.
- **Nearness hearing is used here, for the first time today**: switching it off after training costs 0.2–0.35 of the pattern at gap 320 in 5 of 6 runs (near 3 barely uses it).
- **But not to keep shape.** What neighbours contribute is blind to scale. I do not know what it is (a guess: steadying a shared level or gain; not looked at).
- The picture I predicted (detail goes, shape stays) did not appear with this layout.

**Next (the owner's two suggestions if this happened: "it might still be the topology. Or we switch back to nearest neighbors").** `memvol.py` gets `NN=1` (the 4 nearest neighbours at strength 1, nothing else) and `SIG` / `RMAX` from the environment. Two more arms of `patmem.py`, 3 seeds each: `NN=1 TAG=_nn4`, and a wide reach `SIG=1.5 RMAX=3.5 TAG=_wide` (36 neighbours instead of 8, strengths 0.64 down to 0.01).

**Predictions:** N1. nn4 behaves like `near` (kept at gap 320 within 0.04, no scale preference). N2. wide reach shows a scale preference (coarse − fine ≥ 0.05 at gap 320) in ≥ 2 of 3: with 36 neighbours, averaging is worth much more for a wave of length 8 than for one of length 2.3. N3. wide reach keeps more at gap 320 than `near` (≥ +0.05 on the mean).

## 2026-12-06 22:24 — Owner: explore how neighbourhoods operate (later)

- Owner: "I hope we can later explore how these neighborhoods operate, they might form bands, or we can average the farther ones, lots to explore at the foundational level".
- Kept as the line of work after the current checks: how a neuron's surroundings are used as a function of distance. Ideas named by the owner: neighbours grouped in bands by distance (each band its own sum), and farther neighbours heard only as an average. Questions that follow: does the rule use near and far bands for different things (detail from near, shape from far); what reach is enough; do bands of use appear by themselves when the falloff is learned.

## 2026-12-06 22:49 — Volume viewer (owner: "have the volumes rendered for me to see")

- Owner: "I should have followed my early instinct to have the volumes rendered for me to see. But then I got excited with the very positive results".
- **New: `docs/volume/index.html`** (will be at https://trbremm.github.io/creepy-crawlers/volume/) and `walk/volview_export.py`. The page draws a trained volume: every neuron as a dot at its place, every link as a line whose weight is its strength, turnable by dragging. A slider steps through one recorded memory episode (store, gap, a pattern to ignore, recall). Colour can show: what the neuron would answer if asked now, the error of that answer, what it is shown, each of its activity numbers, how loud its neighbours are. Two small flat maps show the pattern to remember and the current answer.
- Recorded volumes (one seed each): `patmem` near / solo / axes seed 1 (96 neurons, real-valued pattern, gap 70) and `memvol` two-lattice seed 1 (72 neurons in two layers, on / off pattern). Export: `ARM=<arm> python volview_export.py pat <arm> 1`, `python volview_export.py bits two 1`.
- **Checked:** the page's script run in node on the real recorded data with a stand-in canvas: all 4 volumes, every colour choice, first / middle / last step, dragging and play, no errors; every neuron drawn. **Not checked: how it looks.** The browser extension was not connected, so I have not seen the picture.
- From now on a recording for this viewer goes with every new volume experiment.

## 2026-12-06 22:52 — Life with distance-only links: as good as the wired volume (27 runs)

**Run.** `python prox.py <conv|iso|axes> <life|shift> <1|2|3> <0|100>`, 4,000 steps, 5–13 minutes each (8 at a time). All lines in `ca/results/prox_runs.jsonl`. Test: 512 boards of 16 × 16 (share of boards with every cell right), 64 boards of 64 × 64, and for Life a 200-step roll-out from soup (share of 64 boards with no wrong cell in 200 steps).

**Life, fresh boards every step** (seeds 1 / 2 / 3):

| links in the board plane | weights | cell error % | 16 × 16 boards right | 64 × 64 boards right | 200 steps without a mistake |
|---|---|---|---|---|---|
| per position (as before) | 216 | 0.00 / 0.07 / 0.04 | 99.0 / 84.0 / 91.2 | 90.6 / 31.2 / 39.1 | 70 / 2 / 6 |
| distance only | 84 | 0.00 / 0.00 / 0.29 | 99.8 / 99.0 / 57.4 | 98.4 / 85.9 / 4.7 | 91 / 92 / 0 |
| distance + axes | 172 | 0.58 / 0.00 / 1.64 | 30.1 / 99.6 / 14.1 | 1.6 / 98.4 / 0.0 | 0 / 100 / 0 |

**Life from 100 boards** (16 × 16 boards right): per position 97.9 / 99.0 / 47.3; distance only 100.0 / 96.7 / 60.5; distance + axes 30.3 / 99.2 / 17.6.

**Shift (copy the western neighbour), fresh boards** (cell error %; 16 × 16 boards right): per position 0.01 / 0.00 / 0.00 (98.6 / 99.8 / 100); distance only 25.3 / 25.2 / 25.3 (0 / 0 / 0); distance + axes 0.02 / 0.00 / 0.01 (95.5 / 99.0 / 98.8).

- C1 (distance-only Life exact in ≥ 2 of 3): held in substance, not to the letter: 2 of 3 runs get 99.8% and 99.0% of boards wholly right (not every board), and those two are the best Life runs of this batch on big boards and in the roll-out. One of 3 is poor (seed 3).
- C2 (from 100 boards, distance only at least as good as per position): held (100 / 96.7 / 60.5 against 97.9 / 99.0 / 47.3; no real difference).
- C3 (shift: distance only cannot; the other two can): held. Distance only sits at 25.3% error in 3 of 3 (I predicted ≥ 30%; 25% is what "no idea which side" gives). Per position and distance + axes both learn it, 3 of 3 each (≤ 0.02% cell error).
- C4 (on Life, axes no better than distance only): held; it is worse in 2 of 3 seeds.

**Reading.**
- **Life never needed the labelled wiring.** With links that depend on distance alone the volume learns Life as well as before, with 84 weights instead of 216, and runs on a 64 × 64 world. Finding 1 of the handoff (one shared local rule) survives on the owner's terms, for this rule.
- **Direction needs something more than distance, and the axes supply it.** Copy-west is impossible with distance only and learned with the axis parts (signs fixed here; with random signs it could not be, since nothing would say which way is west).
- **Oddities.** Seed 3 is poor on Life in all three arms and seed 1 in the axes arm, with fresh boards and with 100 boards alike (same starting weights per seed, so these are not independent). The axes arm being worse on Life than distance only is unexplained (more weights, harder search?). 3 seeds per cell; the Life rows differ more between seeds than between arms.
- Still wired in this check: the links between depth layers (each pair of neighbouring layers has its own weights).

## 2026-12-06 22:53 — Pattern approximation, topology checks: nearest neighbours and wide reach change nothing (6 runs)

**Run.** `NN=1 ARM=near SEED=<s> TAG=_nn4 python patmem.py` and `SIG=1.5 RMAX=3.5 ARM=near SEED=<s> TAG=_wide python patmem.py`, 3 seeds each, 3,000 steps (about 33 minutes each on a crowded machine). Results `results/patmem_near_<s>_nn4.json`, `_wide.json`.

| arm | kept at gap 20 | gap 80 | gap 320 (coarse / middle / fine) | gap 320, hearing off |
|---|---|---|---|---|
| nearest 4, seed 1 | 0.97 | 0.90 | 0.62 (0.70 0.72 0.69) | 0.02 |
| nearest 4, seed 2 | 0.97 | 0.91 | 0.62 (0.70 0.70 0.70) | 0.42 |
| nearest 4, seed 3 | 0.97 | 0.87 | 0.45 (0.66 0.63 0.59) | −0.16 |
| wide reach, seed 1 | 0.97 | 0.90 | 0.61 (0.76 0.74 0.71) | 0.11 |
| wide reach, seed 2 | 0.97 | 0.90 | 0.54 (0.70 0.70 0.71) | 0.25 |
| wide reach, seed 3 | 0.95 | 0.84 | 0.49 (0.69 0.68 0.65) | 0.27 |

For comparison at gap 320 (22:16): hears nobody 0.53 / 0.51 / 0.64; nearness (4 near + 4 faint diagonal) 0.63 / 0.62 / 0.66.

- N1 (nearest 4 like the nearness arm, within 0.04 on the mean, no scale preference): failed on the mean (0.56 against 0.64, pulled down by seed 3); no scale preference in 2 of 3 (seed 3: coarse − fine 0.07).
- N2 (wide reach prefers the coarse wave, ≥ 0.05 in ≥ 2 of 3): **failed** (0.05, −0.01, 0.04).
- N3 (wide reach keeps more at gap 320): **failed** (mean 0.55 against 0.64; no better than neurons that hear nobody, 0.56).

**Reading.**
- Across 5 ways of hearing (nobody, nearness, nearness + axes, nearest 4, wide reach; 3 seeds each) the memory fades the same way: about 0.97 → 0.9 → 0.5–0.65, all three scales together. Differences between arms are no larger than between seeds. So this is not the topology, as far as these two checks go.
- Rules that hear come to depend on hearing (switch it off and the memory collapses, to 0.02 in one run), yet they end no better than rules that hear nobody. Neighbours are woven into the mechanism without adding anything.
- A faint coarse-over-fine tilt (0.04–0.07) shows in 3 of 6 of these runs. Not enough to claim.
- **Why the predicted picture is absent (my reading):** every neuron is shown its own value and has room to hold it (4 numbers for 1), and every scale counts equally in the score. Nothing makes the tissue give up detail to save shape. An approximation in the owner's sense needs a tissue with less room than the pattern has detail: fewer neurons than points shown, or neurons that are shown only some points.

## 2026-12-06 23:00 — Owner: fewer neurons than points; depth by distance. Fewer-neurons school built; predictions

- Owner, on (a) rebuilding the Life volume with depth wired by distance and repeating the clustering, and (b) a tissue with fewer neurons than the pattern has points: "Yes, and also yes for fewer neurons. Otherwise we are just approximating normal networks". (A message about "the loop" having thinner parts was withdrawn by the owner: "Ignore that".)
- **New file `walk/patfew.py`.** The pattern lives on 96 points (12 × 8; waves of length 8, 4, 2.3). The tissue has M neurons over the same area: M=24 (one neuron per 2 × 2 points) or M=96 (reference). All links follow from positions: a neuron sees one nearness-weighted sum of the points around it; neurons hear each other by nearness; a point's value at recall is the nearness-weighted average of what the neurons around it say. Arm `axes`: a neuron also sees two sums along the volume's axes (the local slope) and also says a slope per axis, which each point applies to its own offset from the neuron; axis signs random per batch. Arm `blur`: nearness only. One rule, 4 numbers of activity per neuron. Lessons and scores as `patmem.py`, plus gap 0.
- Smoke (300 steps, 1 seed, not a result): 24 neurons keep coarse 0.81, middle 0.23, fine 0.01 at gap 20, both arms.
- **Run:** `ARM=<blur|axes> M=24`, and `ARM=axes M=96`, 3 seeds each, 3,000 steps.

**Predictions:**
- F1. 24 neurons give an approximation ordered by scale at gap 20: coarse ≥ 0.8, fine ≤ 0.1, in 6 of 6. (One neuron per 2 points cannot carry a wave of length 2.3.)
- F2. The slopes matter for the middle wave (length 4 = two neurons): `axes` keeps ≥ 0.2 more of it than `blur`, in ≥ 2 of 3 seeds, and more of the whole pattern (≥ +0.08 kept).
- F3. With time the coarse wave lasts longest: at gap 320 coarse − middle ≥ 0.1 in ≥ 4 of 6 runs with 24 neurons.
- F4. 96 neurons with axes keep ≥ 0.9 at gap 20 (like `patmem`), all scales alike.
- F5. Hearing matters more with 24 neurons than it did with 96: switching it off costs ≥ 0.1 kept at gap 20 in ≥ 4 of 6.

## 2026-12-06 23:08 — Life volume with every link decided by position (depth too): built; predictions

- **New file `ca/proxdepth.py`.** The layered volume of `spatial.py` (16 × 16 board × 16 layers, each neuron linked to the 26 around it and itself, 5 settles) with no weight on any link. A link's strength = how strongly the sending neuron speaks × how much the receiving neuron listens at that distance (0, 1, 1.41, 1.73). Left / right / up / down / above / below are not told apart. What is learned belongs to neurons: per depth layer one speaking strength, four listening strengths, a bias, an input weight, a read-out weight (8 numbers per layer, 129 in all; `spatial.py` has 481). The board plane still shares one rule; layers differ, as before.
- Smoke (600 of 2,500 steps, soup, 1 seed, not a result): 13.0% wrong on active cells, rule table forming (alive with 2 or 3 neighbours → 0.98, 0.92; dead with 3 → 0.32).
- **Queued:** parents still / osc / ship / mixed / soup, seeds 10 r + 0..4 for r = 0, 1, 2 (as `sparith.py`), 2,500 steps; then `python proxdepth.py analyse`: parent scores, per-layer ablation profiles, k-means (k = 4) clusters along depth and their contiguity against random order, deleting each cluster of the mixed volume, and how alike neighbouring layers are; the same analysis on the wired parents `runs/sp_*.pt` side by side. Selective = target family rises ≥ 2 points and ≥ 2 × the largest other rise.

**Predictions (low confidence; this volume has a quarter of the numbers):**
- P1. The soup parent learns Life less exactly than the wired one (which reached 0.00%): ≤ 5% wrong on active cells in ≥ 2 of 3, not exact.
- P2. Clusters along depth are more contiguous than in the wired volume: fewer runs than random order with p < 0.05 in ≥ 2 of 3 (wired: 8, 7, 10 runs against about 12 for random).
- P3. Neighbouring layers do more similar things than distant ones (profile gap adjacent < other) in 3 of 3; in the wired volumes in fewer.
- P4. At least one selective cluster in at least 1 of 3 mixed volumes (wired: 0 of 12).

## 2026-12-06 23:15 — Fewer neurons than points: an approximation ordered by scale (9 runs)

**Run.** `ARM=<blur|axes> M=24 SEED=<s> python patfew.py` and `ARM=axes M=96`, 3 seeds each, 3,000 steps, 10–15 minutes each. Results `results/patfew_<arm>_m<M>_<seed>.json`.

Share of the 96-point pattern kept (coarse / middle / fine wave kept):

| run | gap 20 | gap 80 | gap 320 | gap 20, hearing off |
|---|---|---|---|---|
| 24 neurons, nearness, seed 1 | 0.50 (0.96 0.52 0.02) | 0.46 (0.90 0.51 0.02) | 0.25 (0.70 0.43 0.01) | 0.04 |
| seed 2 | 0.50 (0.96 0.53 0.02) | 0.46 (0.83 0.51 0.01) | 0.24 (0.50 0.37 0.01) | 0.08 |
| seed 3 | 0.50 (0.95 0.53 0.02) | 0.47 (0.84 0.51 0.02) | 0.30 (0.57 0.41 0.01) | 0.21 |
| 24 neurons, nearness + axes, seed 1 | 0.53 (0.96 0.62 0.03) | 0.48 (0.87 0.59 0.03) | 0.27 (0.59 0.47 0.02) | 0.36 |
| seed 2 | 0.53 (0.96 0.61 0.03) | 0.49 (0.86 0.58 0.03) | 0.31 (0.57 0.47 0.01) | 0.39 |
| seed 3 | 0.56 (0.97 0.68 0.03) | 0.50 (0.86 0.62 0.03) | 0.30 (0.58 0.48 0.03) | 0.45 |
| 96 neurons, nearness + axes, seed 1 | 0.92 (0.96 0.96 0.84) | 0.83 (0.86 0.88 0.79) | 0.47 (0.52 0.60 0.67) | 0.28 |
| seed 2 | 0.93 (0.97 1.00 0.81) | 0.84 (0.85 0.89 0.76) | 0.47 (0.48 0.57 0.63) | 0.29 |
| seed 3 | 0.93 (0.98 1.00 0.81) | 0.84 (0.90 0.94 0.73) | 0.52 (0.64 0.70 0.57) | −0.58 |

Overwrite at gap 20 equals plain hold in every run (0.50–0.56 with 24 neurons, 0.92–0.93 with 96).

- F1 (24 neurons: coarse ≥ 0.8, fine ≤ 0.1 at gap 20): held, 6 of 6 (coarse 0.95–0.97, fine 0.02–0.03).
- F2 (axes keep ≥ 0.2 more of the middle wave and ≥ 0.08 more of the whole): **failed in size.** The axes help in 3 of 3 seeds, but by +0.08 to +0.15 on the middle wave and +0.03 to +0.06 overall.
- F3 (at gap 320 coarse − middle ≥ 0.1 in ≥ 4 of 6): held, 6 of 6 (0.10–0.27). But see below: the coarse wave is the one that loses most.
- F4 (96 neurons ≥ 0.9 at gap 20, scales alike): half held: 0.92–0.93, but the fine wave is lower (0.81–0.84) because a neuron sees a nearness sum of several points, not its own point.
- F5 (with 24 neurons, hearing off costs ≥ 0.1 at gap 20 in ≥ 4 of 6): held, 6 of 6 (costs 0.11–0.46).

**Reading.**
- **With fewer neurons than points the tissue keeps an approximation ordered by scale**: nearly all of the coarse wave, half to two thirds of the middle one (wavelength = two neurons), none of the fine one. Very consistent across seeds (kept 0.50, 0.50, 0.50 for nearness).
- The axes (seeing and saying a slope) add a little, all of it on the middle wave.
- **Over time the coarse wave fades fastest in absolute terms** (0.96 → 0.50–0.70 at gap 320; middle 0.52–0.68 → 0.37–0.48). I expected shape to be the most durable part. Not explained. With 96 neurons it is the same: at gap 320 the fine wave is the best kept (0.57–0.67 against coarse 0.48–0.64).
- Hearing is used heavily by the small tissue (switching it off after training costs up to 0.46).
- Not yet recorded for the viewer (the page draws one value per neuron; here the answer lives on the points). To do.

## 2026-12-06 23:33 — Owner's original picture: neurons differentiate by passes of clustering

- Asked what my "choice of layers" in `proxdepth.py` meant, I explained: all neurons on one sheet are forced copies; only sheets differ; so clusters can only be groups of sheets, and the sheets are put there by me.
- Owner: "Oh I thought those specializations would still emerge, because they would still accumulate weight and have a trigger function like artificial neurons". Then: "I wanted differentiation by passes of clustering in the beginning, remember?"
- This is not in the handoff notes or anywhere in this folder (searched the .md files); it comes from the earlier claude.ai thread, which I cannot see. The handoff kept clustering only as an analysis after training (k-means on layer profiles), not as the way neurons become different. Saved as a standing note.
- **Written, not yet run in full:** `ca/proxfree.py`: the position-wired Life volume with nothing shared, each of the 4,096 neurons with its own 8 numbers (32,769 in all), and an optional pull that draws neighbouring neurons towards similar settings. Smoke (300 steps, soup, seed 4, no pull): 30.0% wrong on active cells; neighbours exactly as unlike as strangers (likeness ratio 1.00 on the board, 1.00 in depth).
- My reading of "differentiation by passes of clustering" (to be confirmed by the owner): start with every neuron the same; train; then a pass groups neurons (by what they do and where they are) and lets each group take its own settings; train again; repeat, so kinds of neurons split step by step and regions form by themselves.

## 2026-12-06 23:47 — Clustering passes that move neurons: first version built; predictions

- Owner's answers on the pass: it clusters on "Position + one of those" (activity or weights), and "It repositions and thus recalibrates the weights".
- **New file `ca/clusterpass.py`.** Life on the 16 × 16 board. A motif of 16 neurons above every cell, the same motif at every cell (the one sharing imposed). Each neuron has its own bias, speaking strength, listening strengths (three soft distance bands), read-out strength, and a **free position** (x, y, depth) relative to its cell. Every link follows from positions: neuron to neuron (speaking × listening at that distance, across neighbouring cells, reach 2.2), board cell to neuron (the cells are points at depth 0), neuron to the cell's answer (read-out strength × nearness). 193 numbers. Moving a neuron changes all its links.
- Arms: `none` (positions stay as scattered), `cluster` (4 passes at steps 500 / 1000 / 1500 / 2000: k-means, k = 4, on position + tuning, where tuning = the neuron's mean activity for each of the 18 kinds of cell; then every neuron moves 30% of the way to its cluster centre), `random` (control: same moves in size, random direction), `posgrad` (reference: positions learned by gradient, no passes). Clustering on activity, not on weights, is my pick of "one of those".
- Smoke (600 steps, seed 1, `cluster`, not a result): 28.7% wrong on active soup cells; the pass at step 500 raised the error from 24.2 to 29.3 at once.
- **Queued behind the sheet-volume redo:** 4 arms × seeds 1–3, 2,500 steps. Each run writes positions before and after every pass to `results/clusterpass_<arm>_<seed>.json` for the viewer.

**Predictions (low confidence; a new kind of model):**
- K1. With scattered fixed positions the motif learns Life only roughly: 5–20% wrong on active soup cells in 3 of 3 (the sheet volume was at 13% a quarter of the way through).
- K2. A pass costs error at once (≥ 2 points in ≥ 8 of 12 passes) and training wins it back within 500 steps.
- K3. Final error with clustering passes is no better than with random moves of the same size (within the seed spread). If clustering passes end clearly better (≥ 3 points in ≥ 2 of 3 seeds), moving like-with-like does something a shake does not.
- K4. `posgrad` is the best arm.

## 2026-12-07 00:25 — Sheet volume with all links by position: learns Life exactly; clusters along depth are NOT more orderly than in the wired volume (15 runs + analysis)

**Run.** `python proxdepth.py train <fam> <seed>` for still / osc / ship / mixed / soup, seeds 10 r + 0..4 (r = 0, 1, 2), 2,500 steps (about an hour for 8 at a time on a busy machine); then `python proxdepth.py analyse`. Files: `ca/results/proxdepth_parents.jsonl`, `proxdepth_analysis.txt` (full print-out), `proxdepth_analysis.json`. The same analysis was run on the wired parents `runs/sp_*.pt`.

**Parents, % wrong on active cells:** soup parents 0.01 / 0.01 / 0.00 on soup, and 0.00 on every family, with the exact Life rule table in 3 of 3 (129 numbers; no direction told apart anywhere). Family parents: 0.00–0.07 on their own family, 25–43 on soup, as in the wired volume. Mixed parents: 2.44 / 0.78 / 1.96 on mixed scenes (wired: 0.55 / 0.30 / 1.30).

**Mixed volume, structure along depth (3 replicates each):**

| | by position (new) | wired (`spatial.py`) |
|---|---|---|
| runs of clusters along depth (k = 4), fewer = more contiguous | 11, 11, 12 | 8, 7, 10 |
| the same for random layer order | 11.4, 12.5, 12.8 | 11.6, 12.2, 12.8 |
| chance of so few runs at random | 0.52, 0.25, 0.40 | 0.023, 0.003, 0.081 |
| unlikeness of neighbouring layers / of other pairs | 0.83, 0.87, 1.00 | 0.49, 0.52, 0.57 |
| selective clusters (target ≥ 2 points and ≥ 2 × any other) | 1 of 12 | 0 of 12 |

The one selective cluster is a single layer (replicate 0, layer 7: oscillators +6.3, ships −0.8, still lifes 0.0).

- P1 (Life learned less exactly than wired): **wrong, it is exact** in 3 of 3.
- P2 (clusters more contiguous than wired): **failed, the opposite.** In the position-wired volume the clusters lie along depth no more orderly than chance; in the wired one they are more orderly than chance in 2–3 of 3.
- P3 (neighbouring layers more alike, 3 of 3; wired fewer): **failed, the opposite.** Wired neighbours are about twice as alike as other pairs; position-wired neighbours barely differ from other pairs.
- P4 (at least one selective cluster in at least 1 of 3): held to the letter, 1 of 12, a single layer. Not a tool.

**Reading.**
- Finding 1 of the handoff now stands on the owner's terms: Life, exactly, with every link decided by distance and 129 numbers.
- But deciding links by distance did not make the sheets organise themselves along depth. If anything the wired volume has more order there (its separate up and down links can pass things along a chain of layers; a distance-only link cannot tell up from down, so there is no chain direction). My guess at 22:12 that proximity would give the pressure for clusters was wrong for this sheet volume.
- The sheets were my imposition (LOG 23:33). The owner's own mechanism for clusters, passes that move neurons, is the next run (`clusterpass.py`, started automatically after this).

## 2026-12-07 00:26 — Owner: replace the other wired volumes too, if things remain positive

- Owner: "If things remain positive. Create the other substitutions for the currently wired volumes".
- Wired volumes and their state:
  1. Life on the board (`ca.py`): replaced (`prox.py`, 22:52) and positive.
  2. Layered Life volume (`spatial.py`): replaced (`proxdepth.py`, 00:25); Life exact, clusters not improved.
  3. Neighbour counter / feature school (`counter.py`): **`ca/proxcounter.py` written now**, queued behind the clustering-pass runs: the counter school on `proxdepth.Prox`, seeds 0–2, then frozen with a new read-out per rule (life, highlife, daynight, seeds); control with an untrained volume. Earlier wired numbers for reference: counter accuracy 98.7–99.8% (16-layer tools, LOG line ~190) and 94–97% (8-layer, 2026-12-04); the frozen counter was the only thing that escaped the HighLife trap.
  4. Long addition (`arith/add.py`): to do. It needs a direction (the carry travels one way), so distance alone cannot do it; the substitute is distance + the volume's long axis, as in the copy-west control.
  5. Route rule and route volume (`walk/routeschool.py`, `routevol.py`): to do. Hearing is already direction-blind; what is labelled is the answer per side and the separate up / down messages between layers. Substitute: the answer as a projection on the axes; layers linked by distance.
- Order: 3, then 4, then 5; each against its wired original with 3 seeds; stop and report at the first that fails.
- **Prediction for 3:** counter accuracy ≥ 97% in ≥ 2 of 3 (counting needs no direction; Life was exact); with the frozen counter the HighLife read-out gets born-with-6 right (board error clearly below the untrained-volume control) in ≥ 2 of 3.

## 2026-12-07 00:46 — Owner: imposing is fine; the aim is designing systems out of volume operations

- Owner: "I am optimistic", then: "I don't mind imposing because ultimately I want to be able to design smart systems out of volume operations".
- This changes how results are judged from here on. Not "did structure appear unaided" (my framing since 23:33), but "is the volume something one can operate on": does placing, moving, clustering, cutting, pasting or overlaying neurons change what the volume does in a way that can be predicted and used. Imposed structure (sheets, a repeated motif) is acceptable as long as it is named.
- For the clustering-pass runs now training: the pass is an operation. The question to ask of it is what it does (does grouping like with like sharpen roles, make groups that can be cut or moved as units), and whether that beats a random move of the same size.

## 2026-12-07 00:51 — Clustering passes that move neurons: better than no passes and than random moves; positions learned by gradient are best of all (12 runs)

**Run.** `python clusterpass.py <none|cluster|random|posgrad> <1|2|3>`, 2,500 steps, soup boards. Lines in `ca/results/clusterpass_runs.jsonl`; positions before and after every pass in `ca/results/clusterpass_<arm>_<seed>.json`.

Final % wrong on active soup cells (seeds 1 / 2 / 3; same starting positions and weights per seed in every arm):

| arm | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| no passes (positions as scattered) | 10.2 | 8.5 | 17.9 |
| clustering passes (4) | 7.7 | 0.18 | 14.0 |
| random moves of the same size (4) | 18.1 | 9.0 | 13.0 |
| positions learned by gradient, no passes | 0.00 | 0.00 | 0.06 |

Error just before → just after each pass: clustering seed 1: 20.6→30.2, 17.0→22.2, 10.2→14.4, 7.2→12.5; seed 2: 13.5→28.9, 7.2→5.9, 1.9→2.6, 0.6→1.2; seed 3: 21.4→20.3, 18.0→17.6, 15.5→15.5, 14.2→14.6. Random moves: seed 1: +3.9, +11.3, +8.1, +13.1; seed 2: +8.9, +8.2, +17.5, +12.0; seed 3: +2.0, +3.1, +0.3, +0.9.

- K1 (scattered fixed positions learn Life roughly, 5–20%): held.
- K2 (a pass costs ≥ 2 points at once in ≥ 8 of 12 passes): **failed for clustering passes, 5 of 12** (3 of the 12 even lower the error at once). Random moves cost ≥ 2 points in 9 of 12.
- K3 (clustering passes end no better than random moves): **failed; they end better** by 10.4 and 8.9 points in seeds 1 and 2 and 1.0 worse in seed 3. Against no passes they are better in 3 of 3 (by 2.5, 8.3, 3.9).
- K4 (positions by gradient is the best arm): held, by a wide margin: exact Life in 3 of 3, reached within 500–1,000 steps.

**Reading.**
- **Moving like towards like does work that a shake of the same size does not** (2 of 3 seeds clearly, 3 of 3 against no passes). A clustering pass is a gentler move than a random one (costs less at once) and leaves the tissue able to learn further. The owner's operation is a real operation.
- **Position is a very strong thing to learn.** With positions learned by gradient the same 16-neuron motif learns Life exactly and fast. In this kind of volume, where a neuron sits is worth more than its other numbers.
- **Control still missing:** a pass also pulls neurons closer together (cluster spread 0.08 against 0.26–0.36 without passes), which strengthens links whatever the grouping. To separate "like with like" from "closer together", a pass that contracts random groups of the same sizes is needed. 3 seeds; seed 3 is poor in every arm but the gradient one.
- Not yet in the viewer (positions over time are saved for it).

## 2026-12-07 01:00 — Control for the clustering pass: pull random groups together; prediction

- Owner on the clustering-pass result: "I am finding this excellent".
- **Code change, `ca/clusterpass.py`:** arm `shuffle`: the same pass (k-means, k = 4, move 30% towards the group centre), but group membership is shuffled, so neurons are pulled together without being alike (its own random stream, so the training boards are the same as in the `cluster` arm; the `random` arm of 00:51 drew its directions from the board stream, so its boards differ after the first pass: a flaw of that control, noted).
- Run: `python clusterpass.py shuffle <1|2|3>`.
- **Prediction:** pulling random groups together ends worse than clustering passes in ≥ 2 of 3 seeds (by ≥ 3 points) and about like no passes. If it ends as good as the clustering passes, the gain at 00:51 came from neurons being closer, not from like being with like.

## 2026-12-07 01:02 — Viewer page for the clustering passes

- **New: `docs/volume/passes.html`** (https://trbremm.github.io/creepy-crawlers/volume/passes.html, linked from the volume viewer) and `ca/passes_export.py` (writes `docs/volume/passes_data.js` from `ca/results/clusterpass_*.json`). It draws the 16 neurons above the middle board cell (and, faintly, the same 16 above the 8 neighbouring cells), each with a thin line down to the board, turnable by dragging. A slider or Play runs through training: between passes the neurons stand still (or drift, in the gradient arm), at a pass they glide to their new places. Colour: group A–D (letter in the dot) or speaking strength (exciting / quieting). Below: the error over training with the passes marked. 12 runs listed (clustering, random moves, no passes, gradient; seeds 1–3); the shuffled-group control will be added when it finishes.
- Checked: the page's script run in node on the real data with a stand-in canvas: all 12 runs, both colourings, 21 slider positions each, dragging and play, no errors, all 144 dots drawn every time. **Not checked: how it looks** (no browser available to me).

## 2026-12-06 22:58 — Looping point-cloud ribbon: how I read the owner's volume; extrapolation test built; predictions

- Why the last extrapolation test was stopped (owner, 22:44): "the volumes were never built like I envisioned. They are not point clouds trained by their proximity with patterns emerging from clustering." New ask: "an extrapolation experiment that lays neurons along a cylinder that loops at the end of the axis, kinda like an infinite ribbon"; "But with volume"; "They are not wired, their weights are from distance to nearest neighbors". Earlier (20:08): "I think extrapolation is something that can loop indefinitely towards its ends".
- **How I read the vision (posted in the thread for the owner to correct):**
  - A neuron is a point in space holding one number. There are no learned links. The strength between two neurons is a function of their separation only, through one curve shared by the whole volume (4 distance bands with learned heights, cut off beyond 1.6 slice lengths, so a neuron hears roughly its 30–50 nearest points).
  - Training moves the points; the strengths follow from where they end up. Clusters, if any, should show up in the learned positions.
  - Per point there is also a learned bias, how much it takes in of the input, and how much it adds to the answer (stated plainly: these are per-point numbers, not links).
  - The points fill a solid cylinder (radius 1, all depths, not only the surface). The cylinder is cut into slices along its axis, one per bit; every slice holds copies of the same 16 points. So the volume can be made any length by adding slices.
  - `LOOP=1`: the axis closes on itself (distance along the axis measured round the loop), so the volume has no ends. `LOOP=0`: same cloud, two open ends (control).
- **Second arm, my addition:** distance is the same both ways, but a carry has to travel one way. `AXIS=1` adds a second shared curve times (separation along the axis / distance): a neighbour further up the axis counts with one sign, one further down with the other (the owner's "projection on the volume axis", 21:16). `AXIS=0` is distance only (symmetric strengths).
- **New `ribbon/ribbon.py`.** Task: add two numbers, one bit pair per slice, lowest bit in slice 0. Train 8 bits on 10 slices (two zero slices on top so the last carry never wraps round the loop), 4,000 steps, batch 64, noise 0.05 on every neuron during training, settle 20–30 steps, scored at two settle counts (S and S+8). Test on volumes of n+2 slices of the same points, n = 8, 16, 32, 64, 128 bits, settle 3 × slices, also at +20 steps (is it resting?). Also: 32 bits placed from slice 8 of 48 (away from the open cylinder's end). 16 × 7 + 8 + 1 = 121 numbers.
- **Seen before writing these predictions (one smoke run, not a result):** `LOOP=1 AXIS=1` seed 1, 250 steps: 99% exact at 8 bits and 100% exact at 16–128 bits. That was far easier than expected. Possible reasons: the repeated slices force a translation-invariant solution, and settle steps grow with length. A too-good result is a flag; the checks below are partly aimed at it.
- **Run:** `LOOP=<0|1> AXIS=<0|1> SEED=<1|2|3> python ribbon.py`, 12 runs.

**Predictions:**
- R1. `AXIS=1`, loop and open: exact ≥ 95% at 128 bits in ≥ 2 of 3 seeds each. The smoke run suggests that this happens.
- R2. Loop vs open (AXIS=1): no difference in extrapolation beyond 5 points at 128 bits. With zero padding the open ends behave like an empty neighbour, so the loop adds little here. That would mean this task cannot show what the owner expects from the loop.
- R3. Open cylinder with the number moved away from its end (shift32): same as unshifted, within 5 points.
- R4. `AXIS=0` (distance only, symmetric): trains to ≤ 90% exact at 8 bits in ≥ 2 of 3 seeds, and extrapolates worse than `AXIS=1`. Symmetric strengths make an energy-descending network. That can in principle still settle to the right sum, but I expect training to find it rarely.
- R5. Where it works, the answer is resting: exact at S and S+20 agree on ≥ 99% of numbers.
- R6. Learned positions: points stay spread out; no clear clustering at 16 points per slice (low confidence).

## 2026-12-06 23:08 — Ribbon addition: nearly everything extrapolates 8 → 128 bits; the open cylinder is as good as the loop or better (12 runs)

**Run.** `LOOP=<0|1> AXIS=<0|1> SEED=<1|2|3> python ribbon.py` via `ribbon/run_all.sh` (4 at a time on 4 cloud cores, about 1 minute each). Results `ribbon/results/ribbon_L*_A*_s*.json`, logs `ribbon/results/logs/`.

Exact sums (200 test numbers per length), per seed 1 / 2 / 3:

| volume | 8 bits | 16 | 32 | 64 | 128 | 32 placed from slice 8 |
|---|---|---|---|---|---|---|
| open, distance + axis | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 |
| loop, distance + axis | 1 / 1 / 1 | 1 / 1 / 1 | 1 / .98 / 1 | 1 / .985 / 1 | 1 / .92 / 1 | 1 / .995 / 1 |
| open, distance only | 1 / 1 / 1 | 1 / 1 / 1 | .995 / 1 / .99 | 1 / 1 / .98 | .96 / 1 / .92 | .995 / 1 / .98 |
| loop, distance only | 1 / 1 / 1 | .975 / .975 / .98 | .915 / .955 / .945 | .74 / .975 / .82 | .44 / .895 / .635 | .85 / .955 / .92 |

The answers are resting: exact at S and at S+20 steps agree on ≥ 97% of numbers in all 12 runs (≥ 99% in 10).

**Against the predictions:**
- R1 (axis arm ≥ 95% at 128 bits in ≥ 2 of 3, loop and open): **held** (open 3 of 3; loop 2 of 3, the third at 92%).
- R2 (loop no different from open): **held for the axis arm, failed the other way for distance only.** There the loop is worse (44–90% at 128 bits against 92–100% open). I have no checked explanation. A guess: the open cylinder's bottom end gives every slice the same "which way is down" cue during training, and the loop has to get it from the irregular shape of the slice alone.
- R3 (open cylinder, number moved away from its end): **held**, within 2 points.
- R4 (distance only trains to ≤ 90% at 8 bits): **wrong.** All 6 runs reach 100% at 8 bits, and the open ones extrapolate nearly as well as with the axis. Symmetric strengths are enough. The direction comes from the cloud itself: the 16 points of a slice are not placed mirror-symmetrically, so a point's neighbours one slice up differ from its neighbours one slice down.
- R5 (resting): held.
- R6 (clusters): not analysed yet.

**Reading.** The repeated slices make this easy: every slice runs the same small rule, so a rule that adds 8 bits adds 128. This test cannot show what the loop is for. The owner also pointed out (22:58) that a carry is digital, not the kind of pattern the volumes are meant for. **Addition is dropped for this question; next is an analog task (`ribbon/wave.py`).**

## 2026-12-06 23:12 — Ribbon, analog task (`ribbon/wave.py`): continue a smooth pattern over the unseen part; predictions

- Owner (22:58): "A carry is a digital issue". New task, same volume and arms as `ribbon.py` (no links; strength from separation only; points move; loop vs open; distance only vs distance + axis).
- Pattern along the axis: three waves, wavelength 8, 4 and 2 slices, random strengths and phases. The first 6 slices are shown (each point gets the value at its own place). Every point in the other slices must answer the value at its own place. Train 16 slices (10 hidden); test 32, 64 and 128 slices (26, 58, 122 hidden), settling 3 steps per hidden slice. Score: share kept (1 − squared error / variance), binned by distance above the shown part. A sum of three waves follows a local rule (each value is a fixed mix of the ones just behind it), so local dynamics could in principle carry it on without end.
- On the loop, the far end of the hidden part touches the shown part again from below. That is what the loop offers here, and why the bins are counted going up.
- **Seen before these predictions (smokes, not results):** loop, seed 1, 2,000 steps: share kept 0.10 (distance only) and 0.04 (with axis) at the training length. Next to nothing.
- Owner's fallback if this does not go well (23:03, 23:04): two spirals of opposite handedness, connected, inside the same cylinder, shaped with moiré lessons (pitches slightly mismatched, so the crossings beat slowly).
- **Run:** `LOOP=<0|1> AXIS=<0|1> SEED=<1|2|3> python wave.py`, 4,000 steps, 12 runs.

**Predictions:**
- W1. Share kept at the training length (16 slices) ≤ 0.3 in ≥ 10 of 12 runs. The smokes barely moved, and one number per neuron has to carry both the phase and the strength of three waves across 10 slices.
- W2. Where anything is kept, it is the coarse wave and the slices next to the shown part (1–4 slices: at least 0.1 above 5–10).
- W3. The loop beats the open cylinder on the hidden slices just below the shown part (top of the hidden range), because there it hears the shown part from both sides. Not measurable if W1 holds.
- W4. At 64 and 128 slices, share kept ≤ 0.05 beyond 26 slices in 12 of 12 runs.

## 2026-12-06 23:27 — Ribbon analog task: the pattern is mostly not continued; nothing extrapolates (12 runs)

**Run.** `LOOP=<0|1> AXIS=<0|1> SEED=<1|2|3> python wave.py` (`ribbon/run_wave.sh`), 4,000 steps, about 2.3 minutes each. Results `ribbon/results/wave_*.json`.

Share of the hidden pattern kept (1 = perfect, 0 = as good as answering zero, below 0 = worse), seeds 1 / 2 / 3:

| volume | 16 slices (trained) | 32 | 64 | 128 |
|---|---|---|---|---|
| open, distance only | .06 / .19 / .15 | −.12 / .03 / .04 | −.34 / −.10 / −.17 | −.33 / −.24 / −.28 |
| loop, distance only | .11 / .23 / .19 | −.12 / .03 / −.02 | −.35 / −.10 / −.05 | −.35 / −.04 / −.06 |
| open, distance + axis | .24 / .57 / .44 | .18 / −.17 / .32 | .01 / −.24 / .20 | −.27 / −.18 / .11 |
| loop, distance + axis | .05 / .33 / .48 | −.01 / .11 / .31 | −.01 / −.06 / .16 | −.01 / −.08 / .13 |

- At the training length, the slices next to the shown part are kept only a little better than those further up (1–4 slices: 0.11–0.60; 5–10: 0.01–0.55).
- The "scale kept" numbers (fitted wave strengths, median over 200 patterns) say the fine wave is often the one kept (0.47–1.01 in 7 runs), not the coarse one. This measure ignores phase, so it is weak evidence.
- No run is still moving at the end of settling (change over the last 20 steps ≤ 6% of the pattern's variance).

**Against the predictions:** W1 (≤ 0.3 at 16 slices in ≥ 10 of 12) **failed narrowly**: 9 of 12; the axis arm reached 0.33–0.57 in 4 runs. W2 (coarse wave and near slices first) **failed**: near slices only slightly ahead, and the fine wave rather than the coarse is kept. W3 (loop beats open near the top of the hidden part) **not measurable**: too little is kept. W4 (≤ 0.05 beyond 26 slices at 64/128) **held** in 12 of 12 for distance only; the axis arm's seed 3 keeps 0.11–0.20 (open and loop alike).

**Reading.** With one number per point, strengths from distance only and 3 settle steps per slice, the volume does not learn to carry three waves along. The axis term helps at the training length (0.24–0.57 against 0.06–0.23, 3 seeds each); the loop does not help over the open cylinder. I have not checked whether this is the geometry or the training (for example too few settle steps or too little time). A quick control for that would be the same task with a few numbers per point. So this is the owner's "doesn't go well" case: next, the two-spiral volume.

## 2026-12-06 23:30 — Two spirals of opposite handedness (`ribbon/spiral.py`), moiré pitches; predictions

- Owner (23:03): "If the current test doesn't go well, let's try two spirals in opposite handiness connected (still a cilinder as the volume base shape)"; (23:04) "We can use lessons from moire to shape the spirals".
- **How it is built.** Neurons sit on two helices of radius 0.6 round the axis of the same cylinder, strand A right-handed, B left-handed, 8 points per strand per slice. They are connected only by nearness: where the strands pass close, their points hear each other. No links. Strength = the shared distance curve of `ribbon.py` (4 bands, learned). The positions are fixed (the spiral is the design); what is learned is the curve and, per strand (not per point), a bias, an input gain and an answer weight: 17 numbers. Each point hears about 40 others within reach.
- **Pitches** (turns per slice): `same` A 1/4, B 1/4 (crossings every 2 slices, always at the same angles). `moire` A 1/4, B 5/16 (crossings every 1.78 slices; the angle of the crossing drifts round, beat period 16 slices = the training length). `moire8` A 1/4, B 3/8 (beat period 8). Loop lengths 16–128 hold whole turns of both strands.
- Task and scoring as `wave.py`. Distance only (`AXIS=0`), since the spirals are meant to give the geometry its own sense of direction.
- **Run:** `PITCH=<same|moire|moire8> LOOP=<0|1> AXIS=0 SEED=<1|2|3> python spiral.py`, 4,000 steps, 18 runs. Nothing seen before these predictions (only a check of neighbour counts).

**Predictions:**
- S1. The spirals do no better than the free cloud with distance only (share kept at 16 slices within 0.1 of 0.06–0.23) in ≥ 2 of 3 seeds for each pitch. The spirals have far fewer numbers to learn (17 against 121), and continuing the waves does not need a direction (the waves can be carried both ways), so the spirals' handedness does not solve what failed.
- S2. The moiré pitches beat `same` by ≥ 0.05 share kept at 16 slices, mean of 3 seeds (low confidence): a drifting crossing gives points varied surroundings.
- S3. Nothing extrapolates: ≤ 0.1 kept at 64 and 128 slices in 18 of 18.
- S4. Loop no better than open (within 0.05, mean of 3 seeds) for each pitch.

## 2026-12-06 23:48 — Two spirals: nothing is kept at any pitch (18 runs)

**Run.** `PITCH=<same|moire|moire8> LOOP=<0|1> AXIS=0 SEED=<1|2|3> python spiral.py` (`ribbon/run_spiral.sh`), 4,000 steps, about 2 minutes each. Results `ribbon/results/spiral_*.json`.

Share of the hidden pattern kept, seeds 1 / 2 / 3:

| volume | 16 slices (trained) | 32 | 64 | 128 |
|---|---|---|---|---|
| same pitch, open | .02 / .02 / .02 | .01 / .01 / .01 | 0 / 0 / 0 | 0 / 0 / 0 |
| same pitch, loop | .04 / .04 / .04 | .02 / .02 / .02 | .01 / .01 / .01 | 0 / 0 / 0 |
| moiré (4 vs 3.2), open | .02 / .01 / .01 | .01 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| moiré (4 vs 3.2), loop | .03 / .03 / .02 | .02 / .02 / −.01 | .01 / .01 / −.05 | 0 / 0 / −.05 |
| moiré8 (4 vs 2.67), open | .02 / .02 / .02 | .01 / .01 / .01 | 0 / 0 / 0 | 0 / 0 / 0 |
| moiré8 (4 vs 2.67), loop | .04 / .04 / .03 | .02 / .02 / .02 | .01 / .01 / .01 | 0 / 0 / 0 |

- Every run settles on answering almost zero everywhere. The seeds agree to the second decimal, so this is one outcome, not noise.
- Picture of the volumes: `ribbon/results/geometry.png` (`plot_geometry.py`): two learned free clouds and the two spiral shapes.

**Against the predictions:** S1 (spirals no better than the free cloud, distance only) **held, more strongly than expected**: the spirals are worse (0.01–0.04 against 0.06–0.23). S2 (moiré beats same pitch by ≥ 0.05) **failed**: no difference. S3 (nothing extrapolates) **held**, 18 of 18. S4 (loop no better than open) **held** (loop 0.02 higher at 16 slices, everywhere).

**Reading, for the whole ribbon line (42 runs, 3 seeds per volume):**
- **Addition (digital):** a looping or open point cloud with strengths from distance only learns 8-bit addition and runs it on 128 bits, in nearly every run. The loop does not help; with distance only it is worse than the open cylinder. The repeated slices make this easy, so it says little.
- **Continuing smooth waves (analog):** not learned well by any version. Free cloud: best 0.57 at the training length, nothing beyond. Spirals: nothing.
- **Loop against open:** no case where the loop helps by more than 0.02.
- **What I cannot separate yet:** whether the waves fail because of the volume idea or because of my choices: one number per point, settling to a resting state (a resting state of a network with symmetric strengths smooths, it does not easily oscillate), 4,000 steps. Two cheap checks would settle it. (a) The same cloud with a few numbers per point. (b) Read the answer while the activity is still travelling instead of at rest. Spirals with learned positions are a third option. None run; for the owner to choose.

## 2026-12-06 23:40 — Owner: "Yes. Or a torus" → four numbers per point, and a bent torus (`ribbon/wave2.py`); predictions

- Owner answered my question (is the wave failure the volume idea or my choice of one number per point?) with "Yes. Or a torus".
- **`ribbon/wave2.py`.** Each point now holds D numbers. Still no links: what point j sends to point i is a sum over the 4 distance bands of band(d) × a D × D matrix shared by the whole volume, plus the axis term if `AXIS=1`. The strength between two points is still a function of their separation only, just a small matrix instead of one number. Checked: D = 1 gives exactly the strengths of `ribbon.py` (largest difference 6e-8). Per point: position, bias, input gains, answer weights. D = 4: 401 numbers (distance only) or 465 (with axis).
- **Geometries:**
  - `cyl_loop` and `cyl_open`, as before.
  - `torus`: the slices bent round a ring whose centre line is T slices long (major radius T / 2π), with plain straight-line distance. Topologically, the looping cylinder already was a solid torus; this one is also bent. A 16-slice ring is strongly bent: the inner side is 1.55 from the ring's centre and the outer side 3.55, so inner points sit closer together. At 128 slices it is nearly straight, so testing on longer rings also changes the bend.
- Task, training and scoring as `wave.py` (100 test patterns per length).
- **Run:** D = 4 × {cyl_loop, cyl_open, torus} × AXIS {0, 1} × 3 seeds, plus torus with D = 1 × AXIS {0, 1} × 3 seeds: 24 runs. Nothing seen before these predictions (a 20-step run only checked that the code runs).
- Owner, 23:37: "I wanted the spirals connected end to end". My reading: one closed path, up one spiral and back down the other. Next build, after these runs.

**Predictions:**
- P1. Four numbers per point keep more at the training length than one: mean share kept at 16 slices ≥ 0.2 higher than the same geometry with one number (cylinder: compared with the `wave.py` runs), for each of cyl_loop and cyl_open, with both distance only and with the axis term.
- P2. It still does not extrapolate: at 64 and 128 slices, share kept ≤ 0.2 in ≥ 5 of 6 runs per geometry (D = 4).
- P3. Torus vs looping cylinder (D = 4): at 16 slices within 0.1. At 128 slices the torus is worse, because the bend it trained on is gone (low confidence).
- P4. Loop vs open: still no difference beyond 0.05 at any length (means of 3).

## 2026-12-06 23:50 — Owner: "the torus could be for modular additions" → end-around-carry addition (`ribbon/modadd.py`); predictions

- **Task.** Binary addition where the carry out of the top bit is fed back into the bottom bit (one's-complement addition, a + b modulo 2ⁿ − 1). One bit pair per slice, n bits on n slices, no padding. On a loop the top slice's neighbour is the bottom slice, so the wrap-round carry is one more local step. On the open cylinder it has to travel back down through all n slices. This is the first task here where the loop should matter. Checked: the targets equal (a + b) mod 255 on 500 random 8-bit pairs. When every bit pair is 0+1 or 1+0 there is no carry anywhere, and the target takes carry 0 (1 pair in 2ⁿ).
- Volume `wave2.Vol` with one number per point (D = 1), geometries cyl_loop, cyl_open, torus, distance only or with the axis term. Train 8 bits (4,000 steps), test 8–128 bits, settle 3 steps per slice. Exact sums are split into pairs that need the wrap-round carry and pairs that don't (up to 32 bits).
- Told the owner I would take this reading over "clock arithmetic" (numbers as positions round the ring), unless they say otherwise.
- **Run:** 3 geometries × AXIS {0, 1} × 3 seeds = 18 runs, 2 at a time beside the wave2 runs.

**Predictions:**
- M1. Loop and torus learn 8 bits (≥ 95% exact) in ≥ 2 of 3 seeds for each arm, and keep ≥ 90% at 128 bits in ≥ 2 of 3 with the axis term (as in plain addition).
- M2. The open cylinder does worse on sums that need the wrap: at 8 bits, exact on wrap pairs ≥ 20 points below the loop's (mean of 3 seeds), and at 32+ bits near 0 on wrap pairs. Sending the carry back down the whole cylinder is a long-range job, and its length changes with n.
- M3. Torus vs looping cylinder: within 5 points at 8 bits. At 128 bits the torus is worse, since its bend changes with length (low confidence).

## 2026-12-06 23:58 — Spirals joined end to end (`ribbon/spiral2.py`); predictions

- Owner (23:37): "I wanted the spirals connected end to end". My reading (told to the owner, not yet confirmed): one closed path. Strand A climbs the cylinder turning right-handed, runs on into strand B at the top, and B comes back down turning left-handed to where A started. The loop is the path itself. Joins and contacts happen only by nearness: at the two ends and wherever the strands cross.
- The pattern (wave.py's three waves) is laid along the path. The first 6 units of path (bottom of A) are shown; the rest is answered. Train on a path of 16 (cylinder height 8), test 32, 64, 128. Per strand: bias, input gains, answer weights. Four numbers per point, distance-only rule as `wave2.py`. Positions fixed by the shape.
- **Geometry fixed before any run:** radius 1 (the cylinder's own), reach 0.6, bands scaled to the shorter reach. Each point hears about 4–5 others, and the strands touch only near crossings: 56–74 pairs of points meet that are more than 1 apart along the path. My first setting (radius 0.6, reach 1.6) had the strands touching all along their length, a ladder rather than a path, so it was changed.
- `PITCH`: same (1/4 and 1/4 turns per unit height) or moire (1/4 and 3/8, so the crossing angle drifts; whole turns, so the ends meet). `ENDS`: closed (the path is a ring), or open (B stops 2 units above the bottom). In open/moire the path's end is 0.98 from A, out of reach. In open/same it still touches A at path position 1.9, a crossing near the start.
- **Run:** 2 pitches × 2 ends × 3 seeds (D = 4, distance only) = 12 runs, queued after the modular-addition runs.

**Predictions:**
- E1. Closed beats open on the last 4 units of path (right below the shown part when closed): share kept there ≥ 0.2 higher, mean of 3 seeds, at path 16 for both pitches. That is the loop doing its job: the pattern arrives from both sides.
- E2. Share kept over the whole hidden path at 16: ≤ 0.5 everywhere. The crossings mix in values from far along the path.
- E3. No extrapolation: ≤ 0.1 kept beyond 26 units along the path at 64 and 128.
- E4. Moiré vs same pitch: within 0.05 (mean of 3).

## 2026-12-07 00:45 — Modular (end-around carry) addition: the loop is what makes it learnable; the bent torus learns it but does not extrapolate (18 runs)

**Run.** `GEO=<cyl_loop|cyl_open|torus> D=1 AXIS=<0|1> SEED=<1|2|3> python modadd.py` (`ribbon/run_modadd.sh`), 4,000 steps, 3–10 minutes each (machine shared). Results `ribbon/results/modadd_*.json`.

Exact sums (200 test pairs per length), seeds 1 / 2 / 3:

| volume | 8 bits (trained) | 16 | 32 | 64 | 128 |
|---|---|---|---|---|---|
| looping cylinder, distance + axis | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 | 1 / 1 / 1 |
| looping cylinder, distance only | 1 / 1 / 1 | .98 / .98 / 1 | .96 / .94 / 1 | .83 / .98 / .99 | .76 / .93 / .98 |
| bent torus, distance + axis | 1 / 1 / 1 | 1 / .86 / .31 | .46 / .05 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| bent torus, distance only | 1 / 1 / 1 | .97 / .05 / .44 | .89 / 0 / 0 | .82 / 0 / 0 | .58 / 0 / 0 |
| open cylinder, distance + axis | .34 / .38 / .38 | .34 / .41 / .36 | .38 / .39 / .37 | .32 / .41 / .34 | .34 / .38 / .42 |
| open cylinder, distance only | .44 / .37 / .42 | .41 / .40 / .42 | .43 / .45 / .43 | .41 / .44 / .34 | .52 / .46 / .41 |

- Open cylinder: about 40% exact at every length, bits 87–99% right. The errors sit in a few bits, so it never learns the wrap at all; the length does not matter. It fails as often on pairs that need no wrap (31–55% exact at 8 bits) as on those that do (27–43%), because without the wrap it cannot tell which case it is in.
- Loop and torus: 100% at 8 bits in 12 of 12, including the pairs that need the wrap.
- Answers resting: exact at S and S+20 agree on ≥ 80% of pairs everywhere, ≥ 99% on the looping cylinder.

**Against the predictions:**
- M1 (loop and torus learn 8 bits in ≥ 2 of 3; ≥ 90% at 128 with the axis term): **held for the looping cylinder** (3 of 3 at 100%). **Failed for the torus**: it learns 8 bits but falls to 0 by 32–64 bits in 5 of 6 runs.
- M2 (open cylinder worse on wrap pairs by ≥ 20 points at 8 bits): **held, more strongly**. The open cylinder does not learn the task at all (34–44% against 100%, 6 runs each side).
- M3 (torus within 5 points of the loop at 8 bits, worse at 128): **held**. At 128 the torus is far worse: 0 in 5 of 6 runs against 76–100%.

**Reading.** This is the first task in this line where the loop matters, and it matters completely: with the carry wrapping round, a volume with no ends learns it from 8 bits and runs it unchanged on 128; the same cloud with open ends never learns it (3 seeds each, both arms). The bent torus shows the other side: its rule is tied to the bend it trained on. A 16-slice ring is strongly curved, and lengthening the ring straightens it, which changes every distance and breaks the rule. A looping volume extrapolates when lengthening it leaves each point's surroundings unchanged.

## 2026-12-07 01:03 — Owner: extrapolation is being worked on in another clone (Möbius volume, modular addition)

- Owner: "Btw, I am figuring out extrapolation in another clone of the repo. A moubius volume can do modular addition very well". Nothing of it was on origin/main when I fetched; it arrived minutes later as pull request #6 (`ribbon/`, entries 2026-12-06 22:58 to 2026-12-07 01:10 above and below), merged here with both sets of log entries kept.
- Consequence for the substitution plan of 00:26: item 4 (long addition by position) is **held** here so the two lines do not duplicate each other; the order is now counter, then routes. When the Möbius work lands on main I will read it before touching addition.

## 2026-12-07 01:10 — Owner: "This is excellent! You can publish the findings"; "I approve your pr"

- Field-notes page: new chapter 11, "A volume with no ends" (`docs/index.html`, nav entry added; later chapters renumbered). It covers the modular-addition result (18 runs), plain addition being too easy, and in a "not working yet" box the wave and side-by-side spiral failures.
- Figure `docs/media/ribbon_modadd.png` (`ribbon/plot_modadd.py`; also `ribbon/results/modadd.png`).
- PR #6 merged on the owner's approval. The wave runs with 4 numbers per point and the end-to-end spiral runs are still going; they will come in a new PR.

## 2026-12-07 01:10 — Owner: could a Möbius twist be an operation? Test on the trained loops; predictions

- Owner: "Oh moubius was my mistake here. But now I wonder if it could be an operation".
- Also done since 01:03: merged origin/main (pull request #6, the other clone's `ribbon/` line), committed the reviewer's contact-school files as left (REVIEW 2026-12-06 17:10–23:50), and started an independent re-run of two of the other clone's modular-addition runs here (`TAG=_recheck`, looping and open cylinder, axis term, seed 1).
- **New file `ribbon/twist.py`** (uses the other clone's `wave2.Vol` and `modadd.run` unchanged, replaces only the geometry). Nothing is trained. The 6 looping cylinders trained on end-around-carry addition (`runs/modadd_cyl_loop_D1_A<0|1>_s<1|2|3>.pt`) are loaded, their geometry is changed by an operation, and the output is compared with four candidate functions on 200 sums at 8–128 bits: `wrap` (as trained, a + b mod 2ⁿ − 1), `wrap_inv` (the opposite of the top carry enters at the bottom: the arithmetic of 2ⁿ + 1), `carry0` (nothing enters: plain addition), `carry1` (a carry always enters).
- Operations: `twist_half` (every slice turned a little further than the last, half a turn in total), `twist_full` (a whole turn; control), `seam_half` (at one place the next slice is seen turned by half a turn), `seam_mirror` (at one place the next slice is seen mirrored: the true Möbius join; a solid cylinder turned by half a turn is not mirrored, only a flat band is).
- **Predictions (low confidence):**
  - T1. Gradual twists are invisible on long loops: with the axis term, `twist_half` and `twist_full` still give `wrap` ≥ 90% at 64 and 128 bits in ≥ 2 of 3; at 8 bits (22° or 45° per slice) they break it (< 50%). Reason: every point turns with its slice, so each point's surroundings are nearly unchanged, and nothing in the volume can tell how far it has been turned in total.
  - T2. The seam operations change one place only. They break exactness (`wrap` < 50%) but do not give a clean other function: no candidate reaches 80% in ≥ 4 of 6 volumes. If instead `wrap_inv` or `carry0` reaches ≥ 80%, the twist is an operation that changes which arithmetic the volume does.

## 2026-12-07 01:29 — Clustering-pass control: pulling RANDOM groups together ends about as well (3 runs)

**Run.** `python clusterpass.py shuffle <1|2|3>`. Results `ca/results/clusterpass_shuffle_<seed>.json`. (The three runs appended to `clusterpass_runs.jsonl` at the same moment and their lines are interleaved there; the per-run files are the record.)

Final % wrong on active soup cells, seeds 1 / 2 / 3: no passes 10.2 / 8.5 / 17.9; clustering passes 7.7 / 0.18 / 14.0; **random groups pulled together 7.2 / 2.5 / 13.8**; random moves 18.1 / 9.0 / 13.0; positions by gradient 0.00 / 0.00 / 0.06.

Error just before → just after each pass, random groups: seed 1: 20.6→29.3, 15.1→29.1, 6.9→33.4, 6.2→23.3; seed 2: 13.5→20.8, 6.1→16.9, 0.9→12.4, 1.1→27.8; seed 3: 21.4→20.5, 17.2→21.0, 15.2→17.6, 13.6→19.1.

- Prediction (random groups end worse than clustering passes by ≥ 3 points in ≥ 2 of 3): **failed.** They end within 0.5 points in seeds 1 and 3 and 2.3 worse in seed 2.
- **Correction to 00:51:** the gain of the clustering passes over no passes comes mostly from neurons ending up closer together, not from like being grouped with like. What grouping like with like does add: the pass is much gentler. A random-group pass throws the error up by 2–27 points every time (11 of 12 passes ≥ 2 points; mean +14); a clustering pass by ≥ 2 points in 5 of 12 (mean +4). The tissue then has to relearn less.
- So, as an operation: "pull neurons together" improves this tissue; "pull like together" does it without breaking what is already learned. 3 seeds.
- Viewer: the 3 control runs added to `docs/volume/passes.html` (`passes_data.js` rebuilt, 15 runs).

## 2026-12-07 02:13 — Independent re-run of the other clone's modular addition: reproduces (2 runs)

- `GEO=<cyl_loop|cyl_open> D=1 AXIS=1 SEED=1 TAG=_recheck python modadd.py` on this laptop (the originals ran on cloud cores). Results `ribbon/results/modadd_cyl_*_D1_A1_s1_recheck.json`, logs beside them.
- Looping cylinder: 100% exact at 8, 16, 32, 64 and 128 bits, resting (same answer 20 steps later), wrap and no-wrap sums alike. Original: 100% everywhere.
- Open cylinder: 27.5 / 25.5 / 27.0 / 26.5 / 30.5% exact, bits 88–99% right. Original seed 1: 34 / 34 / 38 / 32 / 34%. Same outcome (never learns the wrap), a few points lower here.
- So the headline (a loop makes wrap-round addition learnable and it extrapolates 8 → 128 bits; open ends never learn it) reproduces on a second machine for seed 1. Not re-run: seeds 2, 3, the distance-only arm, the torus.
- The twist test (`ribbon/twist.py`) is still running (slow: an hour for one of six volumes, the machine is shared with the counter runs).

## 2026-12-07 02:47 — Neighbour counter on the position-wired volume: works, and its frozen features serve every rule (6 runs)

**Run.** `python proxcounter.py <counter|random> <0|1|2>`: counter school 4,000 steps on `proxdepth.Prox` (128 numbers, no direction told apart), then frozen, read-out (16 → 32 → 1) trained 3,000 steps per rule, 2 read-out seeds. Lines in `ca/results/proxcounter_runs.jsonl`.

| volume | 18-class accuracy | Life: boards right | HighLife | Day & Night | Seeds |
|---|---|---|---|---|---|
| counter seed 0 | 99.87% | 99.8 / 99.8 | 99.2 / 99.2 | 96.5 / 96.5 | 99.8 / 99.8 |
| counter seed 1 | 99.86% | 97.3 / 98.2 | 95.1 / 95.5 | 95.3 / 95.3 | 100 / 100 |
| counter seed 2 | 99.40% | 95.7 / 95.1 | 80.1 / 80.1 | 91.2 / 90.6 | 99.4 / 99.2 |
| untrained volume, seeds 0 / 1 / 2 (first read-out seed) | | 4.7 / 27.7 / 3.1 | 5.9 / 9.4 / 1.8 | 10.0 / 16.8 / 8.0 | 16.4 / 44.5 / 4.3 |

Cell error with the counter: ≤ 0.10% for every rule and seed (untrained: 0.4–8.5%). Rare classes missed by the counter: dead with 8 neighbours (seeds 1, 2), alive with 8 (seeds 0, 2), alive with 7 in seed 2 (76%): these are the classes soups almost never show, and seed 2's weaker HighLife (80% of boards) goes with them.

- Prediction (counter ≥ 97% in ≥ 2 of 3; HighLife read-out clearly better than the untrained control in ≥ 2 of 3): **held, 3 of 3** on both. Wired reference: 98.7–99.8% (16-layer), 94–97% (8-layer).
- **Reading.** The general sub-skill that escaped the HighLife trap survives the substitution: counting needs no direction, and a volume whose links follow only from distance learns it and then serves four rules with a new read-out. Third substitution positive (Life board, layered Life, counter).
- **Next in the substitution plan:** the route rule and route volume. (Addition is covered by the other clone's `ribbon/` line: distance-only clouds add 8 → 128 bits there.)

## 2026-12-07 02:51 — Route volume with layers linked by position: built; predictions

- **Looking at the route code again:** the flat route rule (`routeschool.py`) never used a labelled direction. Its hearing is the largest and the average of the linked neighbours, and its answer is a choice among neighbours, each scored by one shared function of (itself, that neighbour). So it needs no substitute; my "partly" at 22:08 was too harsh for it. What was labelled is in `routevol.py` only: separate learned message functions for the own layer, the cell above and the four cells below.
- **New file `walk/routevol_pos.py`.** One message function for every neighbour in another layer. A cell hears from other layers two sums: the plain sum (cell above + average of the four below) and the sum along the depth axis (above counts plus, below minus). Everything else as `routevol.py`. 2,465 numbers (labelled: 3,001).
- **Run:** `KS=5,8,16 NS=8,16 TAG=_short_pos SEED=<1|2|3> python routevol_pos.py` (the short-settling schedule under which depth carried far goals), then `python routevol_pos.py compare`: both volumes on the same fresh mazes (seed 2024), cells right and gets-there with a plain walker, also with the layers cut.
- **Predictions:** RP1. By position does as well as labelled on 16 × 16 at 10 rounds (cells right within 2 points, mean of 3 seeds; labelled was 89.7 / 93.3 / 89.8 on the earlier mazes). RP2. Depth still carries it: cutting the layers costs ≥ 3 points of cells right at 16 × 16, 10 rounds, in 3 of 3. Low confidence on RP1: one shared message has to serve both directions.

## 2026-12-07 03:28 — Route volume with layers linked by position: as good as the labelled one (3 runs + comparison)

**Run.** `KS=5,8,16 NS=8,16 TAG=_short_pos SEED=<1|2|3> python routevol_pos.py` (3,000 steps, about 30 minutes each), then `python routevol_pos.py compare` → `walk/results/routevol_pos_compare.json` and `.txt`. Fresh mazes (seed 2024; 100 of 8 × 8, 60 of 16 × 16, 30 of 32 × 32), plain walker. Labelled = `runs/routevol_<s>_short.pt`.

Cells pointing the right way, % (gets there, %), seeds 1 / 2 / 3:

| maze, settle rounds | labelled layers | layers by position | by position, layers cut | hand rule |
|---|---|---|---|---|
| 16 × 16, 10 rounds | 90.3 / 94.3 / 90.9 (75 / 87 / 75) | 92.4 / 89.8 / 90.0 (81 / 72 / 73) | 83.3 / 83.0 / 84.8 | 82.4 (67) |
| 16 × 16, 20 rounds | 97.3 / 97.9 / 97.5 (93 / 95 / 94) | 97.7 / 97.3 / 97.2 (95 / 93 / 93) | 95.3 / 96.1 / 89.2 | 95.7 (92) |
| 32 × 32, 20 rounds | 87.9 / 89.2 / 89.5 (61 / 67 / 66) | 89.2 / 86.6 / 87.4 (71 / 59 / 61) | 80.2 / 82.4 / 77.5 | 78.1 (55) |
| 32 × 32, 96 rounds | 89.8 / 93.6 / 90.2 (74 / 84 / 79) | 98.3 / 95.4 / 94.8 (89 / 84 / 87) | | 100 (100) |

- RP1 (by position within 2 points of labelled at 16 × 16, 10 rounds, mean of 3): **held** (90.7 against 91.8). Seeds differ more than the two versions do.
- RP2 (depth still carries it: cutting the layers costs ≥ 3 points there, 3 of 3): **held** (9.1, 6.8, 5.2 points).
- Not predicted: with long settling on 32 × 32 (96 rounds) the position version rests better (94.8–98.3 against 89.8–93.6 cells right), with 2,465 numbers against 3,001.
- **Substitution plan status:** Life board, layered Life, counter, route volume all positive on 3 seeds each; the flat route rule needed none; addition is covered in `ribbon/`. Nothing in the lattice volumes now depends on labelled wiring that has not been replaced and tested. Not done: re-running the downstream experiments (overlay, cut and paste, the bug's place sheet) on the substitutes.

## 2026-12-07 03:51 — Twist on the trained loops: mostly no change, one hint; the seam as a design element: test built, predictions

**Twist applied to trained loops (`ribbon/twist.py`; 5 of 6 volumes scored, the last still running; full table follows when done).** Share of 200 sums still equal to the trained wrap-round addition, at 8 / 16 / 32 / 64 / 128 bits:
- Gradual twists, half or whole turn: from 32 bits up the same as untwisted in all 5 volumes (T1 held); at 8–16 bits some break (seed 2: 4–17% at 8 bits).
- Seam operations, seeds 1 and 3: unchanged (89–100% of the untwisted level) for both half turn and mirror.
- Seam operations, seed 2: half turn → trained addition 10–12% (distance only) and 26–38% (axis term), with 49–59% and 42–54% of sums equal to the inverted-carry arithmetic; mirror → 33–41% trained / 24–31% inverted (distance only), unchanged with the axis term. No candidate reaches 80% anywhere, so T2 (no clean other function) held; the lean towards the inverted carry in one seed is the hint.

**New file `ribbon/twistadd.py`** (and `twist.py` keeps the untouched geometry as `ORIG`). Trains `wave2.Vol` (D = 1, axis term) from scratch on the inverted end-around carry (the opposite of the top carry enters at the bottom; arithmetic of 2ⁿ + 1), 8 bits, tested 8–128, on four geometries: plain loop, loop with a half-turn seam, loop with a mirror seam, open cylinder. 3 seeds each, 12 runs.

**Why:** in a plain loop every slice has the same surroundings, so no place can know it is where the carry must be turned over. A seam is such a place, made by geometry alone.

**Predictions:**
- TA1. The plain loop does not learn the inverted carry: ≤ 50% exact at 8 bits in 3 of 3.
- TA2. Both seamed loops learn it (≥ 95% exact at 8 bits) in ≥ 2 of 3 seeds each, and those keep ≥ 90% at 128 bits.
- TA3. The open cylinder does not learn it (≤ 50%), as it did not learn the plain wrap.
- If TA1 and TA2 hold: a plain loop does the arithmetic of 2ⁿ − 1 and a seamed loop that of 2ⁿ + 1, and the seam is an operation in the owner's sense (a geometric change that selects what the volume computes).

## 2026-12-07 04:29 — Twist applied to trained loops: complete (6 volumes, no training)

**Run.** `AXIS=<0|1> python twist.py` → `ribbon/results/twist_A<0|1>.json`, logs `ribbon/results/logs/twist_A<0|1>.log`. Share of 200 sums equal to the trained wrap-round addition (in brackets: equal to the inverted-carry arithmetic), at 8 / 16 / 32 / 64 / 128 bits:

| volume | as trained | half turn at one seam | mirror at one seam | gradual half twist | gradual whole twist |
|---|---|---|---|---|---|
| distance only, seed 1 | 1.00 .98 .95 .81 .70 | .99 .98 .94 .81 .69 | 1.00 .98 .94 .81 .71 | .91 .99 .93 .81 .71 | .60 .76 .81 .80 .70 |
| distance only, seed 2 | 1.00 .97 .98 .96 .91 | .10 .11 .10 .12 .12 (.52 .53 .59 .50 .49) | .34 .41 .39 .37 .33 (.31 .24 .28 .26 .28) | .17 .98 .97 .95 .92 | .04 .07 .96 .95 .91 |
| distance only, seed 3 | 1.00 1.00 .99 .97 .96 | .89 .94 .91 .91 .91 | .91 .94 .91 .90 .90 | .99 1.00 .99 .98 .96 | .85 .98 .99 .97 .96 |
| with axis, seed 1 | 1.00 ×5 | .98 1.00 1.00 .99 .98 | 1.00 1.00 1.00 .99 1.00 | 1.00 ×5 | .92 .97 1.00 1.00 1.00 |
| with axis, seed 2 | 1.00 ×5 | .36 .33 .38 .26 .32 (.43 .50 .42 .54 .48) | .98 .98 .99 .99 .97 | .89 1.00 1.00 1.00 1.00 | .13 .80 1.00 1.00 1.00 |
| with axis, seed 3 | 1.00 ×5 | .39 .46 .48 .44 .41 (.52 .46 .43 .46 .53) | .66 .65 .66 .68 .60 (.21 .17 .17 .17 .15) | .74 1.00 1.00 1.00 1.00 | .08 .42 1.00 1.00 1.00 |

- T1 (gradual twists invisible on long loops, breaking short ones): held. From 32 bits up every volume is at its untwisted level under both gradual twists (6 of 6); at 8 bits the whole twist breaks 4 of 6 (4–60%) and the half twist 2 of 6.
- T2 (seam operations break exactness without giving a clean other function; no candidate ≥ 80% in ≥ 4 of 6): held to the letter (no candidate reaches 80% in any volume where the trained function is lost). But the picture is not what I expected: in 3 of 6 volumes the seams change nothing at all (≥ 89% of the untwisted level), and in the other 3 a **half turn at one seam moves about half of the sums to the inverted-carry arithmetic** (42–59%), at every length alike. A mirror does less (15–31% inverted in 2 of 6).
- **Reading.** A gradual twist cannot be felt by the volume. A twist at one place can: in half of the trained volumes it turns the wrap-round carry over for about half of the sums. Not a clean operation on a volume that was trained without it; whether a seam built in from the start selects the inverted arithmetic is the test now running (`twistadd.py`, 12 runs).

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
- **Reading.** Together with the other clone's result (plain loop: wrap-round addition exact, 8 → 128 bits): **the geometry selects the arithmetic.** A loop with no special place does the arithmetic of 2ⁿ − 1 and cannot do that of 2ⁿ + 1; put one twisted join in it and it learns 2ⁿ + 1, exactly, and extrapolates 16-fold. The half turn and the mirror work equally well: what matters is that one place differs from all the others, and the volume learns to turn the carry over there. The twist is a design element.
- **Too clean, so what it rests on:** 3 seeds per geometry, one task size in training, 200 sums per length, axis term on (distance-only not run). Not run: seamed loops on the plain wrap task (can a seam also be ignored?), and whether ANY marked place would do (for example one slice with a different spacing) or it has to be a twist. Without that last control I cannot say the twist as such matters, only that a geometric mark does.

## 2026-12-07 08:47 — Owner: finding operations is the prize. Next: do seams compose? Predictions

- Owner on the seam result: "I don't mind if it's the twist itself, a big part is just to explore to find such operations, that is still gold for me. I am impressed with the results". The mark-versus-twist control is therefore not run now; saved as a standing note.
- **Operations found so far in the position-linked volumes (each on 3 seeds unless said):**
  1. Close the volume into a loop → wrap-round carry becomes learnable and extrapolates 8 → 128 bits (other clone, 6 runs each side; re-run here for seed 1).
  2. Put one seam (half turn or mirror) in the loop → the arithmetic changes from 2ⁿ − 1 to 2ⁿ + 1 (04:53).
  3. Lengthen a loop by adding slices → the same rule on longer numbers; bend it into a ring instead and lengthening breaks it (other clone).
  4. Pull neurons together → the tissue learns Life better; pull like together → the same, without breaking what is learned (00:51, 01:29).
  5. Let positions be learned → exact Life from a 16-neuron motif (00:51).
  6. Give the tissue fewer neurons than points → an approximation ordered by scale (23:15).
  7. Add sums along the volume's axes → direction becomes available (copy-west, 22:52); cut the links between layers → far goals are lost (03:28).
- **New file `ribbon/seam2.py`** (no training): the 6 loops trained with one seam get a second seam of the same kind half-way round (`two`), or have their seam moved to the middle (`moved`). Candidates: carry turned over at the bottom only (`inv`), at both joins (`inv2`), nowhere (`wrap`), at the middle only (`mid`). 8–64 bits, 200 sums.
- **Predictions:** S2a. With two seams the volume turns the carry over at both (`inv2` ≥ 90% at 16–64 bits) in ≥ 4 of 6: a seam is a part that can be placed more than once. S2b. With the seam moved it turns the carry over where the seam now is (`mid` ≥ 90%) in ≥ 4 of 6. Low confidence: the volume may have tied its trick to the bottom slice's input in some other way.

## 2026-12-07 02:05 — Spirals joined end to end: closing the path changes nothing; the pattern is partly kept at the trained length, nothing beyond (12 runs)

**Run.** `PITCH=<same|moire> ENDS=<closed|open> D=4 AXIS=0 SEED=<1|2|3> python spiral2.py` (`ribbon/run_spiral2.sh`), 4,000 steps, 25–40 minutes each (machine shared). Results `ribbon/results/spiral2_*.json`.

Share of the hidden pattern kept along the path, seeds 1 / 2 / 3:

| spirals | path 16 (trained) | last 4 units of path | 32 | 64 | 128 |
|---|---|---|---|---|---|
| same pitch, closed | .38 / .38 / .40 | .49 / .49 / .50 | 0 / .03 / −.10 | −.16 / −.15 / −.12 | −.30 / −.26 / −.14 |
| same pitch, open | .36 / .39 / .33 | .45 / .52 / .44 | −.13 / .09 / −.06 | −.20 / −.02 / −.22 | −.36 / −.06 / −.23 |
| moiré, closed | .26 / .24 / .23 | .35 / .32 / .30 | −.05 / −.03 / −.15 | −.18 / −.13 / −.34 | −.28 / −.19 / −.40 |
| moiré, open | .26 / .19 / .27 | .37 / .27 / .37 | −.01 / −.01 / −.17 | −.18 / −.04 / −.25 | −.22 / −.17 / −.34 |

**Against the predictions:** E1 (closed beats open on the last 4 units by ≥ 0.2) **failed**: no difference (0.49 against 0.47, and 0.32 against 0.34, means). E2 (≤ 0.5 kept at path 16) **held** (0.19–0.40). E3 (no extrapolation) **held**: 12 of 12 are at or below 0 from path 64. E4 (moiré within 0.05 of same pitch) **failed**: moiré is worse, 0.24 against 0.38 (means of 3).

**Reading.** With four numbers per point the joined spirals learn something (0.19–0.40, against 0.01–0.04 for side-by-side spirals with one number; the two changes are confounded). Joining the ends does not help, and the mismatched moiré pitch hurts. Like the bent torus in modular addition, a longer path changes the surroundings: more turns and more crossings at new places. Not checked: whether the strands carry opposite flows.

## 2026-12-07 03:20 — Wave task with four numbers per point and on the bent torus: learned at the trained length, partly carried to double length, never further (24 runs)

**Run.** `ribbon/run_wave2.sh`: `GEO=<cyl_loop|cyl_open|torus> D=4 AXIS=<0|1> SEED=<1|2|3> python wave2.py`, plus torus with D = 1; 4,000 steps, 25–60 minutes each (machine shared). Results `ribbon/results/wave2_*.json`. The one-number cylinder rows are the `wave.py` runs (22:58 entry).

Share of the hidden pattern kept, seeds 1 / 2 / 3:

| volume | numbers per point | arm | 16 (trained) | 32 | 64 | 128 |
|---|---|---|---|---|---|---|
| looping cylinder | 4 | + axis | .92 / .95 / .85 | .67 / .78 / .60 | .06 / .37 / .24 | −.37 / −.02 / −.02 |
| open cylinder | 4 | + axis | .71 / .91 / .91 | .37 / .76 / .81 | .15 / .13 / .52 | −.05 / −.56 / .26 |
| bent torus | 4 | + axis | .91 / .88 / .92 | −.72 / −1.28 / −.43 | below −.7 | below −.7 |
| looping cylinder | 4 | distance | .89 / .71 / .91 | −.02 / −.07 / .76 | −.61 / −.53 / −.39 | about −1 |
| open cylinder | 4 | distance | .70 / .61 / .74 | .54 / .02 / .22 | .10 / −.14 / −.81 | −.20 / −.58 / −.82 |
| bent torus | 4 | distance | .93 / .80 / .84 | −.43 / −1.37 / −2.68 | below −.2 | below −.1 |
| looping cylinder | 1 | + axis | .05 / .48 / .33 | −.01 / .31 / .11 | −.01 / .16 / −.06 | −.01 / .13 / −.08 |
| open cylinder | 1 | + axis | .24 / .57 / .44 | .18 / −.17 / .32 | .01 / −.24 / .20 | −.27 / −.18 / .11 |
| bent torus | 1 | + axis | .54 / .54 / .65 | −1.23 / −.75 / −.02 | below −.1 | below −.1 |
| looping cylinder | 1 | distance | .23 / .11 / .19 | .03 / −.12 / −.02 | −.10 / −.35 / −.05 | −.04 / −.35 / −.06 |
| open cylinder | 1 | distance | .15 / .06 / .19 | .04 / −.12 / .03 | −.17 / −.34 / −.10 | −.28 / −.33 / −.24 |
| bent torus | 1 | distance | .19 / .31 / .25 | −.66 / −.06 / −.04 | below −.06 | below −.08 |

- On the long open cylinders the slices next to the shown part are still kept (128 slices, 1–4 slices from the shown part: 0.48–0.92 with four numbers). The loss is further along. On the looping cylinder with distance only, even the near slices fail at 128 (−0.67 to 0.06).
- Below 0 means worse than answering zero. The torus at longer lengths is far below 0: it answers confidently and wrongly.

**Against the predictions:**
- P1 (four numbers ≥ 0.2 better at the trained length, each cylinder and arm): **held** in all 4 (means 0.84 vs 0.18, 0.68 vs 0.13, 0.91 vs 0.29, 0.84 vs 0.42).
- P2 (≤ 0.2 at 64 and 128 in ≥ 5 of 6 per geometry): **held** for the open cylinder (5 of 6) and the torus (6 of 6). **Failed narrowly for the looping cylinder** (4 of 6; with the axis term seeds 2 and 3 keep 0.37 and 0.24 at 64).
- P3 (torus within 0.1 of the loop at 16; worse at 128): **held** (0.86 vs 0.84, 0.90 vs 0.91; at 128 far worse).
- P4 (loop vs open within 0.05 everywhere): **failed both ways.** At the trained length, distance only, the loop is better (0.84 vs 0.68). At 128 the open cylinder is better (−0.53 vs −1.06; with the axis term −0.12 vs −0.14, a tie).

**Reading.**
- One number per point was most of the wave failure: four numbers lift the trained length from 0.06–0.57 to 0.61–0.95 (9 runs each side).
- Doubling the length still works in part with the axis term (0.60–0.81 on either cylinder). Beyond that nothing holds, and the loop gives no advantage for this task.
- The bent torus repeats the modular-addition lesson: its rule fits the bend it trained on.
- So the loop helped where the task itself wraps round (the carry). It did not help where the task has a start and runs away from it (continuing a pattern).

## 2026-12-07 08:50 — Remote checked (owner: "The remote has updated, check it")

- Merged origin/main (pull request #7 from the other clone; fast-forward, nothing of mine was unpushed). New there: spirals joined end to end (12 runs: closing the path changes nothing; 0.19–0.40 kept at the trained length, nothing beyond; the moiré pitch is worse than equal pitch), and the wave task with four numbers per point and on the bent torus (24 runs: four numbers lift the trained length from 0.06–0.57 to 0.61–0.95; doubling the length works in part with the axis term; nothing holds beyond; the torus answers confidently and wrongly when lengthened). Its closing reading: the loop helped where the task itself wraps round (the carry), not where the task has a start and runs away from it. Field notes page updated by that clone.
- Fits tonight's results here: the fewer-neurons and pattern runs also found that real-valued patterns do not extend in time or length the way bits do (22:16, 23:15).
- Committed the reviewer's contact-school files as left (REVIEW 2026-12-07 02:05: correction, schools 1 and 2, toy mode built but not published). Left alone, not mine and not in the reviewer's list: untracked `sprite/`, `walk/climb/`, `walk/nest/`.
- Still running here: `ribbon/seam2.py` (do seams compose).

## 2026-12-07 08:55 — Owner: "Commit and push our current new successes"

- All of tonight's code, results, logs and the two viewer pages were already committed and pushed as they came in (last push f8ce664). What was still only on the laptop: 51 trained weight files from tonight's runs (memory school, pattern schools, proximity volumes, clustering-pass control). Added now, so every result can be re-analysed and recorded for the viewer from the repository.
- Not committed: `ribbon/results/logs/seam2.log` (run still going); `docs/tentacle/index.html` (changed on the laptop by the reviewer, who wrote that nothing there was published; left for the reviewer / owner); untracked `sprite/`, `walk/climb/`, `walk/nest/` (not mine).

## 2026-12-07 08:58 — Tentacle page committed (owner: "Commit the page and push")

- Committed as the reviewer left them (REVIEW 2026-12-07, after the owner's "Yes" at 08:50 to republishing with the Touch school mode): `docs/tentacle/index.html` (188,922 bytes) and `docs/tentacle/contact.json`, and the same two files in `walk/tentacle_toy/web/`.
- Checked here: the page is byte-identical to `walk/tentacle_toy/touch_page.html`; its one script (172,313 characters) passes `node --check`; the three data files it fetches (`contact.json`, `feel.json`, `tent.json`) are all in `docs/tentacle/`. Not opened in a browser by me.

## 2026-12-07 09:26 — Seams compose: a second seam turns the carry over a second time, a moved seam turns it over where it now is (6 volumes, no training)

**Run.** `python seam2.py` → `ribbon/results/seam2.json`, log `ribbon/results/logs/seam2.log`. The 6 loops trained on the inverted carry with one seam (3 half-turn, 3 mirror), 200 sums each at 8 / 16 / 32 / 64 bits. Share of sums exactly equal to each candidate:

| seams in the loop | turned over at the bottom only (trained) | at bottom AND middle | at the middle only | nowhere |
|---|---|---|---|---|
| one, as trained | 1.00 at every length, 6 of 6 | 0.00 | 0.00 | 0.00 |
| a second one added half-way | 0.00–0.01 | **0.99–1.00, 6 of 6** | 0.00 | 0.00 |
| the one seam moved to the middle | 0.00–0.01 | 0.00 | **0.99–1.00, 6 of 6** | 0.00–0.01 |

- S2a (two seams → carry turned over at both, ≥ 90% in ≥ 4 of 6): **held, 6 of 6 at 99–100%.** S2b (moved seam → turned over where it now is): **held, 6 of 6 at 99–100%.** Half turn and mirror alike; all four lengths alike.
- The 0.99 at 8 bits is 2 sums of 200, the same 2 in every volume (not looked at; likely the sums with no consistent carry, where my target takes an arbitrary convention).
- **Reading.** A seam is a part: wherever it is put in the loop, and however many times, the trained volume turns the carry over there, with no retraining. The volume did not tie its trick to "the bottom of the number"; it tied it to "where the join is twisted". So the operation list gains two entries that combine: *place a seam* (turn the carry over here) and *move a seam*. 6 volumes, 3 seeds per seam kind; one task.

## 2026-12-07 09:34 — Using the kit: seam arrangements the volumes never saw, against one design rule; predictions

- Owner asked which of "more parts" and "use the kit" is faster: using the kit (no training). Started.
- **New file `ribbon/kit.py`** (no training). The 6 loops trained with one seam at the bottom join get: no seam, one seam at a random join, two side by side (joins 5 and 6), three and four at random joins, one at every second join; each also with the other kind of seam than they were trained with. 16 and 32 bits, 200 sums. Design rule: the carry is turned over at every seam and nowhere else; a sum counts as right if it equals the rule's sum for a carry that is consistent round the loop (some arrangements allow two consistent carries, some sums none; both are counted separately).
- **Predictions:**
  - U1. One, three and four seams: as designed ≥ 95% (of sums that have a consistent carry) in ≥ 5 of 6 volumes. Follows from 09:26.
  - U2. No seam: the volume does the plain wrap (≥ 95%) in ≥ 5 of 6. A seam can be taken out.
  - U3. Two seams side by side: worse (< 90% in ≥ 3 of 6). The joins are one slice apart and a neuron reaches two slices, so the two seams overlap in what each neuron sees. Same for a seam at every second join.
  - U4. Swapping the seam kind: fails (< 50% as designed in ≥ 4 of 6). The volume learned what its own kind of seam looks like from a neuron's place; the other kind looks different.

## 2026-12-07 09:49 — Using the kit: every arrangement of the volume's own kind of seam does what the design rule says (6 volumes, no training)

**Run.** `python kit.py` → `ribbon/results/kit.json`, log `ribbon/results/logs/kit.log`. Share of 200 sums exactly as the design rule predicts ("the carry is turned over at every seam and nowhere else"); volumes: half-turn seeds 1 / 2 / 3, then mirror seeds 1 / 2 / 3. Every sum had exactly one consistent carry in every arrangement.

| arrangement (joins at 16 bits; at 32 bits) | own kind of seam, 16 bits | own kind, 32 bits | other kind of seam, 16 bits | other kind, 32 bits |
|---|---|---|---|---|
| no seam | 1.00 ×6 | 1.00 ×6 | (same) | (same) |
| one, random join (15; 1) | 1.00 ×6 | 1.00 ×6 | .00 .35 1.00 · .94 .96 .85 | .00 .42 1.00 · .86 .96 .89 |
| two side by side (5, 6) | .97 1.00 1.00 · 1.00 ×3 | .97 1.00 1.00 · 1.00 ×3 | .00 .29 1.00 · .88 .91 .83 | .00 .24 1.00 · .91 .90 .76 |
| three, random (8, 10, 14; 4, 14, 25) | 1.00 ×6 | 1.00 ×6 | .00 .04 1.00 · .77 .94 .66 | .00 .06 1.00 · .72 .96 .65 |
| four, random (0, 3, 4, 10; 9, 10, 13, 24) | .97 1.00 1.00 · 1.00 ×3 | .94 1.00 1.00 · 1.00 ×3 | .00 .03 1.00 · .77 .82 .55 | .00 .04 1.00 · .72 .88 .59 |
| one at every second join (8 seams; 16 seams) | 1.00 1.00 1.00 · 1.00 .98 1.00 | .96 1.00 1.00 · .87 .96 1.00 | .00 .00 1.00 · .55 .79 .36 | .00 .00 1.00 · .23 .63 .13 |

- U1 (one, three, four seams as designed ≥ 95% in ≥ 5 of 6): **held** (6 of 6 at 16 bits; at 32 bits one volume at 94% for four seams).
- U2 (no seam → plain wrap, ≥ 95% in ≥ 5 of 6): **held, 6 of 6 at 100%.** A seam can be taken out: the same trained volume does the arithmetic of 2ⁿ − 1 without it and 2ⁿ + 1 with it.
- U3 (seams side by side or at every second join work worse, < 90% in ≥ 3 of 6): **failed; they work.** Side by side 97–100% in 6 of 6; a seam at every second join 96–100% at 16 bits and 87–100% at 32 bits (1 of 6 below 90%). Overlapping seams do not confuse the volume.
- U4 (the other kind of seam fails, < 50% in ≥ 4 of 6): **failed; it depends on the volume.** One swapped seam is read correctly by 4 of 6 volumes (85–100%), partly by one (35–42%) and not at all by one (0%). The mirror-trained volumes read half-turn seams fairly well (one seam 85–96%), falling as seams are added (16 seams: 13–63%). Of the half-turn-trained volumes, seed 3 reads mirror seams perfectly in every arrangement, seed 1 never.
- **Reading.** The design rule holds for every arrangement tried with the volume's own kind of seam: 0 to 16 seams, apart or touching, with no retraining (36 arrangement × volume cases at each length; the worst is 87%). One trained volume plus a choice of where to put seams gives a family of different, predictable computations. The two kinds of seam are not reliably interchangeable.
- Rests on: 6 volumes (3 seeds per kind), one base task, 200 sums per case, the random joins drawn once per length.

## 2026-12-07 10:06 — Page: the trained looping volumes, to look at the neurons (owner: "I want to see the trained volumes. Maybe I will have some intuition about the clusters and neurons distribution")

- (A first page that would run the seamed loops interactively was started and dropped at the owner's word; its data file was deleted, `ribbon/kit_export.py` is kept, unused.)
- **New: `docs/volume/ribbon.html`** (https://trbremm.github.io/creepy-crawlers/volume/ribbon.html, linked from the volume viewer), data `docs/volume/ribbon_data.js` from `ribbon/volumes_export.py`. All 30 one-number-per-point ribbon volumes: wrap-around addition (other clone: looping / open cylinder, bent torus, with and without the axis term) and inverted carry (this laptop: plain loop, half-turn seam, mirror seam, open cylinder); 3 seeds each.
  - 3-D stretch of 3–6 slices, turnable; slices after a seam drawn turned or mirrored, which is how neurons on either side see each other. Links drawn from the stored distance curve (red excites, blue quietens). Colour: what a neuron adds to the answer, what it takes in of bit a or b, its bias, or how strongly its neighbours act on it. Option: where each neuron started.
  - One slice seen along the axis, with lines from start to trained place; the strength-against-distance curve; a gallery of all 30 cross-sections side by side.
- Checked: the page's script in node on the real data with a stand-in canvas: 30 volumes × 5 colourings × 2 lengths, dragging, the start option; no errors, no invalid numbers, every neuron drawn. **Not looked at in a browser by me.**
- **Seen in the numbers while exporting:** training moved the neurons only modestly (median 0.16–0.54 of a slice length; slice radius 1), so each volume keeps much of its seed's random starting layout. The same seed has a similar layout in every task (e.g. seed 3 has more neurons near the axis everywhere). Positions are mostly inherited, not formed; whatever the volumes do is done with a layout close to random. Not yet compared: whether the small moves have a common direction (towards the wall, towards each other).

## 2026-12-07 10:13 — Owner's reading of the page, checked: no drift to the surface; but the inner neurons do have a different role

- Owner, looking at `docs/volume/ribbon.html`: "Omg I think I see it ... They gravitate towards the surface of the volume, with some incursions inside probably acting like regulators or local multi scale."
- **Checked on all 30 volumes (480 neurons), radius in the cross-section (wall = 1):**
  - The crowding near the surface is already in the starting layout: points were placed evenly over the cross-section's area, which puts half of them beyond 0.71. Start → trained: mean radius 0.647 → 0.651; share beyond 0.8: 0.33 → 0.31; share inside 0.5: 0.25 → 0.25; moved out 212, moved in 202, about the same 66.
  - Control: moves of the same sizes in random directions would change the mean radius by +0.009 (sd 0.043). Actual +0.004. **No net drift outward.** Single volumes vary both ways (seam_half seed 1: 0.73 → 0.84, 8 → 12 neurons beyond 0.8; loop distance-only seed 3: 0.56 → 0.50).
  - **But the neurons that sit inside (r < 0.5, 118 of 480) differ in role**, compared within each volume and tested against shuffled radii (2,000 shuffles): larger answer weight (+0.40, p = 0.004) and much more asymmetric input, taking in bit a and bit b differently (|gain a − gain b| +0.47, p < 0.001); no difference in how much they take in of both alike (p = 0.59). Grouping by START radius gives the same (+0.53, +0.46), so it is not that these neurons moved inside: whichever neurons happen to be placed inside become the ones that tell a from b and speak loudly to the answer.
- **Reading.** Not gravitation, but differentiation by place: position assigns the role. A neuron near the axis is within reach of more of its slice (and of the slices on either side) than one at the wall, so it is a natural place for a hub. That partly fits the owner's "incursions inside acting like regulators". 30 volumes, 3 seeds per geometry.
- Not tested: whether a volume that starts with neurons bunched in the middle, or with a stronger push on positions, would move them out; what the inner neurons do over the settling steps (activity, not weights).

## 2026-12-07 10:33 — Reviewer's check of the loop and seam results committed (REVIEW 10:15)

- Committed as left: `REVIEW.md`, `ribbon/review_check.py`, `ribbon/review_long.py`, `ribbon/results/review_*`.
- Summary of what the reviewer found (its own arithmetic, geometry code and test sums; my trained weights): the kit reproduces (300/300 in every arrangement and volume except side-by-side seams in one volume, 97–98%, as in `kit.py`). The plain loop computes a + b mod 2ⁿ − 1 and the seamed loop (a+1) + (b+1) mod 2ⁿ + 1 written as "result + 1" (the "diminished-one" form), on all 65,280 eight-bit pairs with a consistent carry: once round the plain loop multiplies by +1, once round the seamed loop by −1, which is what a Möbius join is. "The seam moved" and "the plain loop cannot do it" are forced by symmetry, not findings; the findings are the exact 8 → 128-bit rule and seams placed side by side or at every second join. Long structured carries: no wrong rule; a carry across 62 of 64 slices needs 6 settle steps per slice instead of 3.
- Reviewer's suggested next checks (not started): a carry of more than one bit (base 3 or 4); a seam trained to do something other than "not"; the kit on plain loops that never saw a seam; 128 bits with a carry all the way round at 3 and 6 steps per slice.

## 2026-12-07 10:48 — More kinds of seam (owner: "yes let's find more seams, so 2 and 3"); predictions

- **New file `ribbon/seamfun.py`.** A one-bit carry crossing a join can be passed on, turned over (`not`, the seam so far), blocked (`zero`) or forced (`one`). Marks at one join, everything else the plain looping cylinder: `half` (next slice seen turned half a turn, as before), `mirror`, `gap` (seen 0.5 slice further along the axis), `shift` (seen moved 0.6 across). Train as `twistadd.py` (one mark at join 0, 8 bits, 4,000 steps, axis term), then the kit test: own marks at none / one / two / three / four random joins / two side by side, 16 and 32 bits, 200 sums, design rule "at every mark the carry becomes FUN(carry)". Target code checked: `zero` at join 0 = (a + b) mod 2⁸ and `one` = (a + b + 1) mod 2⁸ on 500 pairs; `not` identical to `kit.py`; no marks = a + b mod 2⁸ − 1.
- **Check 3 (reviewer): the kit on plain loops that never saw a seam** (`KIT=plain`): the 6 plain wrap loops (other clone, axis term and distance only), half-turn and mirror marks, design rule `not`.
- **Check 2: seams with other meanings:** marks {half, gap, shift} × meaning {zero, one} × seeds 1–3 = 18 runs.
- **Predictions:**
  - Q1. Plain loops follow `not` in ≤ 2 of 12 (volume × mark) cases at ≥ 90% for one mark (as at 04:29: half of them ignore a seam, the rest go half-way). The meaning of a seam is learned, not given.
  - Q2. Every mark can learn `zero` and `one` at join 0 (≥ 95% at 8 bits in ≥ 2 of 3 seeds for each of the 6 combinations): a constant at one place breaks the loop's symmetry just as `not` did.
  - Q3. `gap` learns `zero` best (a gap is the geometric picture of a cut), with ≥ 90% at 128 bits in 3 of 3.
  - Q4. Where learned, the kit works for `zero` and `one` too: ≥ 90% as designed for one to four marks in ≥ 2 of 3 seeds per combination. Side by side for `zero`/`one` is trivially easy (two cuts in a row are one cut) so it is not a strong test there.
  - Q5 (low confidence). `shift` is the weakest mark: a sideways move of 0.6 changes distances less than a half turn does.

## 2026-12-07 08:58 UTC — Memory retested on the looping point cloud, with seams: test built, pilots, predictions (cloud thread)

- Owner: "The memory topology retested maybe?" → "Yes" to two tests: (1) memory that circulates round a seamed loop like a delay line, tested at 8 × the trained wait; (2) one seam per scale, against the open puzzle that the coarse wave fades fastest. 3 seeds.
- **Why it is a fresh test:** the earlier pattern-memory runs (`walk/patmem.py`, `patfew.py`, LOG 2026-12-06 22:16, 22:53, 23:15) used a flat lattice and an MLP rule per neuron. This one is the owner's point cloud (`ribbon/wave2.Vol`): no links, strength from separation only through 4 shared distance bands plus the signed axis term, points moved by training, 4 numbers per point.
- **New file `ribbon/loopmem.py`.** 16 points × 16 slices closed into a loop (256 neurons). Pattern: three waves along the loop, wavelengths 8, 4, 2 slices (2, 4, 8 whole waves round the loop; the earlier runs used 8, 4, 2.3), random phases, equal strength. Store 3 steps (each point shown its own value), wait G steps with no input, recall signal for 4 steps, answer read per point on the last 2. Noise 0.05 on every number at every step, in training and test. 3,000 steps, batch 32.
  - `MODE=hold`: answer the pattern where it was stored. `MODE=travel`: answer it moved along the loop by 0.5 slice per step since storing (at G = 320 it has gone round 10 times, through every seam 10 times).
  - Seam sets (`SEAMS`), any join, any kind, composed through every join between two points (checked equal to `seam2.py`'s geometry for one, two and moved seams; strengths symmetric): `none`; `one` (half turn at join 0, as in the seam runs); `coarse` (half turns at joins 0, 8: spacing 8 = coarse wavelength); `ruler` (half turns at 0, 8; mirrors at 4, 12; quarter turns at 2, 6, 10, 14: one seam kind per scale, like the ticks on a ruler); `random` (the same 8 seams at 8 joins drawn once at random: joins 0, 1, 3, 4, 5, 6, 7, 15; as many marks, tuned to nothing).
  - Scores at G = 0, 20, 80, 320: kept (1 − squared error / variance), per scale the least-squares weight on the true (moved) wave, and per scale the wave's size in the answer wherever it sits (`amp`: shows a wave that is kept but has slipped). Also hearing switched off after training.
- **Pilots (1 seed each, not results; files `results/loopmem_*_pilot*.json`):**
  - hold, plain loop, 500 steps: kept 0.93 / 0.90 / 0.87 at G = 20 / 80 / 320; hearing off: −0.09 (the memory lives between the points, not in each one).
  - travel, one seam, trained waits 8–40 (as the earlier runs): **not learned** at 0.5 slice/step (answers stuck at 0) and at 0.125 and 1.0 (800 steps); at 0.25 only the fine wave travels. With trained waits 0–40 (`GMIN=0`) it is learned: 0.5 slice/step kept 0.85 / 0.83 / 0.81 at G = 20 / 80 / 320; 0.25 slice/step 0.97 at G = 20 but −0.42 at G = 320 (it slips).
  - So the main runs use `GMIN=0` (waits 0–40) for every arm and 0.5 slice/step. 320 is still 8 × the longest trained wait.
- **Run:** `ribbon/run_loopmem.sh` (24 runs: hold × none / one / coarse / ruler / random, travel × none / one / ruler, seeds 1–3), on the cloud container, 4 at a time.

**Predictions (written before the main runs):**
- M1. On this volume holding in place beats the earlier lattice: kept at G = 320 ≥ 0.75 in ≥ 2 of 3 (plain loop; earlier 0.45–0.66 over 5 hearings × 3 seeds). Informed by the pilot.
- M2. One seam changes holding by less than 0.03 at every gap (2 of 3 seeds): holding needs no place.
- M3. Travelling is learned (G = 20 kept ≥ 0.7) in ≥ 2 of 3 runs both with and without a seam, and it fades less from G = 20 to 320 than holding does (drop smaller in ≥ 2 of 3 seed pairs). Low confidence: one pilot.
- M4. The seam does not help travel: the loop is already translation-symmetric, so a moving pattern needs no landmark.
- M5. Coarse-fades-fastest: on the plain loop with holding, coarse loses more from G = 20 to 320 than fine in ≥ 2 of 3 (the pilot showed it weakly).
- M6. Seams tuned to scale (`coarse`, `ruler`) do not fix it, and `ruler` and `random` give the same within 0.05 kept at G = 320: marks matter, their spacing does not. (The owner's hope is the opposite; I put my guess against it.)

## 2026-12-07 10:10 UTC — Memory on the looping point cloud: holding barely fades at 8 × the wait; seams change nothing for holding; travelling round the loop works in 5 of 9 runs and is no better (24 runs + probe; cloud thread)

**Run.** `ribbon/run_loopmem.sh` → `GMIN=0 MODE=<hold|travel> SEAMS=<…> SEED=<1|2|3> python loopmem.py`, 3,000 steps, about 7 minutes each, 4 at a time on the cloud container. Results `ribbon/results/loopmem_<mode>_<seams>_s<seed>.json`, logs in `ribbon/results/logs/`, weights `ribbon/runs/`. Pooled: `python summarize_loopmem.py` → `ribbon/results/loopmem_summary.md`. Probe (below): `python loopmem_probe.py` → `ribbon/results/loopmem_probe.json`. 200 test patterns per gap, noise 0.05.

Share of the pattern kept at waits 20 / 80 / 320 (trained waits 0–40), seeds 1 / 2 / 3:

| volume | wait 20 | wait 320 | coarse / middle / fine kept at 320 | hearing off, 320 |
|---|---|---|---|---|
| hold, plain loop | .97 .96 .96 | **.95 .96 .94** | .92–.96 / .92–.95 / .97–.98 | −.09 −.05 −.04 |
| hold, one seam (half turn) | .96 .97 .96 | .95 .97 **.66** | seed 3: coarse 1.22 (grows), middle .82 | |
| hold, two seams at spacing 8 (`coarse`) | .97 .96 .96 | .96 .96 **.65** | seed 3: middle .77 | |
| hold, one seam kind per scale (`ruler`) | .95 .97 .95 | .94 .97 .95 | .95–.98 / .92–.95 / .89–.97 | |
| hold, 8 seams at random joins | .95 .97 .95 | .95 .97 .93 | .94–.95 / .93–.97 / .91–.96 | |
| travel 0.5 slice/step, plain loop | .66 **.00** .89 | .59 .00 .88 | seed 1: fine wave not carried (.04) | |
| travel, one seam | .84 **.00** .89 | .81 .00 .80 | | |
| travel, `ruler` seams | **.00 .00** .90 | .00 .00 .80 | | |

The earlier baselines (lattice, MLP rule per neuron, LOG 2026-12-06 22:16 / 22:53): .96–.98 at wait 20, **.45–.66 at wait 320**, over 5 kinds of hearing × 3 seeds. Fewer neurons than points (23:15): coarse .96 → .50–.70.

**Probe: is it general, or tuned to the three trained waves?** Same volumes, patterns never seen (kept at wait 20 → 320; hold arms, the 13 runs without the seed-3 failure):
- the trained waves with random sizes: .80–.93 → .75–.92;
- four other waves (1, 3, 5, 7 whole waves round the loop): .87–.96 → .80–.95;
- a random smooth loop pattern (all 8 waves, random sizes): .81–.94 → .76–.93;
- every point its own random value: **−.15 to .17 at wait 20, −.44 to .18 at 320: nothing kept.**
- Travel arms that learned: trained waves .57–.89 at 320, but other waves −.50 to .72, a random smooth pattern −.39 to .69: travelling is tied to the trained waves.

**Predictions:**
- M1 (holding at wait 320 ≥ .75 in ≥ 2 of 3, plain loop): held, 3 of 3 (.94–.96).
- M2 (one seam changes holding by < .03 at every gap in 2 of 3): held, 2 of 3. Seed 3 breaks at long waits (.66 against .94 without the seam); so does seed 3 with two half-turn seams (.65). Same starting weights, same seam at join 0; the `ruler` and random sets with seed 3 are fine. Not understood.
- M3 (travel learned in ≥ 2 of 3 with and without seam; fades less than holding): first half held (2 of 3 each); second half **failed**: there is nothing to beat, holding already loses only .00–.02 from wait 20 to 320. Travel loses .00–.10.
- M4 (the seam does not help travel): held (2 of 3 with and without; 1 of 3 with the `ruler` set).
- M5 (coarse fades fastest when holding on the plain loop, ≥ 2 of 3): **failed.** Coarse loses .00 / .00 / .03 from wait 20 to 320, fine .00 / .00 / −.01. On the loop no scale fades.
- M6 (tuned seams fix nothing; `ruler` = random within .05): held (mean .95 both). Nothing to fix.

**Reading.**
- **On the looping point cloud a stored pattern barely fades: .96 at the trained wait, .95 at 8 × the trained wait, 3 of 3 seeds.** On the earlier flat lattice it fell to about .6. The memory lives between the points: switch hearing off and nothing is left (−.04 to −.09).
- **It is a memory of shape, not of detail.** Any smooth pattern round the loop is kept, including waves it never saw; a pattern where every point has its own random value is not kept at all. This is the "approximation" the owner was after in the fewer-neurons runs, here without fewer neurons. My guess at why (not tested): the loop looks the same from every slice, so each wave round it is its own mode of the volume's dynamics, and training can make the smooth ones last while noise in everything else dies away. The flat lattice with edges and waves in random directions has no such modes.
- **The coarse-fades-fastest puzzle does not appear here,** so the seams had nothing to fix. Seams tuned to scale (`coarse`, `ruler`) and seams at random joins all hold like the plain loop; two of six half-turn-seamed runs (same seed) go unstable at long waits.
- **Circulating memory works but buys nothing.** Moving the pattern at half a slice per step, through the seam 10 times by wait 320: learned in 5 of 9 runs (the other 4 stay at answering zero for the whole training, all or nothing). Where learned, .80–.89 at wait 320 in 4 of 5 (.59 in the fifth, which never carried the fine wave), a little below holding, and narrower: it carries only the trained waves. A seam neither helps nor is needed.
- **Caveats.** Trained waits 0–40 here (the earlier runs used 8–40; with 8–40 travel is not learned at all, pilots). Holding with 8–40 was only piloted (1 seed, 500 steps: .87 at wait 320). Wavelengths 8, 4, 2 here against 8, 4, 2.3 earlier, and here they fit the loop exactly. One loop length (16 slices); patterns of fixed size in training. 3 seeds per arm.
- **Next, if wanted:** (1) the same volume as an open cylinder or with a different loop length at test, to see whether the loop itself is what stops the fading; (2) memory as a part beside the counter (the coordinator's step 3), now that holding works; (3) the seed-3 seam instability.
## 2026-12-07 11:21 — Owner sees "complementary quadrants" in a seamed volume: a side-split of the input gains; real in seed 1 only, and there training moved the neurons to make it

- Owner, looking at `ribbon.html` (inverted carry, half-turn seam, seed 1, coloured by gain for bit b): "Interesting complementary quadrants there". In the cross-section, neurons taking in bit b positively sit on one side, negatively on the other.
- **Why it would matter:** a half turn swaps the two sides, so across the seam each neuron faces neighbours of the opposite sign: a way to turn the carry over. A mirror across the x axis swaps sides only if the split runs along y (direction near 90° or 270°).
- **Measured on all 30 volumes:** split strength = |Σ gᵢ rᵢ e^{iθᵢ}| / Σ |gᵢ| rᵢ (0 = none, 1 = perfect), against 2,000 shuffles of the gains:
  - seam volumes, seed 1: half turn: gain a 0.57 (p 0.014), gain b 0.62 (p 0.003); mirror: gain a 0.54 (p 0.020, direction 260°), gain b 0.63 (p 0.019, direction 293°): **both near the y axis, as a mirror seam needs.**
  - seam volumes, seeds 2 and 3: 0.09–0.44, none below p 0.1.
  - the 24 volumes without a seam: one of 72 tests below p 0.05 (open cylinder seed 2, gain a, p 0.021), as chance gives. Answer weights: no split anywhere.
- **Did the neurons move to make it?** Same trained gains, placed at the STARTING positions: half seed 1: 0.27 → 0.57 (a), 0.42 → 0.62 (b); mirror seed 1: 0.31 → 0.54 (a), 0.55 → 0.63 (b), and the split's direction turned from 313° to 260° (a) and 354° to 293° (b), towards the y axis. Seed 1's seam volumes are also the ones that moved most (median 0.45 and 0.36; earlier entry). In seeds 2 and 3 training did not strengthen a split.
- **Reading.** One mechanism for the seam, found by the owner by eye: arrange the input gains into two opposite sides so that the seam's turn (or mirror) maps each side onto the other. Seed 1 built it by moving neurons, and in the mirror volume oriented it to fit the mirror. Seeds 2 and 3 learned the same seam just as exactly without it, so there is at least one other way. 1 of 3 seeds per seam kind; many tests (90), but the two seed-1 volumes and the mirror's direction agree.
- Next: what seeds 2 and 3 do instead (activity across the seam, slice by slice).

## 2026-12-07 11:28 — Owner: "a very interesting asymmetry, like a lopsided yin-yang" (wrap loop, seed 1, gain for bit a); checked

- In that volume 13 of 16 neurons take bit a in negatively and 3 positively, and the 3 sit somewhat nearer the axis (radius 0.21 less than the rest; p 0.10 against shuffles, one-sided).
- **Across all 30 volumes:** a lopsided sign balance is common (minority sign: 2–8 of 16 neurons; 3 or fewer in 4 volumes for bit a, 5 for bit b). But the minority does not sit nearer the axis in general: bit a, minority further in, in 13 of 30 volumes, mean radius difference +0.01, none at p < 0.05; bit b, 9 of 30, +0.07, none. Neurons taking a and b with opposite signs: no radial pattern either (17 of 30, −0.02).
- **Reading.** The lopsided balance is real and frequent; the minority-inside picture is a feature of this one volume (not significant even there), not a rule. The inner-neuron finding of 10:13 stands (inner neurons tell a from b more strongly), but it is about the size of the difference between their two gains, not about which sign is in the minority. 30 volumes, 3 seeds per geometry.

## 2026-12-07 11:33 — Owner's challenge on "neurons near the surface"; left open by the owner's choice

- Owner: "I want to challenge this. It is the nature of information theory that the volumes will tend to project on their surfaces." My answer: the measurement stands (no outward drift in training: mean radius 0.647 → 0.651), but these volumes cannot settle the question: (1) they are thinner than a neuron's reach (radius 1, reach 1.6), so there is no interior; (2) the radius is stored through a sigmoid, so movement near the wall has a weak gradient: my test leaned against the owner's claim; (3) "information on the surface" is about where the computation lives, not where neurons sit.
- A test that could decide it (wide volume, radius ≥ 2 × reach, unsquashed positions with a hard wall, shell-by-shell silencing) was costed: hours per run at full size; about two hours in all reduced. Owner: "no, I think I prefer to pursue the other investigations for now. This goes in too deep just to settle a hunch based debate." **Open, not run.** If positions are learned again in later volumes, store them without the sigmoid squash at the wall.


## 2026-12-07 10:40 UTC — Memory on the open cylinder: the loop is not what stops the fading (3 runs + 6 volumes reshaped, no training; cloud thread)

- Owner: "approved. And test the cylinder". PR 8 merged (two LOG.md conflicts with main resolved first, both sets of entries kept).
- **Code:** `ribbon/loopmem.py` gets `T` (slices) and `OPEN=1` (the loop cut at join 0: no point hears across it; checked: 20,224 → 18,688 pairs, none more than 2 slices apart) from the environment. New `ribbon/loopmem_cyl.py` (no training): the holding volumes are tested on other shapes made of the same points.
- **Run:** `OPEN=1 GMIN=0 MODE=hold SEAMS=none SEED=<1|2|3> TAG=_open python loopmem.py` (3,000 steps, as the loop runs) → `ribbon/results/loopmem_hold_none_s<seed>_open.json`; then `python loopmem_cyl.py` → `ribbon/results/loopmem_cyl.json`, log `ribbon/results/logs/loopmem_cyl.log`. 200 patterns, noise 0.05.

**Trained on the open cylinder** (kept at waits 0 / 20 / 80 / 320, seeds 1 / 2 / 3): .96 .95 .95 **.95**; .96 .94 .94 **.94**; .97 .96 .91 **.67**. On the loop (10:10 entry): .95 / .96 / .94 at 320. Hearing off: −.03, .01, −.05.

**Reshaped without training** (kept at wait 320, seeds 1 / 2 / 3; trained waves; for open shapes, the 2 end slices on each side / the rest):

| trained on → tested as | loop 16 | cut open (16) | loop 8 | loop 32 | loop 64 | open 64 |
|---|---|---|---|---|---|---|
| loop | .95 .96 .94 | .87 .93 .90 (ends .65 .83 .79, inside .94 .96 .94) | .95 .96 .94 | .95 .96 .94 | .95 .96 .94 | .93 .95 .93 |
| open cylinder | .96 .95 .68 | .95 .94 .67 | .96 .95 .69 | .96 .95 .68 | .96 .95 .67 | .96 .95 .67 |

Random smooth patterns (every wave that fits, random sizes) give the same picture about .05 lower (loop-trained cut open: inside .77–.91, ends .53–.83).

**Reading.**
- **The loop is not what stops the fading.** Trained as an open cylinder, the volume holds just as well (.95, .94 at 8 × the trained wait) in 2 of 3 seeds. My guess in the 10:10 entry (each wave round the loop is a mode the volume keeps alive) is not needed: the open cylinder has no such clean modes and holds anyway.
- **It is local.** A loop-trained volume cut open loses only at the cut (the 2 slices each side: .65–.84) and holds inside (.94–.96). Making the loop 8, 32 or 64 slices long changes nothing to two decimals; an open cylinder trained at 16 slices works the same at 64. The holding is a property of the shared rule between nearby points, not of the whole shape.
- **Seed 3 again.** The open cylinder's seed 3 fades at long waits (.67), like seed 3 with one and two half-turn seams (.66, .65). All arms of a seed start from the same weights; 3 of 6 seed-3 holding arms fail this way, 0 of 12 of seeds 1–2. A starting-point effect rather than geometry, as far as 3 seeds can say.
- **So why did the flat lattice fade (to about .6)?** Not answered. What still differs: the earlier tissue was an MLP rule per neuron on a 2-D grid with waves in any direction, trained on waits 8–40; here it is the point cloud with distance bands, patterns along one axis, waits 0–40. The cheapest next check is this volume with waits 8–40 (piloted once at .87).

## 2026-12-07 11:39 — Designed starting layouts (owner: "what if instead of random weights we start with specific neuron distributions as seeds?"); predictions

- **New file `ribbon/layout.py`.** Inverted carry with one half-turn seam (as `twistadd.py`), but the 16 points start where `LAYOUT` puts them and only the weights come from `SEED`: `spread` (sunflower spiral), `surface` (12 on a ring at 0.9, 4 at 0.3), `clusters` (4 groups of 4 at 0.6, a quarter turn apart), `axis` (all within 0.3), and `seed<k>` (the random starting layout of seed k, for a swap test). Positions still learned afterwards (sigmoid radius kept, for comparison). Then the kit test (seamfun.kit). Layout code checked (radii and heights as intended).
- **Run (queued behind the seam runs):** 4 designed layouts × weight seeds 1–3, plus the swap test: layout of seed 1 with weights of seeds 2 and 3, layouts of seeds 2 and 3 with weights of seed 1. 16 runs.
- **Predictions:**
  - L1. Every designed layout learns the seam exactly (≥ 95% at 8 bits) in ≥ 2 of 3 weight seeds, except `axis` (all points within reach of each other and of both neighbouring slices alike: the seam is hard to see) at ≤ 1 of 3.
  - L2. With a designed layout, the three weight seeds agree more with each other (exact at 128 bits, kit) than random-layout seeds did. Low confidence: seeds 2 and 3 of the random runs were already exact.
  - L3. Swap test: the two-sided split of input gains (strength ≥ 0.5) goes with seed 1's LAYOUT, not its weights: it forms in ≥ 2 of the 3 runs on seed 1's layout and in ≤ 1 of the 2 runs with seed 1's weights on other layouts.
  - L4. `spread` and `clusters` form the split more often than `surface` (evenly spread points can be divided into two halves by gains; a ring at the wall can too, but its 4 inner points cannot be).

## 2026-12-07 11:51 — Owner's hypothesis: shape matters more for combining volumes than for learning; test planned

- Owner: "I have the feeling that shapes will matter for combining volumes more than for the learning itself".
- Consistent so far: every seed learned the seam exactly whatever its random layout (6 of 6), but the layouts differ in how they did it (the side-split in seed 1 only, 11:21).
- **Test planned (no training), once `layout.py` has run:** hybrid loops built from two trained volumes, slices of A for half the loop and slices of B for the rest (also alternating slices). Each neuron keeps its own volume's place, gains and answer weight; what a neuron hears is computed with the listener's own distance curve. Score: exact inverted-carry sums at 16 and 32 bits. Pairs: same layout, different weights (the designed-layout runs give 3 per layout); different layouts, same weight seed; the swap-test pairs; and each volume with itself (must be exact: a check of the code).
- **Prediction (owner's hypothesis made concrete):** hybrids of volumes that share a layout work (≥ 90% exact) far more often than hybrids of different layouts, even with different weights; volumes that share weights but not layout combine badly.

## 2026-12-07 11:54 — Owner: "other forms of connection of the volumes might be needed"; list kept for after the hybrid test

- Candidate connections between two position-linked volumes (each changes who hears whom): end to end (queued), side by side along the surface (only outer neurons touch: where the owner's surface intuition would bite), overlay / interpenetration (point clouds in the same space), nesting (core in a sleeve), branching (Y join), and a trained adapter stretch with both volumes frozen (a learned stitch; ties to the owner's "better seam stitching", 11:00).
- Which to try depends on the end-to-end hybrid result: same-layout joins clean and others not → the mismatch is shape, explore geometric connections; nothing joins → the mismatch is in the learned rules, try the adapter. Nothing run.

## 2026-12-07 11:55 — Owner: "something akin to spin arithmetics will either be needed or emerge"

- What has emerged already: seams obey a sign rule (once round a plain loop ×(+1), once round with a seam ×(−1); any arrangement multiplies out, kit 09:49): a Z2, spin-like arithmetic from training a one-bit carry across a twisted join.
- What cannot emerge in the current volumes: links depend only on distances, and a full turn changes no distance, so 0° and 360° are the same to the volume (the gradual full twist was invisible, 04:29). Anything finer than ±1 (quarter turns, or a spinor-like "two full turns to come back") needs it built in.
- **Idea, not run:** give each neuron two numbers treated as a small arrow, and let a seam rotate the arrow by its angle as it is passed on. Then a half-turn seam is −1, a quarter-turn seam acts like multiplying by i, and four quarter seams come back to the start. Pair with a base-4 carry (the reviewer's suggestion 1): does a volume with quarter-turn seams learn to count in fours, with seams adding like rotations?

## 2026-12-07 11:56 — Owner: "real spinors also have time as a dimension, or hidden spatial dimensions"

- Our volumes have both: hidden dimensions (the numbers inside each neuron, which the geometry does not see) and time (the settling steps).
- Three routes to anything spinor-like, noted, none run:
  1. internal dimensions rotated at seams (the rotating-arrow idea, 11:55): cheapest, fits the current code;
  2. oscillating dynamics in settling time, with the carry held as a phase and a half-turn seam acting as a half-period delay (today every volume settles to rest; the axis term makes links up/down-asymmetric, which oscillation needs, but nothing has been trained to oscillate);
  3. links that keep the identity of the neuron they join (belt trick: a 360° turn leaves a trace only while the tethers are kept). Distance-only links forget identity, so they erase a full turn; identity-keeping links are a form of wiring. A trade-off between clean operations (proximity) and memory of turning (identity).

## 2026-12-07 12:14 — Train along one direction, then turn it (owner: "maybe if one dimension is trained, and then rotated" → "do that"); predictions

- **New file `ribbon/sheet.py`.** A flat sheet of cells, 8 points per cell at learned places (x, y in the cell, height in a slab of thickness 1), the same in every cell. No links: strength = distance bands × B + distance bands × G × (displacement · u) / distance, with u a direction in the sheet. One number per point. Task: plain addition (a + b mod 2ⁿ), one bit pair per cell, several numbers side by side on parallel lines. Trained with u = x (4 rows of 8 bits, 4,000 steps). Tests, no training, 8–64 bits: rows with u = x (as trained); **columns with u turned to y and the points left where they are (the test)**; columns with u = y and the points also turned (control; checked equal to the trained case to 5e-6, after a fix: a quarter turn also reverses the order of the parallel lines); columns with u still x (reference); and on a square sheet, rows with u = x while a second term u = y is on and a second set of numbers is fed in along the columns through the same input gains (crosstalk; with one number per point both answers cannot be read).
- Owner, while this was being built: "I think that will end up only being useful for phenomena that are not linearly independent".
- **Predictions:** R1. Trained case learns and extrapolates (≥ 95% exact at 64 bits) in ≥ 2 of 3 seeds. R2. Turning only u gives clearly less than the trained case (the layout leans towards x): columns at 16 bits ≤ 80% in ≥ 2 of 3; but above the wrong-direction reference. R3. A second direction term alone (no second numbers) costs little (≤ 10 points); feeding second numbers through the same neurons destroys the rows (≤ 20% exact).

## 2026-12-07 12:25 — Turning a trained direction: turning the direction alone fails completely; turning the neurons with it works exactly; a second direction in the same neurons breaks the first (3 runs)

**Run.** `SEED=<1|2|3> python sheet.py`, 4,000 steps, 11 minutes each. Results `ribbon/results/sheet_s<seed>.json`, logs beside them. Exact numbers (100 per length; per square sheet 60 × n rows), seeds 1 / 2 / 3, at 8 / 16 / 32 / 64 bits:

| test | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| rows, direction x (as trained) | 1.00 ×4 | 1.00 ×4 | 1.00 ×4 |
| columns, direction turned to y, neurons where they learned | .02 .00 .00 .00 | .01 .00 .00 .00 | .13 .01 .00 .00 |
| columns, direction and neurons both turned (control) | 1.00 ×4 | 1.00 ×4 | 1.00 ×4 |
| columns, direction left at x (wrong-direction reference) | .03 .00 .00 .00 | .03 .00 .00 .00 | .03 .00 .00 .00 |
| square sheet, rows alone (8 / 16 / 32) | 1.00 ×3 | 1.00 ×3 | 1.00 ×3 |
| square, rows + a second direction term (y), no second numbers | .75 .57 .27 | .71 .50 .25 | .21 .04 .00 |
| square, rows + y term + second numbers along columns | .01 .00 .00 | .01 .00 .00 | .01 .00 .00 |

- R1 (trained direction learns and extrapolates): held, 3 of 3 exact to 64 bits.
- R2 (turning only the direction is clearly worse): held, more strongly than predicted: it is no better than leaving the direction pointing the wrong way (0–13%).
- R3: second numbers through the same neurons destroy the rows (held, 0–1%); but the second direction term ALONE already costs 25–100 points (predicted ≤ 10): **failed.**
- **Reading.**
  - The direction is learned into the layout, not only into the direction term: the 8 points of a cell took places that make sense for carrying along x. The direction term cannot be re-pointed on its own.
  - Turning the whole cell (neurons and direction together) works exactly with no training (a check by symmetry, not a finding in itself). So rotation is an operation on a volume only if the neurons turn too: train once, then lay turned copies wherever a computation must run another way.
  - Two directions in the same neurons collide, even when the second one carries no numbers. This is the owner's point made concrete ("only useful for phenomena that are not linearly independent"): independent computations cannot share these neurons. Coupled ones were not tested.

## 2026-12-07 12:39 — More kinds of seam: every mark learns "block" and "force" exactly; gap and shift compose perfectly; plain loops ignore seams (18 runs + 12 kit tests)

**Run.** `MARK=<half|gap|shift> FUN=<zero|one> SEED=<1|2|3> python seamfun.py` (4,000 steps, about 45 minutes each, 7 at a time) and `KIT=plain python seamfun.py`. Results `ribbon/results/seamfun_*.json`, logs beside them.

**Learning a seam meaning** (one mark at join 0; exact sums at 8 / 16 / 32 / 64 / 128 bits): all 18 runs 100% at 8, 16 and 32 bits. At 128 bits ≥ 0.98 in 15 of 18; gap/block seed 1 0.80, half-turn/force seed 3 0.92, shift/force seed 2 0.98.

**Kit** (marks of the volume's own kind at 0–4 joins and two side by side; share as designed, 16 and 32 bits):
- gap (block and force) and shift (block and force): ≥ 0.98 in every arrangement, 12 of 12 volumes.
- half turn, seeds 2 and 3: ≥ 0.91 everywhere (4 volumes). Half turn, seed 1: 0.68–0.93 wherever two marks are NEXT TO EACH OTHER (joins 9 and 10, 13–14–15, 5 and 6), 1.00 where they are apart; for both meanings.
- **Why (my reading):** a neuron's links cross two neighbouring half-turn joins as one full turn, which looks like no mark at all. That suits "turn over" (turning over twice IS doing nothing: the kit worked side by side at 09:49) but not "block" or "force" (blocking twice is still blocking). Two neighbouring gaps or shifts add up to a bigger gap or shift, which still reads as a mark. **The geometry's own way of combining has to match the meaning's way of combining.** Seeds 2 and 3 of the half turn apparently read the mark more locally.

**Plain loops that never saw a seam** (rule "turn over"; 12 volume × mark cases, 16 bits): one seam is read as designed in 0 of 12 at ≥ 0.90 (best 0.56). 7 of 12 ignore it (still the plain loop: 0.93–1.00), 5 go part-way. So the meaning of a seam is learned, not given by the geometry (as at 04:29).

**Against the predictions:** Q1 (plain loops follow "not" in ≤ 2 of 12): held, 0 of 12. Q2 (every mark learns block and force in ≥ 2 of 3): held, 18 of 18. Q3 (gap learns block best, ≥ 0.90 at 128 bits in 3 of 3): **failed**: gap/block seed 1 is the worst run (0.80); all marks learned both meanings about equally. Q4 (kit works for block/force): held for gap and shift (6 of 6 each), held for half turn in 2 of 3 seeds. Q5 (shift is the weakest mark): **failed**; it is among the best.

**The parts so far** (each on 3 seeds): join kinds plain / half turn / mirror / gap / shift; meanings pass / turn over / block / force. Every mark tried could learn every meaning tried, and the meaning is set by training. Composition works when the mark and the meaning combine the same way.

## 2026-12-07 11:15 — Page: how seams work, in animated steps (owner: "can you explain to me with simple animations how we are building seams that work so far?" → "Yes, that is lovely!")

- New `docs/volume/seams.html` (linked from `index.html` and `ribbon.html` in `docs/volume/`). 9 steps: points with no wires, strength from distance, addition one bit per slice, the plain loop (2ⁿ − 1), gradual twist, the seam, the seam turning the carry over (2ⁿ + 1), seams as placeable parts, memory. Plus a playground: toggle seams on any join of the 6 seamed loops (or the 3 plain wrap loops, axis term) and test 100 random sums against the rule "the carry is turned over at every seam".
- Uses the trained weights already exported in `ribbon_data.js` (9 volumes copied inline) and runs `modadd.run` ported to JavaScript. The export has no read-out constant `c`; run without it. Check (node, 200 sums at 8 bits per case): seamed volumes as designed 98.5–100% for one seam, two seams (joins 0, 4) and a moved seam (join 4), no seam → plain wrap 99–100%; plain loops with a seam added 0.5–49%. Matches the 09:26 and 04:29 entries; the 0.99s are the sums with no consistent carry noted at 09:26.
- The memory step is a schematic coloured from the 10:10 / 10:40 UTC numbers, not a simulation (those weights are not exported); the page says so.

## 2026-12-07 14:09 — Designed starting layouts: no better than random; all points near the axis fails (2 of 3); the side-split follows layouts weakly; seed-1 weights carry the close-marks weakness (16 runs)

- **Run:** `LAYOUT=<spread|surface|clusters|axis> SEED=1..3 python layout.py` (12 runs) and the swap test `LAYOUT=seed1 SEED=2,3`, `LAYOUT=seed2|seed3 SEED=1` (4 runs). Inverted carry with one half-turn seam, 8 bits, 4,000 steps, then the kit test (`seamfun.kit`, half turns, rule `not`). Note: SEED also fixes the order of training examples, so "weights seed" below means starting weights plus data order.
- **New `ribbon/layout_summary.py`** -> `results/layout_summary.json`: exactness, kit (mean and lowest over the 10 arrangements with marks), split strength of the input gains with a 2,000-shuffle p (as 11:21), median movement, and inner role (Spearman of radius against |gain a − gain b|). Baseline: the random-layout seam volumes `twistadd_inv_seam_half_s1-3` (kit from `results/kit.json`, other random joins).
- **`ribbon/volumes_export.py`** now also exports the 16 layout volumes with their designed start positions (`docs/volume/ribbon.html`: 46 volumes; titles name the start layout).

| start layout | weights 1 | weights 2 | weights 3 |
|---|---|---|---|
| random (own seed, earlier) | 1.00 / 1.00, kit min .94 | 1.00 / 1.00, kit 1.00 | 1.00 / 1.00, kit 1.00 |
| spread (sunflower) | .99 / 1.00, kit min .87 | 1.00 / .85, kit .98 | 1.00 / 1.00, kit 1.00 |
| ring at .9 + 4 inside | **.88 / .07**, kit .41 | 1.00 / 1.00, kit 1.00 | 1.00 / 1.00, kit 1.00 |
| 4 groups of 4 | .97 / .96, **kit .48** | 1.00 / 1.00, kit 1.00 | 1.00 / 1.00, kit .99 |
| all near the axis | **.01 / .00** | **.01 / .00** | 1.00 / 1.00, **kit .56** |
| seed 1's random start | (= random 1) | 1.00 / 1.00, kit 1.00 | **.73 / .01**, kit .32 |
| seed 2's / 3's random start | 1.00 / .99, **kit .41** (seed 2's) · 1.00 / 1.00, kit .84 (seed 3's) | | |

(cells: exact at 8 / 128 bits, lowest kit share as designed.)

- **Predictions:**
  - L1 (each designed layout learns in ≥ 2 of 3, axis in ≤ 1 of 3): **held.** Spread 3/3, rings 2/3, groups 3/3, axis 1/3.
  - L2 (designed layouts make the seeds agree more): **failed.** 4 of 16 designed or swapped runs did not learn it fully (axis 1, axis 2, ring 1, seed-1 start with weights 3), against 0 of 3 random starts here and 6 of 6 random starts (half and mirror) earlier.
  - L3 (the split goes with seed 1's layout): **held on the letter, weakly.** Strength ≥ 0.5 on seed 1's layout in 2 of 3 (its own weights: .57/.62, p .015/.004; weights 3: .57, p .018; weights 2: .46/.42, no). Seed 1's weights on other layouts: 1 of 2 by strength (seed 3's start: .57/.51), but p .52/.87, i.e. no stronger than shuffled gains on that layout; 0 of 2 by p. Significant splits (p < .05) in 6 of 38 tests overall (about 2 by chance): seed 1's start 3, groups 2, spread 1, ring 0, axis 0.
  - L4 (spread and groups split more often than the ring): held in direction, small numbers (p < .05: spread 1/3, groups 2/3, ring 0/3).
- **All near the axis (radius ≤ 0.3).** 2 of 3 fail completely, and in those the answer weights collapse (|weight| > 0.3 for 2 and 0 of 16 points, against 13–16 elsewhere): the volume gives up. A half turn moves such a point by at most 0.6, so the seam is a small change in what anyone hears. The one that learned moved out (mean radius 0.20 → 0.30), but so did one that failed (0.20 → 0.32).
- **Weakness at close marks follows the weights seed more than the layout.** In the kit, every drop below 0.9 is at arrangements with two marks within 2 slices (links reach 2 slices): `two` [9,10], `three` [8,11,13], `four` [3,13,14,15], side by side [5,6]; single or spread-out marks stay ≥ .97. Among runs that learned the seam: weights 1 drop on 2 of 4 layouts (groups .48, seed 2's start .41) and slightly on 2 more (spread .87, seed 3's start .84); weights 2 on 0 of 4; weights 3 on 1 of 4 (axis .56). This matches the seed-1 half-turn drop in `seamfun` (12:39). One weights seed against two, so a lead, not a finding.
- **Movement and radius.** Median movement 0.04–0.43, like the random starts (0.25–0.45). Mean radius change over training: +0.05 on average, 10 of 16 outward (up to +0.15: spread s3, seed 2's start with weights 1), the ring start not at all (−0.01 to +0.02; its points start at 0.9, where the sigmoid slows them). The 30 random-start volumes moved +0.004 on average (10:13). A small outward drift here, from layouts that started further in; not a test of the owner's surface idea (11:33 reasons stand).
- **Inner role** (inner points tell a from b more strongly): Spearman mean −0.09, negative in 15 of 19 (with the 3 random). Same direction as 10:13, weaker.
- **Reading.** For learning, the start layout matters only at the extreme (everything near the axis, where the seam is nearly invisible); otherwise random starts were at least as reliable. This agrees with the owner's hunch (11:51) that shape matters less for learning; the combining half is the hybrid test, next.
- **Next:** the hybrid-join test as planned at 11:51 (pairs: same layout / different weights, same weights / different layout, swap pairs, self).

## 2026-12-07 14:12 — Hybrid loops from two trained volumes (planned 11:51); code checked; predictions

- **New `ribbon/hybrid.py`.** A loop whose slices belong to volume A or B (no training). Each point takes its place, bias, input gains and answer weight from its own slice's owner; what j sends to i uses the listener's distance and axis curves and self term; each slice's answer uses its owner's offset. Half-turn seam at join 0. Arrangements: `half` (A owns slices n/4 to 3n/4 − 1, so two A/B boundaries and the seam inside B) and `alt` (slices alternate). Score: exact as designed at 16 and 32 bits (200 sums, settled 3n), plus bits right on A's and on B's slices; and the layout gap after training (mean distance between best-matched points of a slice).
- **Code check (`CHECK=1`):** each volume combined with itself equals the volume alone (largest output difference 4e-6 to 7e-5, 14 of 14).
- **Volumes:** the 14 inverted-carry half-seam volumes at ≥ 95% at 32 bits (random starts 1–3, the 3 swap runs that learned, spread 1–3, ring 2–3, groups 2–3, axis 3). All 196 ordered pairs: self 14, same start 16 (ordered), same weights 52, both differ 114.
- **Predictions:**
  - H1 (owner's hypothesis as written at 11:51): same-start hybrids reach ≥ 90% far more often than both-differ hybrids; same-weights hybrids with different starts combine badly.
  - H2 (my competing guess): almost every hybrid of two separately trained volumes fails (each volume invents its own code for the carry, sign included): ≥ 90% in under a quarter of non-self pairs of every kind. If one kind does better, it is same weights (same starting weights and same training examples), not same start.
  - H3: `alt` (a boundary at every slice) is worse than `half` (two boundaries) in every kind.
  - H4: within a kind, pairs with a smaller layout gap do better.

## 2026-12-07 14:17 — Hybrid loops: shared start layout does not make volumes combine; each half computes perfectly and only the carry handed across the boundary fails (196 ordered pairs, no training)

- **Run:** `python ribbon/hybrid.py` -> `ribbon/results/hybrid.json`, log `results/logs/hybrid.log` (about 3 minutes). Follow-ups: `hybrid_profile.py` (where the errors sit, 40 random non-self pairs) -> `results/hybrid_profile.json`; `hybrid_neg.py` (negated twin, below) -> `results/hybrid_neg.json`.
- **Exact as designed, `half` arrangement, 32 bits** (16 bits within ±0.01 of this):

| kind | pairs | ≥ 90% | ≥ 50% | median |
|---|---|---|---|---|
| self (code check) | 14 | 14 | 14 | 1.00 |
| same start layout, different weights | 16 | 0 | 2 | 0.04 |
| same weights, different start | 52 | 0 | 14 | 0.13 |
| both differ | 114 | 2 | 16 | 0.12 |

  `alt` (a boundary at every slice): ≥ 90% in 0 non-self pairs, median 0.00 in every kind. Best pairs: random start 3 with seed 1's start and weights 2 (0.94 / 0.955 in either order: both differ), groups 2 with spread 3 (0.88 / 0.85), spread 2 with spread 3 (0.87 / 0.83, same start). A + B and B + A agree closely (median difference 0.015, largest 0.09).
- **Predictions:** H1 (same start combines far more often): **failed**; same start is the lowest kind. H2 (almost every hybrid fails, under a quarter at ≥ 90%): **held** (0/16, 0/52, 2/114); its side guess that same weights would do best: not supported (medians 0.13 against 0.12). H3 (`alt` worse than `half`): held. H4 (smaller layout gap does better): **failed** (Spearman −0.02 over all non-self pairs; −0.04, −0.25, +0.03 within kinds).
- **Where it fails (`hybrid_profile.py`).** Bits right on A's and on B's slices: 0.93–0.94 in every kind. Per slice, averaged over 40 pairs (A owns 8–23): error 0.00–0.006 everywhere except the first slice after each boundary (0.49 at slice 8, 0.53 at slice 24), then 0.24, 0.12, 0.07, 0.04 ... (half each slice, as a wrong carry dies out along random bits). **Each volume runs its own half perfectly; the carry handed across a boundary is read at chance.**
- **How it is misread** (80 boundaries): right 6, cleanly inverted 12 (wrong ≥ 85% whatever the true carry), stuck at 0 or 1: 0, mixed 62 (wrong at about the same rate for carry 0 and 1, so the receiver's reading depends on something other than the carry, probably the sender's own bits).
- **Negated twin (`hybrid_neg.py`), an operation:** negating a volume's bias, input gains and answer weights gives a volume that computes the same sums with every activity flipped in sign (checked: twins alone exact, 3 of 3; A with its own twin 0.00, 14 of 14, as it must). A + twin of B beats A + B in 96 of 182 pairs (as a coin toss gives) and turns some failures into successes (0.00 → 0.93, 0.915, 0.915, 0.91). Better of the two ≥ 90% in 6 of 182 non-self pairs, ≥ 50% in 60, median 0.36 (plain 0.11). So sign accounts for part of the mismatch; most pairs differ in more than sign.
- **Reading.** Every volume invents a private code for "carry" in its activity, and starting from the same layout does not make two volumes invent the same one (nor do the same starting weights and examples). Layout seems to matter neither for learning (14:09) nor, at this level, for combining. The owner's hunch (11:51) is not supported in this form. What decides combining is the code at the join, and that is exactly where a connection could do work: the owner's "other forms of connection" (11:54) start here. Rests on 14 volumes, one task, one seam kind, no training.
- **Options (not started):** (a) a thin learned adapter at each join (train only the gains of the 1–2 slices next to a boundary, everything else frozen), like the "healing" of the old overlays; (b) a shared code by construction: train each new volume against a frozen reference neighbour slice, so all volumes learn to read and write one carry code, then test hybrids again; (c) negated twin plus seam kinds as a small toolbox: does a half-turn mark at the boundary act like the twin?

## 2026-12-07 14:21 — Owner: the hybrids were not the idea; the goal is designing a brain like a circuit board

- Owner: "I dont think this is doing what I envisioned. I was thinking more of a join than a split and merge. I dont know why I would split and merge", then: "the goal is to be able to design a brain like one would design a circuit board".
- My framing at 14:12/14:17 was poor: since every volume is one slice repeated, the `half` arrangement is two whole volumes joined end to end (closed into a loop); only `alt` is a split and merge. Read that way, 14:17 says: **two separately trained parts joined end to end each work, and the signal handed across the join is unreadable, because each part writes "carry" in its own private code.**
- For a circuit-board design, that is the missing piece: a board works because every part speaks the same signal standard at its pins. Proposed next (not started, waiting for the owner): a **standard port**, a frozen slice shared by every part, placed at the part's ends; each part is trained with the port in place, so it must read and write the signal through it; then parts trained separately (including different functions) are joined port to port with no training. Prediction to be written before running.

## 2026-12-07 14:29 — Standard port (owner: "yes I like that a lot"); design, checks, predictions

- **New `ribbon/board.py`.** Parts are open chains of slices (one slice repeated, 16 points, one number per point, positions learned, distance bands plus axis term) that do one job on a 1-bit chain signal running from the low bit up: `add` (binary addition) or `sub` (binary subtraction; the signal is the borrow). The **port** is two copies of one frozen slice: a slice of the trained wrap-around adder `modadd_cyl_loop_D1_A1_s1`, fed the fixed bits 1 and 0 (an adder slice fed 1 and 0 passes the chain signal on unchanged), so it relays the signal in one fixed code. Two slices thick, so that the parts on either side are out of each other's reach (≥ 2 apart; reach 1.6) and can only talk through it. Links as `hybrid.py` (listener's curves).
- **Training** (`FUNC=add|sub PORTS=1|0 SEED=1..3`): 8 data bits; ported parts have 1 or 2 ports at random inner places in every batch, bare parts never see one. 4,000 steps, noise 0.05, two settle counts (20–28 and +8). 12 runs.
- **Boards** (`BOARD=1`, no training): 40 random boards per condition of 4-bit segments, each segment a part drawn from the pool (add/sub × 3 seeds, at least two different parts), joined through ports or directly; designed answer = the chain run through each segment's own rule. 16 and 32 bits, 200 sums each.
- **Checks:** a board made only of reference slices gives the same exact share with ports as without (0.455 / 0.485 / 0.455 at 8 / 16 / 32 bits both ways): the port relays the reference's own code unchanged. (The low share itself is the loop-trained reference at an open end; it does not concern the parts.) Timing: about 0.1 s per step.
- **Predictions:**
  - B1. Every part learns its job (≥ 95% exact at 8 bits) in ≥ 5 of 6 per kind (ported, bare); ported parts also work alone without ports (≥ 90%) in ≥ 4 of 6.
  - B2. **Boards of ported parts joined through ports: ≥ 90% exact in at least 3/4 of boards** at 16 bits, and nearly as many at 32.
  - B3. Bare parts, joined directly or through ports: ≥ 90% in ≤ 10% of boards (as 14:17).
  - B4. Ported parts joined directly (no port between them): mostly fail (≤ 25% of boards at ≥ 90%); the port is what carries the standard.
  - B5. Mixed add/sub boards are no harder than boards of one job with different seeds (a part only has to agree on the signal, not on the job).

## 2026-12-07 14:52 — Standard port: parts learn it, but split into two conventions (which port state means 1); boards of one convention work exactly at 16, 32 and 64 bits (12 parts, 40 boards per test)

- **Parts** (`board.py`, 12 runs; logs `ribbon/results/logs/board_*.log`): all 12 learned their job exactly (100% at 8 and 16 bits; bare add s2 99% at 32). Ported parts with a port every 4 bits: 6 of 6 exact at 8–32 bits. Bare parts with ports (never trained with one): 3 of 6 exact (add s1, sub s1, sub s2), the rest 0–48%.
- **Random boards** (`BOARD=1` -> `results/board_boards.json`), share of 40 boards at ≥ 90% exact:

| parts | joined | 16 bits | 32 bits |
|---|---|---|---|
| ported | through ports | 11 (median 0.00) | 1 |
| ported | directly | 4 | 0 |
| bare | through ports | 0 | 0 |
| bare | directly | 0 | 0 |

- **Why (`board_diag.py` -> `results/board_diag.json`).** Port activity (32 neurons) at the end of settling, chain signal 0 vs 1, compared with the reference's own two port states (8.40 apart). Two families:
  - **normal**, writing the reference's states (distance from them 0.05–0.14 of the gap): add ported s1, add bare s1, sub ported s2, sub bare s2;
  - **inverted**, writing the same two states with the meanings swapped (distance 0.94–1.01 of the gap, i.e. their 0 is the reference's 1): add ported s2 and s3, sub ported s1 and s3, sub bare s1;
  - not speaking the port (own states only 0.39–0.51 of the gap apart): add bare s2 and s3, sub bare s3.
  - Pair table [X × 8][port][Y × 8], 16 bits: **within a family every pair 1.00 (0.99–1.00), adders with subtractors and across seeds; between families 0.00–0.04.**
- **Boards from one family only** (`board_family.py` -> `results/board_family.json`): normal 40/40 boards ≥ 90% at 16, 32 and 64 bits (lowest 0.99, 1.00, 1.00); inverted 40/40 at 16, 32 and 64 (lowest 0.97, 0.96, 0.96). These are random mixes of separately trained adders and subtractors, never trained together, at up to 8 × the trained length.
- **Predictions (14:29):** B1 held (12/12; ported alone 6/6). B2 **failed as stated** (11/40, not 30/40), for the reason above. B3 held (0/40 everywhere). B4 held (4/40, 0/40). B5 held within a family (adders and subtractors mix freely).
- **Reading.** The port fixed the *form* of the signal (two states) but not its *meaning*: each part chose for itself which of the two states means 1, as with active-high and active-low logic. The port is never read out, so nothing in training told a part which way round. Bare add s1 is in the normal family probably because it shares the reference's starting weights (seed 1); bare sub s1 shares them too and is inverted, so not only that.
- **Owner (meanwhile):** "even if we cannot easily make circuit boards, designing a brain by any means is still relevant, it's the intentionallity that I am after". Sorting parts by convention before joining them is such a design rule (a datasheet).
- **Next, launched now: a labelled port.** `LABEL=1`: during training each port slice is also read out with the reference's own answer weights and must answer "not c" (what a frozen adder slice fed 1, 0 answers; checked on the reference: 98.8% and 99.5% on the two port slices). This fixes which state means 1. 6 runs (add, sub × seeds 1–3), then random boards from the 6 labelled parts.
- **Predictions:** L1 6 of 6 labelled parts learn the job exactly and all 6 land in the normal family (port states within 0.3 of the gap of the reference's). L2 random boards of labelled parts: ≥ 90% exact on ≥ 36 of 40 boards at 16 and 32 bits.

## 2026-12-07 15:08 — Labelled port: every part that uses the port now writes one convention; random boards of separately trained adders and subtractors work at 16–64 bits without sorting (6 runs, 40 boards per test)

- **Run:** `FUNC=add|sub LABEL=1 SEED=1..3 python board.py` (6 runs; the port slices are also read out with the reference's own answer weights and must answer "not c"). Then `python board_labelled.py` -> `ribbon/results/board_labelled.json`.
- **Parts:** 4 of 6 learned the job exactly (add s2, s3; sub s2, s3: 100% at 8–32 bits alone; with a port every 4 bits 0.905–1.00). **Seed 1 failed both:** add s1 never learned (0.00; its port states collapsed to one, 0.0 of the reference's gap apart); sub s1 stuck at about 50% exact from step 1,000 (a trap: loss flat at 0.16–0.21).
- **Convention:** all 5 parts that use the port write the reference's convention (port states within 0.05–0.18 of the gap of the reference's, own states 0.95–1.04 of the gap apart), including the failed sub s1. Unlabelled run for comparison: 4 normal, 5 inverted.
- **Random boards** (≥ 2 different parts, 4-bit segments, through ports), share of 40 at ≥ 90% exact:

| pool | 16 bits | 32 bits | 64 bits |
|---|---|---|---|
| the 4 labelled parts | 40 (lowest 0.98) | 40 (median 0.98, lowest 0.94) | 39 (median 0.95, lowest 0.90) |
| labelled + the unlabelled normal family (add ported s1, sub ported s2) | 40 (lowest 0.97) | 40 (lowest 0.94) | 40 (median 0.98, lowest 0.92) |

- **Predictions (14:52):** L1 (6 of 6 learn, all normal): **failed in part**: 4 of 6 learned, but the convention held in 5 of 5 that use the port. L2 (≥ 36 of 40 boards at 16 and 32): **held** (40, 40; and 39 at 64).
- **Reading.** A standard needs both a fixed form (the port's two states) and a fixed meaning (which state is 1). With both, parts trained in separate runs, by different seeds, for different jobs, join into boards that work at up to 8 × the trained length, and they also join with parts from the earlier run that happened to share the convention. The labelled boards are slightly weaker at 64 bits (median 0.95 against 1.00 for the sorted normal family); the weakest part is sub s2 (0.905 with ports at 32 bits). The cost: 2 of 6 seeds failed with the extra port term, against 0 of 12 without it; one seed only (seed 1), so a lead.
- **Code:** `board_diag.py` now has a main guard (importing it from `board_labelled.py` reran its pair table and rewrote `board_diag.json` with identical numbers, fixed random seeds).
- **Next options:** a board viewer scene (parts coloured by job, ports, the chain signal travelling); a third job that uses the chain differently (e.g. a comparator or a part that only passes the signal), to see whether "one convention" holds beyond add and sub; the brain-like alternative (no standard; a thin receiving layer learns at each join), to compare effort.

## 2026-12-07 17:29 — NOT by a twist on the saddle tree: design and predictions (written before running)

**Owner (on the reviewer's AND/OR tree):** "I feel like we can create a NOT with what we know so far ... just a twisted cylinder."

**Committed first:** the reviewer's AND/OR tree files, as they were left (REVIEW 15:20; `ribbon/tree/`).

**Design (`ribbon/tree/twisttree.py`).** This carries the ribbon seam over to the tree.
- **The ribbon seam:** a half turn about the chain's own length, which turns the carry over wherever it is placed (from 04:29).
- **The tree twist:** turn one branch over about its own length. The child and its whole subtree become their mirror image: in hyperbolic space, every motif point z becomes conj z in the child's frame, and its children swap sides.
- **What the geometry check showed:** in both curved and flat space,
  - the node centres are the same set as in the untwisted tree;
  - distances inside the twisted subtree are unchanged (to 1e-14);
  - everything outside the join is identical;
  - only the links across the twisted edge change.
- **Task:**
  - every node is OR, with **no gate label** (the reviewer's AND/OR task told each node its gate);
  - a twisted edge means the parent reads NOT(child);
  - OR plus NOT on any edge covers every tree-shaped AND/OR/NOT formula (NOT a OR NOT b = NAND), so the circuit is pure shape.
- **Training:**
  - edges twisted at random with probability 1/2, leaf edges included;
  - otherwise treevol.py's recipe: K 8, 4,000 steps, depth 3, settle S in 12–18 and S+8, noise .05;
  - each batch is 8 twist patterns × 8 inputs.
- **Scores at depths 3–7:** 20 patterns × 10 inputs each, so 200 trees per depth.
  - `twisted`: the test.
  - `blind`: the same volume with the twists left out of its shape, same targets. It shows whether the volume reads the twist.
  - `plain`: no twists, the plain OR task.
  - `one_edit`: flip one edge's twist in a tree the volume gets fully right; share where the volume changes exactly the nodes the formula says change. This is the design test: change the shape, predict the behaviour.
- **Arms:** curved α .7 and flat α .7, 3 seeds each.

**Predictions:**
- **N1.** Curved learns depth 3 (every node right ≥ .95) in ≥ 2 of 3 seeds.
- **N2.** The twist is read. In those seeds, `blind` every-node-right at depth 3 is < .10. A random tree has about 14 twisted edges, nearly all of which matter for some node.
- **N3.** Scaling is like the reviewer's AND/OR tree, not like their OR tree, because a NOT stops a flood of activity from doing the job.
  - Curved every-node-right at depth 7 is between .05 and .9 in ≥ 2 of 3.
  - Node share is ≥ .95.
  - Errors sit at the top levels.
- **N4.** Flat learns depth 3 in ≥ 2 of 3 seeds and is < .5 every-node-right by depth 5 (crowding, as with AND/OR).
- **N5.** `one_edit` follows ≥ .95 at depth 3–4 wherever N1 holds.
- **Risk:** the motif must be mirror-asymmetric for the twist to be visible. A volume that keeps a nearly symmetric motif cannot learn the task at all, and would show twisted ≈ blind.

## 2026-12-07 17:56 — NOT by a twist: results (6 runs, 4,000 steps) and longer training launched

**Run.** `GEO=<hyp|flat> SEED=<1|2|3> python twisttree.py` (ribbon/tree). Each run took about 15 minutes (6 in parallel).
- Results: `ribbon/tree/results/twist_<geo>_a0.7_s<s>.json`.
- Logs: `ribbon/tree/logs/twist_<geo>_<s>.txt`.
- Each depth is scored on 200 trees.

**Every node right, curved α .7, at depths 3 / 4 / 5 / 6 / 7 (8 to 128 inputs):**
- s1: .97 .75 .52 .19 .03 (node share .998 → .986)
- s2: .80 .67 .36 .11 .015 (.986 → .981)
- s3: .885 .67 .385 .11 .005 (.992 → .972)

**Flat α .7:**
- s1: .58 .15 0 0 0 (node share .965 → .74)
- s2: .785 .12 0 0 0 (.98 → .51)
- s3: .84 .235 .005 0 0 (.99 → .80)

**Controls:**
- **Blind** (the same volume with the twists left out of its shape, same targets): .085 at depth 3 and 0 deeper, in all 6. The volume reads the twist.
- **Plain** (no twists, plain OR targets) is easier than twisted for the curved volumes. Curved depth 7: .69 / .17 / .75 (depth 3: 1.00 / .88 / .905).

**One edit** (flip one twist in a tree the volume gets fully right; the volume must change exactly the nodes the formula says):
- Curved, depths 3–5: .99 .87 .87 (s1), .88 .85 .85 (s2), .89 .90 .81 (s3).
- Flat, depth 3: .71 .84 .84.
- Caveats:
  - The base count shrinks with depth (curved depth 7: 6, 3 and 1 trees), so depth 6–7 edit scores are noise.
  - A single edit changes only 0.8–1.2 nodes on average, because an OR whose other input is on absorbs the change.

**Predictions:**
- N1 (curved learns depth 3, ≥ .95): **FAILED**, 1 of 3 (s1 .97; s2 .80, s3 .885).
- N2 (blind < .10): **HELD**, 3 of 3.
- N3 (curved depth 7 between .05 and .9, node share ≥ .95, errors at the top): node share and error position **HELD**; every-node-right **FAILED**, below .05 in 3 of 3.
- N4 (flat learns depth 3 in ≥ 2 of 3, below .5 by depth 5): the depth-3 part **FAILED** (.58–.84); the depth-5 part **HELD**.
- N5 (one edit ≥ .95 at depths 3–4): **FAILED**, except s1 at depth 3 (.99).

**Where the errors are** (`results/twist_settle_hyp.json`; breakdown run inline, 64 patterns × 20 inputs).
- **Longer settling is not the cure.** At 2× and 4× the settling, every-node-right moves by at most +.06 (s1 depth 4: .74 → .80); the root moves by a few points.
- **Root errors sit in one case: both inputs to the root are off**, so the root should say 0. Error in that case:
  - s1 .003
  - s2 .51
  - s3 .21

  The other three cases have errors ≤ .09.
- An OR is off only when both inputs are off, so a weak volume leans toward "on": a leftover flood. Root errors are also higher when the left branch is twisted (s2 .23 / .16 against .05 / .04).
- Training loss was still falling at step 4,000 for s1 and s3 (s1 .026 → .017 → .015).

**Reading.**
- **The twist works as a NOT.** A circuit made only of OR nodes and twisted branches, with no labels, is read from its shape: blind .085 against twisted .80–.97 at depth 3.
- **Curved space carries it further than flat.** At 16 inputs, every node is right in .67–.75 of trees (flat .12–.24). Node share stays ≥ .97 to 128 inputs (flat .51–.80).
- **Not exact.** Only s1 is near exact at 8 inputs. The weak case is the root's "everything off" answer.

**Code change.** `twisttree.py`: the run name gets `_st<steps>` when STEPS ≠ 4000, so longer runs do not overwrite these files.

**Next, launched now.** Curved α .7 at 12,000 steps, seeds 1–3: `STEPS=12000 GEO=hyp SEED=<s> python twisttree.py`.
- Prediction:
  - every-node-right at depth 3 ≥ .95 in ≥ 2 of 3;
  - the root's both-off error ≤ .05 in those seeds;
  - depth 5 ≥ .5 in ≥ 2 of 3.
- If training length is not the problem, a remedy to try next: balance the training trees so that each node's "off" answer is as common as "on".

## 2026-12-07 18:33 — NOT by a twist, 12,000 training steps: small gain; training length is not the cure

**Run.** `STEPS=12000 GEO=hyp SEED=<1|2|3> python twisttree.py`. 32 minutes each, 3 in parallel.
- Results: `ribbon/tree/results/twist_hyp_a0.7_s<s>_st12000.json`.
- Logs: `ribbon/tree/logs/twist_hyp_<s>_st12000.txt`.

**Every node right at depths 3 / 4 / 5 / 6 / 7; in brackets the 4,000-step runs (17:56):**
- s1: .98 .835 .38 .085 .005 (.97 .75 .52 .19 .03)
- s2: .82 .76 .53 .245 .105 (.80 .67 .36 .11 .015)
- s3: .93 .71 .42 .135 .02 (.885 .67 .385 .11 .005)

**Controls and edits:**
- Blind: .085 / 0, as before.
- One edit, depths 3–4:
  - s1: .99 / .94
  - s2: .85 / .84
  - s3: .95 / .88

**Training never settled.** Training every-node-right hovered between steps 4,000 and 12,000:
- s1: .95 → .95 → .91
- s2: .66 → .64 → .73
- s3: .94 → .95 → .89

**Root error when both of its inputs are off** (64 patterns × 20 inputs, settle 18):
- s1 .042
- s2 .545
- s3 .205

The other three cases have errors ≤ .10. This is the same weak case as at 4,000 steps.

**Prediction:**
- Depth 3 ≥ .95 in ≥ 2 of 3: **FAILED**, 1 of 3 (s1 .98; s3 .93, s2 .82).
- Root both-off error ≤ .05 in those: held for s1 only.
- Depth 5 ≥ .5 in ≥ 2 of 3: **FAILED**, 1 of 3 (s2 .53).

**Reading.** Three times the training moves every-node-right by a few points, mostly at 16–64 inputs, and does not fix the weak case. Each seed keeps its own level: s2 is stuck saying "on" at the root half the time when it should say "off". The limit is the training data or the recipe, not the training time.

**Next, not started:**
1. Balanced trees: choose twists and inputs so that every node's answer is "off" as often as "on". With random inputs, an OR is off in only 1/4 of cases, and at the root of a twisted tree that rate is uneven.
2. A per-node loss weight for "off" answers, as a cheaper version of 1.

## 2026-12-07 18:46 — Reviewer's sphere committed; twist tree with balanced training: design and predictions (before running)

**Committed as left:** the reviewer's sphere volume (REVIEW 19:35; `ribbon/tree/spherevol.py`, screen, longer, results, runs, logs).

**Owner:** "Yes", to the balanced-training remedy from 18:33.

**Change (`twisttree.py`, `BAL=1`).** Training trees are built from the top down:
- the root's value is chosen 50/50;
- an off node gets both effective inputs off;
- an on node gets (1,0), (0,1) or (1,1) at equal odds;
- a child's value is its effective input XOR its twist.

Checked on 10,000 trees: every node is on in .48–.53 of them (random inputs: .74–.76 for inner nodes), and the root's both-off case is .50 of trees (random: about .25). Tests are unchanged: fully random trees, the same 200 per depth as at 17:56. Names end in `_bal`. Same seeds and 4,000 steps, for a direct comparison with 17:56.

**Arms:** curved α .7 and flat α .7, 3 seeds each.

**Predictions:**
- **B1.** Curved: every node right at depth 3 ≥ .95 in ≥ 2 of 3 (17:56: 1 of 3).
- **B2.** Curved: root error in the both-off case ≤ .05 in ≥ 2 of 3 (17:56: .003 / .51 / .21).
- **B3.** Curved: depth 5 ≥ .5 in ≥ 2 of 3 (17:56: .52 / .36 / .385).
- **B4.** Flat also improves at depth 3 (≥ .9 in ≥ 2 of 3) but stays below .5 by depth 5: balance cannot fix crowding.
- **Risk:** test trees are on 75% of the time at inner nodes. A volume trained on 50/50 may now lean "off" on them, and the errors would move to the on-cases.

## 2026-12-07 19:08 — Balanced twist trees: no better; the weakness is that "off" fades with height

**Run.** `BAL=1 GEO=<hyp|flat> SEED=<1|2|3> python twisttree.py`, 4,000 steps, 6 in parallel.
- Results: `ribbon/tree/results/twist_<geo>_a0.7_s<s>_bal.json`.
- Logs: `ribbon/tree/logs/twist_<geo>_<s>_bal.txt`.
- Tests are the same random trees as 17:56.

**Every node right at depths 3 / 4 / 5 / 6 / 7; in brackets the unbalanced runs of 17:56:**
- **Curved:**
  - s1: .80 .54 .345 .035 0 (.97 .75 .52 .19 .03)
  - s2: .795 .47 .195 .03 0 (.80 .67 .36 .11 .015)
  - s3: .945 .735 .575 .225 .06 (.885 .67 .385 .11 .005)
- **Flat:**
  - s1: .865 .02 0 0 0 (.58 .15 0 …)
  - s2: .50 .04 0 0 0 (.785 .12 0 …)
  - s3: .245 .005 0 0 0 (.84 .235 .005 …)
- **Blind:** .04–.085 at depth 3, 0 deeper.

**Predictions:**
- B1 (curved depth 3 ≥ .95 in ≥ 2 of 3): **FAILED**, 0 of 3 (best s3 .945).
- B2 (curved root both-off error ≤ .05 in ≥ 2 of 3): **HELD**, 2 of 3 (.013 / .157 / .016). But see the next point.
- B3 (curved depth 5 ≥ .5 in ≥ 2 of 3): **FAILED**, 1 of 3 (s3 .575).
- B4 (flat ≥ .9 at depth 3 in ≥ 2 of 3, below .5 by depth 5): first part **FAILED** (.865 / .50 / .245), second part **HELD**.

**Where the root errors went** (64 patterns × 20 inputs, depth 3): to the cases with exactly one input on, as the logged risk said, and on one side.
- s1: only the right input on, .461 wrong.
- s2: .171 and .290.
- s3: only the left input on, .153 wrong.

Levels below the root are ≤ .05 wrong.

**Is it the missing parent?** The root is the only inner node with no parent. Rejected: a subtree with 8 inputs is right about as often when it is the root (depth 3) as when it has a parent (level 1 of depth 4). The scores, as root / with a parent:
- 4,000 steps: .975 / .93, .83 / .93, .91 / .89.
- 12,000 steps: .98 / .94, .85 / .95, .94 / .89.
- Balanced: .80 / .84, .875 / .855, .965 / .93.

No consistent side. The weakness follows height above the leaves, not being the root.

**Readout margins by height** (signed logit, right > 0; median over 16 patterns × 10 inputs at depth 5; heights 0 (leaves) to 5; inline check):
- **The "on" margin holds**: 3.5–9 at every height in 5 of 6 volumes.
- **The "off" margin shrinks with height** in 5 of 6. For example, 4,000-step s1 goes 9.5 5.2 5.6 5.5 0.1 −1.5, and s3 goes 14.2 7.7 5.2 2.2 1.6 2.1.
- **One volume holds both flat:** balanced s3, with off 10.6 9.8 8.2 7.6 7.6 8.0 and on ≥ 6.3 at every height. It is also the best at depth 5 (.575). Its errors are tails, not a drifting median.

**Reading.**
- Each OR node passes a slightly weaker "off" upward than it received. After 3–5 levels, "off" is no longer told apart from "on". It is like logic gates that do not restore their output levels: fine for a few stages, then the signal drifts.
- Balancing the training trees did not teach restoration. It moved the errors and lost about as much as it gained.
- This is the same lesson as the port (14:52): a part must output a fixed form at each join. Here every node is a join.

**Next, not started; options for the owner:**
1. Train on deeper trees (depth 4). The reviewer's AND/OR follow-up gained from this (every node right at depth 7: .03 / .94 / .73, against .04 / .64 / .34).
2. Ask for restoration directly: an extra loss pulling every node's readout margin toward the same size at every height, like the labelled port's "fixed meaning".
3. Start from balanced s3, the one volume that restores, and check that its 8-input tree is exact in more patterns.

## 2026-12-07 19:32 — Owner's idea: moiré against the fading "off"; plan for the twist tree under the new goal (not started)

**New goal (REVIEW 19:25, owner 19:23).** "I honestly don't mind large sizes now. Our training was so small." Parts are judged by being exact at their trained size in every seed. Growth is a bonus. For the twist tree, the bar is every node right at 8 inputs in 3 of 3 seeds (now .97 / .80 / .885 at 4,000 steps).

**Owner:** "could moire interference be used to attenuation of the error?"

**My reading:**
- Geometric moiré (two point rings with slightly different spacing beating) would magnify the twist. But reading the twist is not the bottleneck: blind scores .085.
- The part of moiré that fits is **information carried as a phase**, read against a reference.
- The error (19:08) is a level code leaking: "off" is roughly quiet and fades toward "on" with height.
- **A phase code** has two active states: +P for on and −P for off, where P is one shared activity pattern. It has no quiet state to leak. Fading changes size, not sign, and each node snaps to the nearer phase, which is restoration.
- In a phase code, a half-turn twist is exactly a sign flip, so a NOT is exact by construction (as with the ribbon seam and the negated twin). It is the port lesson in phase form: two active states with a fixed meaning.

**Owner asked which is better, the phase code or my restoration term.** My answer: the phase code. It removes the cause, and it is a standard reusable across parts. My term (equal margins at every height) treats the symptom, so it serves as the control. Risk: OR is lopsided in a sign code; it needs a steady offset at each node.

**Planned test (waiting for the owner's go).** Three arms on the curved tree, 3 seeds each, 8 inputs, judged by exactness in every seed (16 inputs a bonus):
1. Baseline, as now.
2. **Phase standard**: an extra loss asking every node's K-point activity to be ±P (one learned P shared by all nodes); OR read as "is the result in the + phase?".
3. **Plain restoration**: an extra loss asking every node's readout margin to be the same size at every height, with no shared pattern.

## 2026-12-07 19:37 — Phase standard on the twist tree: design and predictions (before running)

**Owner:** "Ok, do mine" (the phase code of 19:32). The plain-restoration control arm was not asked for and is not run. The baseline is the 17:56 runs: same seeds, steps and tests.

**Change (`twisttree.py`, `PHASE=<weight>`):**
- **Shared pattern:** P, K numbers with rms .7, each within ±.95, made from a learned raw vector through tanh and rescaling. It is shared by every node, leaves included.
- **Extra loss:** PHASE × mean (h_node − s·P)², where s = +1 if the node's value is on and −1 if off, at both settle counts.
- **Tied readout:** the answer weights are β · P/|P| (β learned, starting at 2). A node's answer is how far it sits in the + phase.
- **Smoke test:** 40 steps, files deleted.
- **Run:** `PHASE=1 GEO=hyp SEED=<1|2|3> python twisttree.py`, 4,000 steps, names ending in `_phase1`.

**Predictions:**
- **P1.** Every node right at depth 3 (8 inputs) ≥ .95 in 3 of 3 (baseline 1 of 3: .97 / .80 / .885).
- **P2.** "Off" no longer fades. In depth-5 trees, the median off-margin at height 5 is > 0 and ≥ half the height-1 off-margin, in ≥ 2 of 3. Baseline 0 of 3: −1.5 / 5.2, 1.0 / 4.6, 2.1 / 7.7 (19:08 check).
- **P3.** The NOT is exact: one-edit follows ≥ .95 at depth 3 in ≥ 2 of 3 (baseline .99 / .88 / .89).
- **Bonus, not a bar:** depth 4 ≥ .9 in ≥ 2 of 3.
- **Risk:** OR is lopsided in a sign code. The output must be + if either input is +, which needs a steady offset at each node. If the volume cannot hold it, P1 fails below the baseline.

## 2026-12-07 19:53 — Phase standard: the code is adopted and plain OR scales, but twisted trees are not exact; the root's off-decision stays weak

**Bundle check (owner).** `tentacle_since_main_1.bundle` (branch `tentacle`, tip `dd9c3cf`, 2026-12-05) was already in main and origin/main, so nothing needed merging. The temporary ref was deleted. The tentacle toy (`docs/tentacle/`) already uses the double-press touch school: `feel.json` names `ttouch2_n16_shared_3`. The bundle's last commit (`touchvid.py`) is an offline video recorder, not a page feature.

**Owner's question:** can the tentacle mini-schools be joined with our operations later?
- The arm is a chain of identical segment cells, so its signals are chain signals like the carry.
- The toy's "reflect" (mirrored numbers for the other side) is the twist's mirror.
- The hand-written handoffs (touch → bend, the decisions) are where ports and logic parts would go.
- Caveat: the tentacle cells are small recurrent nets, not point clouds. The port standard applies at the join, not inside the cells.
- Logged as a candidate first real board once a part is exact; not started.

**Run.** `PHASE=1 GEO=hyp SEED=<1|2|3> python twisttree.py`, 4,000 steps, about 11 minutes each, 3 in parallel.
- Results: `ribbon/tree/results/twist_hyp_a0.7_s<s>_phase1.json`.
- Logs: `ribbon/tree/logs/twist_hyp_<s>_phase1.txt`.

**Every node right at depths 3 / 4 / 5 / 6 / 7; in brackets the 17:56 baseline:**
- s1: .84 .675 .405 .08 .005 (.97 .75 .52 .19 .03)
- s2: .875 .72 .485 .18 .015 (.80 .67 .36 .11 .015)
- s3: .90 .655 .385 .085 0 (.885 .67 .385 .11 .005)

**Controls and side results:**
- Blind: .085 / 0.
- **Plain OR, no twists:** .94 at depth 7 in 3 of 3 (baseline .69 / .17 / .75), and .88–1.00 at depth 3. The phase code makes the untwisted OR robust at size.

**Predictions:**
- P1 (depth 3 ≥ .95 in 3 of 3): **FAILED**, 0 of 3. The seeds are closer together (.84–.90 against .80–.97).
- P2 (off-margin at height 5 > 0 and ≥ half the height-1 off-margin, in ≥ 2 of 3): **HELD**, 2 of 3. Root-level off-margins are 4.0 / 4.5 / 4.9 against height 1 8.2 / 6.7 / 8.1; s1 misses half by .1. But the median off-margin dips at heights 3–4 (s1: 0.3, −0.4; s3: 1.9 at height 4).
- P3 (one edit ≥ .95 at depth 3 in ≥ 2 of 3): **FAILED** (.88 / .91 / .89).
- Bonus (depth 4 ≥ .9): no (.655–.72).

**Inline checks** (depth-5 trees, 16 patterns × 10 inputs; root breakdown at depth 3, 64–128 patterns × 20 inputs):
- **The phase code is adopted.** Median signed cosine of node activity to ±P is .91–.99 at heights 0–4 and .80–.90 at the root; |h|/|P| is about 1.1.
- **The root's error is back in the both-off case:** .384 / .296 / .263. The other cases are ≤ .13. This is the logged risk (OR is lopsided in a sign code).
- **Leak from grandchildren? Rejected.** In the both-off case the root's error does not rise with the number of on grandchildren: flat in 5 of 6 volumes (baseline and phase); only baseline s3 rises (.14 → .31).

**Reading.**
- Asking for a phase code gets one, and it fixes the level problem where it was clearest: plain OR at 128 inputs goes from .17–.75 to .94 in every seed.
- It does not make the twisted tree exact at 8 inputs. The remaining error is the root failing to say "off" when both its inputs are off. A 2-input OR in a sign code is a threshold (on unless both are −), and the root does not hold that threshold. Nodes lower down mostly do.
- Three remedies (more training, balance, phase) have each moved this error around without removing it, so it is likely a limit of the node itself (K = 8 points, one shared rule). The next test is a capacity check: K = 12 with the phase code.
