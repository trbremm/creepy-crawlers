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
