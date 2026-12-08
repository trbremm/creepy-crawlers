## 2026-12-08 15:15 — Closing the stacked eye's motion gap, under the density rule: design and predictions


**Ask (owner, 15:13):** "close the gap" between the stacked motion eye (lamina -> medulla hearing by distance: 88%, LOG 14:xx medulla
results) and one ring fed a hand-made change signal (motion v2: 96%). **New standing rule (owner, PR 42):** every new part is trained
with density-averaged links and varied density, and tested at other densities.

**Code.** `vision/stack.py` (new): an L-layer column stack (same spacing in every layer) with density m (points copied m times or
thinned, jitter 0.05, every link divided by m; column read-out = mean x 16). Checked: at m = 1 without jitter it matches the old ring
to 9e-7. Optional port: layer k's column hears layer k-1's same column read-out, one tick late, as an input. `vision/gap.py` (new): schools.

**Runs (cloud).**
1. Density lamina (`STAGE=lamina`, seeds 2, 3, 4; 2,000 steps; m per batch from {0.5, 1, 2}). Seeds 2-4, not 1-3, because seed 1 has
   failed as a starting part in every ring task (lamina, strat, medulla); disclosed here so it is not a hidden selection.
2. Medulla on each density lamina (seed s on lamina s; 3,000 steps; m per batch from {0.5, 1, 2}), two arms:
   - **port**: each medulla column also gets its lamina column's read-out as input (the insect lamina's output goes into its medulla
     column; this is the column-by-column relay of plan revision 2);
   - **hear**: no input, as before (distance links only).
Tests: densities 0.5, 1, 2, 3 (jittered), N = 6, 12, 32; mixed textures and the unseen bar; sign, slow sign, correlation, RMSE.

**Predictions.**
- G1: the density lamina learns in at least 2 of 3; correlation >= 0.9 at every density and eye size.
- G2: **port closes the gap**: at least 2 of 3 learn, sign >= 0.94 at m = 1, N = 12 (motion v2: 0.96-0.97).
- G3: hear stays near the earlier 88% (0.85-0.9) in the seeds that learn.
- G4: the learned arms hold within 0.05 in sign from density 0.5 to 3 (3 never trained).

**Addendum (before the second batch; results not yet in).**
- Density lamina: 3 of 3 learn (seeds 2-4). Correlation 0.91-0.98 at densities 1-3 and every eye size; at half density 0.64-0.92.
- First medulla batch (medulla parts `Part(202..204)`, on laminas 2-4, both arms): **all 6 stuck at a constant output** (losses at the
  target's variance). I stopped the 3 `hear` runs at step ~1,500; the 3 `port` runs finished (kept: `results/gmed_port_s{2,3,4}.json`).
- Check runs, 600 steps, density fixed at 1 (`/tmp`, not kept as results): `Part(202)` port on lamina 2: stuck (0.37); `Part(201)` port
  on lamina 2: **learns fast** (0.21 by step 500); `Part(201)` hear on the old lamina: slow (0.36 at 500; it reached 0.26 by 1,250 in the
  earlier run). So the medulla's starting part decides, not density or the lamina; the port speeds up learning where the start is good.
- Second batch: medulla seeds 1, 5, 6, 7 (`Part(201, 205, 206, 207)`) on laminas 3, 4, 2, 3, both arms, varied density, 3,000 steps.
  The result will be reported as a rate over all 7 seeds tried per arm (port) and 4 (hear), not as a pick.
