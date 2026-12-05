# Orientation school: does a volume's orientation matter, and do we need a mix? (2026-12-05)

**Owner's question:** does volume orientation matter; do we need a mix, as in the inner ear?
**Test:** the extrapolation school (predict a dot 0.5 s ahead), with volumes laid out along different axes that share one local rule.
**Code:** `orient.py`; predictions in `PREDICTIONS.md`, written before any run; tables from `summarize.py`.
**Setup:** cloud CPU, PyTorch, 3 seeds, 3,000 steps each, about 5 CPU-hours in all.

**Caveat:** the original `cog/` code was not on GitHub or in the synced folder, so the task was rebuilt from the write-up.
- The baselines reproduce its pattern:
  - the GRU fails at shifted +3 (0.74–1.00), and is the best learned lobe at gravity 2.5 (0.15);
  - the relative window carries the shift but not gravity 2.5 (0.25).
- Absolute numbers differ from the old table.

## Lobes
- Every windowed lobe sees the last 8 frames, relative to the newest frame.
- Each volume: one shared residual local rule, 20 settles, 16 channels per cell. 8 past cells take the inputs, and 10 future cells start empty. The prediction is read from the last future cell.
- **Canals:** the same rule runs on the motion projected onto each direction, like the semicircular canals. The canals' outputs are combined by least squares.
- **New exams:** gravity sideways, gravity up, gravity diagonal. Training gravity always pointed down, 0.5–1.5.

Error = mean distance (lower is better). Ranges cover 3 seeds; (n) is the number of seeds.

| Lobe | steady | falls | shift3 | g2.5 | speed2 | steps80 | side | up | diag |
|---|---|---|---|---|---|---|---|---|---|
| Constant-velocity rule (3) | 0.01 | 0.22 | 0.11–0.12 | 0.55 | 0.11–0.12 | 0.11–0.14 | 0.21–0.23 | 0.21–0.23 | 0.22–0.22 |
| Constant-acceleration rule (fit) (3) | 0.09 | 0.09 | 0.09 | 0.09 | 0.09 | 0.09 | 0.08 | 0.09 | 0.09 |
| Relative window MLP (3) | 0.04 | 0.05 | 0.04 | 0.25–0.25 | 0.07 | 0.06–0.07 | 0.27–0.29 | 0.10–0.13 | 0.18 |
| GRU, absolute (3) | 0.03 | 0.03 | 0.74–1.00 | 0.15–0.15 | 0.06–0.06 | 0.07–0.13 | 0.24–0.26 | 0.12–0.14 | 0.16–0.18 |
| V1 time line, joint 2D cells (3) | 0.06–0.07 | 0.08–0.08 | 0.07–0.08 | 0.39–0.46 | 0.12–0.17 | 0.11–0.16 | 0.32–0.37 | 0.31–0.35 | 0.18–0.20 |
| V2 time line, 2 canals (0, 90) (3) | 0.05–0.06 | 0.09–0.10 | 0.07–0.08 | 0.39–0.43 | 0.13–0.14 | 0.10–0.13 | 0.29–0.38 | 0.27–0.40 | 0.20–0.22 |
| V3 time line, 4 canals (0, 45, 90, 135) (3) | 0.05 | 0.08 | 0.07–0.07 | 0.33–0.43 | 0.10–0.14 | 0.09–0.14 | 0.25–0.37 | 0.34–0.40 | 0.14–0.17 |
| V4 time x order sheet, 2 canals (3) | 0.05–0.09 | 0.09–0.12 | 0.07–0.10 | 0.34–0.43 | 0.13–0.16 | 0.09–0.14 | 0.32–0.34 | 0.30–0.39 | 0.20–0.23 |
| V4 fed frames shuffled in time (leak check) | 0.95–1.80 | 1.37–2.08 | | | | | | | |
| V5 control: V4's cells on one axis (3) | 0.05–0.10 | 0.09–0.13 | 0.07–0.11 | 0.35–0.46 | 0.14–0.17 | 0.11–0.16 | 0.31–0.40 | 0.33–0.36 | 0.21–0.25 |
| V6 control: V4 shuffled wiring (3) | 0.02 | 0.06 | 0.04 | 0.25–0.29 | 0.06–0.07 | 0.05–0.06 | 0.17–0.22 | 0.18–0.21 | 0.15–0.18 |
| V7 control: V2 untied rules (3) | 0.05–0.06 | 0.07–0.09 | 0.05–0.08 | 0.31–0.34 | 0.15–0.19 | 0.08–0.11 | 0.40–0.49 | 0.29–0.36 | 0.22–0.27 |
| V8 time line, push-pull canals (0, 90, 180, 270) (3) | 0.04–0.31 | 0.07–0.75 | 0.06–0.52 | 0.28–1.78 | 0.11–0.76 | 0.08–0.76 | 0.07–0.79 | 0.07–0.74 | 0.09–0.75 |
| V9 sheet, push-pull canals (3) | 0.10–0.31 | 0.13–0.75 | 0.11–0.52 | 0.28–1.79 | 0.14–0.78 | 0.12–0.91 | 0.13–0.79 | 0.13–0.73 | 0.14–0.75 |

**Seeds that stalled:**
- Push-pull canals (V8, V9) stalled at the "predict nothing" loss in 3 of 6 runs: V8 seed 1, V9 seeds 0 and 1.
- Their trained seeds:
  - V8 seed 0: falls 0.10, gravity 2.5 0.36, sideways 0.10, up 0.09, diagonal 0.12.
  - V8 seed 2: falls 0.07, gravity 2.5 0.28, sideways 0.07, up 0.07, diagonal 0.09.
  - V9 seed 2: falls 0.13, gravity 2.5 0.28, sideways 0.13, up 0.13, diagonal 0.14.
- Training-recipe pilots (reported, not used):
  - at the first settings (rule start scale 0.1), the joint line and the untied canals stalled;
  - at lr 1e-3 all four pilot volumes stalled;
  - a full-scale rule start (RULE_INIT=1.0) fixed it for every volume except the push-pull ones.

## Findings
1. **Orientation matters for direction, but the deciding factor was the sign, not the angle.**
   - Two canals at right angles (V2) learned "down", and failed at sideways and up gravity: 0.29–0.40 against 0.09–0.10 on falls.
   - Adding the opposite canal of each pair, as the left and right ears are mirrored (V8), gave the same error in every direction in both seeds that trained: sideways 0.07–0.10, up 0.07–0.09, falls 0.07–0.10.
   - It gets this for free. The shared rule sees "down" on the up-facing canal and "up" on the down-facing one, so it learns both signs from down-only training.
   - No other lobe does this. The GRU is at 0.24–0.26 sideways, and the relative window at 0.27–0.29.
2. **More angles add little once the axes span the plane.**
   - 4 canals at 45° steps (V3) are within 20% of 2 canals (V2) on most exams.
   - They are better at diagonal gravity: 0.14–0.17 against 0.20–0.22.
3. **No volume extrapolates to stronger gravity.**
   - At gravity 2.5 every volume is at 0.25–0.46, against 0.07–0.13 on falls.
   - The GRU (0.15) still degrades least.
   - Only the hand-built constant-acceleration fit is flat (0.09 everywhere). Its error comes from noise, not from the gravity it never saw.
4. **The extra "derivative" axis at right angles to time did nothing.**
   - The time × order sheet (V4) equals the same cells on one line (V5).
   - It is beaten by the same sheet with its wiring shuffled (V6), the best volume on almost every exam.
   - Likely reason: shuffled wiring shortens the paths from the input cells to the read-out cell in 20 settles. This is a trainability effect, not geometry helping.
5. **Untied canals (V7)** are similar in range, and worse sideways (0.40–0.49). Sharing the rule is what lets each canal reuse what the others learned.
6. **Leak check held:** V4 fed its frames shuffled in time is 10–20× worse (0.95–2.08).

## Predictions
| | Prediction | Outcome |
|---|---|---|
| P-O1 | Sheet ≤ 0.15 at gravity 2.5 | **Failed** (0.34–0.43) |
| P-O2 | One-axis and shuffled controls ≥ 30% worse than the sheet | **Failed.** One-axis about equal; shuffled better |
| P-O3 | Shared canals hold sideways gravity; the others don't | **Failed** for V2, V3 and V4 (3–4× worse), because of the sign problem |
| P-O4 | 4 canals ≈ 2 canals | Mostly held; 4 canals about 25% better on diagonal |
| P-O5 | Time lines ≈ relative window at gravity 2.5 | **Failed:** the lines are worse (0.39–0.46 against 0.25) |
| P-O6 (added after seed 0) | Push-pull pairs hold sideways and up | **Held** in all 3 runs that trained; 3 of 6 runs stalled |
| P-O7 (added after seed 0) | Push-pull no help at gravity 2.5 | Partly failed: 0.28–0.36 against 0.39–0.43 for V2; V9 0.28 against 0.34–0.43 for V4 |
| Leak | Shuffled frames ≥ 3× worse | Held |

## Next
- **Make push-pull training reliable:** more seeds, or a curriculum. It is the one real win here, at 2 or 3 seeds.
- **Magnitude extrapolation is a separate problem from orientation:**
  - try an integrating state with a rule forced to be linear in its inputs;
  - or a volume whose rule sees only ratios, so that gravity 2.5 looks like gravity 1 rescaled.
- **Transfer:** push-pull canals as the tentacle's sense of which way gravity or a pull points.

## Figures
- `fig_errors.png`: error on each exam, one dot per seed (`fig_errors.py`).
- `fig_paths.png`: one launched dot per exam, with each lobe's predictions against the truth (`fig_paths.py`). The models were retrained with `SAVE=1`, using the same seeds and settings, and reproduce the table's numbers. One trajectory each, so this is an illustration, not a measurement.
