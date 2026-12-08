# Lab log (Claude in VS Code)

Current day only. Earlier days are in `log/` (one file per day the entries were added; `python log/rotate.py` moves finished days):

- [2026-11-30](log/2026-11-30.md): 1 entry (2026-11-30)
- [2026-12-01](log/2026-12-01.md): 28 entries (2026-12-01)
- [2026-12-02](log/2026-12-02.md): 37 entries (2026-12-02)
- [2026-12-03](log/2026-12-03.md): 26 entries (2026-12-03)
- [2026-12-04](log/2026-12-04.md): 45 entries (2026-12-01 ×4, 2026-12-02 ×7, 2026-12-03 ×7, 2026-12-04 ×27)
- [2026-12-05](log/2026-12-05.md): 101 entries (2026-12-04 ×36, 2026-12-05 ×65)
- [2026-12-06](log/2026-12-06.md): 87 entries (2026-12-06)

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

## 2026-12-07 19:54 — Capacity check: phase standard with K = 12 points per node (before running)

**Owner:** "Yes".

**Run.** `K=12 PHASE=1 GEO=hyp SEED=<1|2|3> python twisttree.py`, 4,000 steps, names ending `_phase1_K12`. Code change: `twisttree.py` adds `_K<k>` to the run name when K ≠ 8, so runs are not overwritten.

**Predictions:**
- **C1.** Every node right at depth 3 ≥ .95 in ≥ 2 of 3 (K 8 phase: 0 of 3, .84–.90).
- **C2.** Root error in the both-off case ≤ .10 in ≥ 2 of 3 (K 8 phase: .26–.38).

**Interpretation:**
- If C1 fails, capacity is not the limit either. Next is to give each node its gate (AND/OR label, as the reviewer's tree) and keep the twist as the NOT.
- If C1 holds, the OR threshold needed more points.

## 2026-12-07 20:09 — Log rotated: LOG.md holds the current day, earlier days in log/

**Owner:** "I think we need to start rotating the log". LOG.md was 7,720 lines (966 KB, 396 entries over 8 days).

**New `log/rotate.py`:**
- Moves every finished day into `log/<day>.md`, where "day" is the day an entry was added: the latest date seen so far in file order.
  - 62 entries were out of date order, because whole threads from other branches were merged in as blocks (for example "Project thread, 2026-12-04", which arrived on 12-05). Splitting by position keeps those threads whole, in the file of the day they arrived.
- Rebuilds the index at the top of LOG.md: each file and the entry dates it holds.
- Checks that no line was lost.
- Safe to run again: it appends to existing day files. `--check` reports without changing anything.
- First run: moved 325 entries into 7 files (2026-11-30 … 2026-12-06), kept 71 (today, including a 12-06 thread merged in today). The check found no line lost. A copy of the old LOG.md was kept in my scratchpad until this commit.

**Other changes:**
- `CLAUDE.md` working agreement: the rotation rule. The first entry of a new day runs `python log/rotate.py` first, and older entries are looked up in `log/`.
- `docs/index.html`, `docs/catalog/index.html`: "LOG.md" now reads "LOG.md (today; earlier days in log/)".

**Not touched:** REVIEW.md (2,590 lines) is the reviewer's file. Rotating it is theirs to decide.

**Also committed as left:** the reviewer's sphere meeting-point work (REVIEW 20:55; `ribbon/tree/` spherevol.py TASK=meet, meet_detail.py, PREDICTIONS.md, results, runs, logs).

## 2026-12-07 20:27 — 12 points per node (phase code): no better; capacity is not the limit. Parts list started.

**Run.** `K=12 PHASE=1 GEO=hyp SEED=<1|2|3> python twisttree.py`, 4,000 steps, about 20 minutes of training plus slow depth-7 scoring.
- Results: `ribbon/tree/results/twist_hyp_a0.7_s<s>_phase1_K12.json`.
- Logs: `ribbon/tree/logs/twist_hyp_<s>_phase1_K12.txt`.

**Every node right at depths 3 / 4 / 5 / 6 / 7; in brackets K 8 with the phase code (19:53):**
- s1: .845 .725 .40 .125 .03 (.84 .675 .405 .08 .005)
- s2: .86 .555 .40 .08 0 (.875 .72 .485 .18 .015)
- s3: .62 .36 .215 .005 0 (.90 .655 .385 .085 0)

**Controls:** blind .085 / 0; plain OR at depth 7 .925–.94.

**Root error by inputs at depth 3** (64 patterns × 20 inputs):
- both off: .478 / .506 / .862
- one on: ≤ .17
- both on: ≤ .006

**Predictions:**
- C1 (depth 3 ≥ .95 in ≥ 2 of 3): **FAILED**, 0 of 3.
- C2 (root both-off error ≤ .10 in ≥ 2 of 3): **FAILED**, and worse than K 8 (.26–.38).

**Reading.** Four remedies have now failed to make the OR + twist tree exact at 8 inputs: 3× training, balanced trees, the phase code, 1.5× the points. Each time the root misses "off when both inputs are off".

**Agreed next step** (owner "Agreed with both"): check the shape by hand before more training, as the reviewer's sphere screen did.
- Planned hand-built design, **dual rail**:
  - two points per node, "true" and "false", on opposite sides of the branch line;
  - the mirror twist swaps them, an exact NOT;
  - OR is two thresholds: true if either child's true rail is on; false only if both children's false rails are on.
- Known difficulty: links here depend only on distance, so they are symmetric. A parent drives its children as strongly as they drive it. The check shows whether shape plus thresholds can keep the flow upward, or whether a direction term (like the ribbon's axis term) is needed.

**New `PARTS.md`** (owner "Agreed"): a datasheet per part, with interfaces (labelled port, phase code, sphere input), operations (seam, twist, negated twin, reflect), parts (adder, subtractor, wrap loops, OR / AND-OR / twist trees, sphere opposite point and halfway circle, tentacle cells) and the first boards to try. Each entry gives input, output, where it is exact, and what that rests on.

## 2026-12-07 20:31 — Hand-built twist tree at the level of its links: design and predictions (before running)

**Owner:** "Yes", to the hand check.

**New `ribbon/tree/handtree.py`.** One unit per node, ±1 activity (the phase code). A twist flips the sign of every link across it. Links are symmetric, every node runs the same rule, leaves are clamped, and the network settles from 0 with h ← .5 h + .5 tanh(gain · field).
- **The rule:** z = OR(a, b) is exactly the lowest point of a pairwise energy. With 0/1 values, H = a + b + z + ab − 2az − 2bz: zero only when z = a OR b, at least 1 otherwise. In ±1 spins, 4H = 3 + a + b − 2z + ab − 2az − 2bz.
- So with the leaves clamped, the right answer is the network's unique lowest-energy state. Symmetric links can do it **in principle**. The open question is whether settling from 0 finds it.
- **Fields:**
  - own gate: 2 + 2a' + 2b';
  - feedback from the parent's gate: σ (−1 − b' + 2 s_parent), where b' is the sibling as the parent reads it.
  - The root has no feedback term, which is what a shared local rule gives it.
- **Variants:**
  - `directed`: no feedback; a sanity check.
  - `exact`: both terms.
  - `nosib`: feedback without the sibling term (siblings may be out of reach in the point volume).
- **Settings:** gain .5, 1, 2, 4; settling 6× and 30× depth. Every node right on 200 random twisted trees per depth, 3–7.

**Predictions:**
- **H1.** Directed: 1.00 at every depth (gain ≥ 1, 6× depth).
- **H2.** Exact: every node right ≥ .99 at depth 3 at gain 1–2, and ≥ .9 at depth 7 with 30× settling. The energy has a unique minimum, but the parent's pull on a child can exactly cancel the child's own gate, so some stalls are possible.
- **H3.** Nosib below exact by ≥ .1 at depth 3: without the sibling term, a parent that is on pulls an off child toward on. Low confidence.
- **What it decides:**
  - If exact holds, the shape can do it with symmetric links. Then the trained volumes' trouble is in finding these couplings in point geometry (child–parent sign through the twist, a sibling link, a parent bias), and the next step is a geometric hand build.
  - If only directed works, the volumes need a direction term.

## 2026-12-07 20:32 — Hand-built twist tree: exact at the trained size with symmetric links; one-way links needed for size

**Run.** `python ribbon/tree/handtree.py` → `ribbon/tree/results/handtree.json`. About 1 minute, no training, 200 random twisted trees per depth, the same test trees as twisttree.py (seed 999).

**Every node right at depths 3 / 4 / 5 / 6 / 7 (8 to 128 inputs):**

| Variant | Gain .5 | Gain 1 | Gain 2 | Gain 4 |
|---|---|---|---|---|
| directed, 6× | 1.00 .96 .925 .855 .655 | 1.00 at every depth | 1.00 at every depth | 1.00 at every depth |
| exact, 30× | 1.00 .99 .94 .82 .64 | 1.00 .915 .73 .575 .315 | 1.00 .915 .725 .55 .28 | 1.00 .915 .73 .565 .28 |
| nosib, 30× | 1.00 .91 .67 .385 .115 | 1.00 .95 .875 .73 .53 | 1.00 .95 .855 .695 .455 | 1.00 .955 .855 .685 .465 |

- **Settling time:** 6× and 30× depth give the same numbers at gain ≥ 1.
- **Wrong, not undecided:** at depth 7, |h| < .5 in ≤ .4% of nodes at gain ≥ 1. The symmetric networks come to rest in wrong states.
- **Root:** right in all trees at depth 3; .885–.91 at depth 7 for exact and nosib.

**Predictions:**
- H1 (directed 1.00 at gain ≥ 1): **HELD**.
- H2 (exact ≥ .99 at depth 3; ≥ .9 at depth 7 with 30×): depth 3 **HELD** (1.00); depth 7 **FAILED** (.28–.64).
- H3 (nosib ≥ .1 below exact at depth 3): **FAILED**, both 1.00. At depth 7 with gain ≥ 1, nosib is *better* than exact (.45–.53 against .28–.315).

**Reading.**
1. **The shape can do it at the trained size.** One shared rule, symmetric links and twists as sign flips are exact at 8 inputs, even without sibling links. The trained volumes' .80–.97 at 8 inputs (four remedies, 17:56–20:27) is therefore not a limit of the shape. Training does not find the couplings. The links that are needed:
   - child → parent at strength 2, with the twist's sign;
   - parent → child at strength 2 (feedback);
   - a constant pull of −1 from the parent's side (a "bias point" in the parent's motif, whose sign also flips through a twist);
   - a node bias of +2.
2. **Symmetric links cost size.** Feedback from above locks wrong values into resting states, more often in bigger trees: every node right .28–.64 at 128 inputs, with the right answer as the unique lowest-energy state. Links that only go up are exact at every size. This matches the trained trees, which degrade at the top as they grow, and it fits the ribbon, where the axis term gave the volume a direction.

**Next, for the owner to pick:**
- (a) **Geometric hand build at 8 inputs:** place motif points and choose the 4 band weights so the point volume realizes those links. It shows whether distance-only links between points can carry the twist's sign and the bias point. If yes, start training from it, as the reviewer suggested for the sphere.
- (b) **A direction term for the tree volume** (towards the root, like the ribbon's axis term): needed only for growth, which is now a bonus.
- **Recommendation:** (a) first. It targets "exact at the trained size, every seed".

## 2026-12-07 20:35 — Direction from the tree's own eigenvector (owner: option B, "using eigen decomposition to realign or rebalance it"): design and predictions (before running)

**New `ribbon/tree/handtree_eig.py`.**
- **The direction:** φ is the leading eigenvector of the tree's link matrix: parent–child and sibling links, unsigned, the same links the hand-built rule uses. "Up" is where φ increases.
- **First check:** does φ rise from every child to its parent at depths 3–7?
- **Then:** the hand-built tree (20:32), with the feedback link, which runs downhill in φ, scaled by (1 − g), for g in 0, .25, .5, .75, .9, 1.
  - g = 0 is `exact` (symmetric); g = 1 is `directed`.
  - Gain 1 and 2, settling 30× depth, 200 trees per depth, the same test trees.
- **The other reading of the owner's idea** (rebalancing the strength of each eigen-mode) is not tested here. The wrong answers are resting states locked in by feedback, which need not line up with single modes.

**Predictions:**
- **E1.** φ rises from every child to its parent at every depth. Risk: with sibling links the root has fewer neighbours (2) than inner nodes (4), so φ may peak one level below the root.
- **E2.** g ≥ .5 is enough for every node right ≥ .99 at all depths at gain 1. Feedback at half strength can no longer cancel a child's own gate field (strength 2 against at most 4 × .5).
- **E3.** Every node right rises steadily with g (no dip).

## 2026-12-07 20:36 — Direction from the shape's eigenvector: with the leaves clamped (drum mode), a mild one-way bias makes the hand tree exact at every size

**Run.** `MODE=<perron|drum> python ribbon/tree/handtree_eig.py` → `ribbon/tree/results/handtree_eig.json` (perron) and `handtree_eig_drum.json`. About 1 minute each; the same 200 test trees per depth as 20:32.

**Perron (the leading eigenvector of the link matrix):** E1 **FAILED**, the logged risk.
- φ peaks below the root: depth 3, level values .259 .413 .323 .147; depth 7, .103 .187 .196 …
- Without sibling links it is the same (root .161 < level 1 .214 at depth 7).
- So near the top, "up" points away from the root. With downhill links scaled by ×.75 … ×0:
  - depths 3–5: 1.00;
  - depths 6–7: stuck at .835–.885, because the top links stay symmetric.

**Drum mode (the first mode of the link Laplacian with the leaves, where the inputs enter, clamped at 0):**
- φ rises from every child to its parent at every depth 3–7. Depth 7, by level: .371 .313 .234 .159 .096 .049 .018 0.
- Every node right at depths 3–7:

| Downhill links | Gain 1 | Gain 2 |
|---|---|---|
| ×1 (symmetric) | 1.00 .915 .73 .575 .315 | 1.00 .915 .725 .55 .28 |
| ×.75 | 1.00 at every depth | 1.00 at every depth |
| ×.5, ×.25, ×.1, ×0 | 1.00 at every depth | 1.00 at every depth |

**Predictions:**
- E1 (perron rises child → parent): **FAILED**. The drum mode does rise.
- E2 (g ≥ .5 enough): **HELD** for the drum mode, and more strongly than predicted: g = .25 is enough.
- E3 (rises steadily with g): **HELD** (a jump, then flat).

**Reading.**
- The owner's eigen idea works when the eigenvector also knows where the inputs enter. Clamping the leaves, like a drum held at its rim, gives a coordinate that peaks at the root and falls level by level. It comes from the links alone, with no labels.
- A mild bias, with links running down that coordinate at three quarters of their strength, removes every locked-in wrong state up to 128 inputs.
- The same recipe needs nothing tree-specific: any volume has a link matrix and a set of input points. Candidates are the sphere (inputs are the lit spots) and the tentacle (inputs at the skin).

**Next, not started.** Bring it into the point volume:
- compute φ from the volume's own distance links, with the leaf points clamped;
- scale each link j → i by (1 − g) when φ_j > φ_i, with g = .25 as a fixed shape term (like the ribbon's axis term);
- train the OR + twist tree with it (phase code on and off, 3 seeds).
- Bar: exact at 8 inputs in every seed; size is a bonus.

## 2026-12-07 20:45 — Shape-made direction in the point volume, plus a worst-start term: design and predictions (before running)

**Owner** asked whether the eigen direction could also be used while training, to reduce error. My suggestion, approved ("Your suggestion"):
1. Recompute the direction from the volume's own links at every step, since it moves as the points move.
2. Add a term that stops lock-in.

**Correction to (2), before building.** I had proposed keeping the largest eigenvalue of the settled state's Jacobian below 1. That cannot work: a wrong locked-in state is itself stable, so local stability cannot tell it from a right one. Forcing a contraction everywhere would also squash the gain that a crisp OR needs. Replaced by a **worst-start term**: also settle each training tree from every node in the *wrong* phase, and score that answer too. If the right answer is reached even from there, no wrong resting state is left to fall into. The owner was told in chat.

**Changes (`twisttree.py`):**
- **`DIR=g`.** For each shape, φ is the drum mode of the volume's own distance window between points (links unsigned), with the leaf nodes' points clamped at 0, recomputed every time the shape is built (the gradient does not pass through φ). Each link j → i is scaled by 1 − g · sigmoid((φ_j − φ_i)/.02), so links running downhill are weakened by g.
  - Check on the starting volume: the node-mean φ rises from child to parent on every link, 14/14 at depth 3 and 254/254 at depth 7. Level means at depth 7: .97 .81 .61 .41 .24 .12 .04 0.
- **`UNIQ=λ`.** Settle from h0 = −(2y−1) · P (every node in the wrong phase) for S+8 steps, plus λ × BCE of that answer. Needs PHASE.
- **The evaluation** now also reports **worst start**, every node right from that start after S+20 steps, when PHASE is on. It runs after the other scores, so the test trees are unchanged.
- Run names end in `_dir<g>` and `_uniq<λ>`. Smoke tests: 30 steps, files deleted.

**Arms** (curved α .7, phase code on, K 8, 4,000 steps, seeds 1–3):
- A: `PHASE=1 DIR=0.25`
- B: `PHASE=1 DIR=0.25 UNIQ=1`

The baseline is phase K 8 (19:53): .84 / .875 / .90 at depth 3.

**Predictions:**
- **D1.** A: every node right at depth 3 ≥ .95 in ≥ 2 of 3; root both-off error ≤ .10 in ≥ 2 of 3 (baseline .26–.38).
- **D2.** B ≥ A at depth 3 in ≥ 2 of 3 seed pairs. Worst start ≥ .9 at depth 3 in ≥ 2 of 3 for B.
- **D3 (bonus).** A or B ≥ .5 at depth 7 in ≥ 2 of 3 (baseline .005 / .015 / 0). The hand tree was exact there with this direction.
- **Risk:** the direction weakens what the root hears from above (nothing) and what children hear from the root. If the volume had been using feedback to help the lower levels, those could get worse.

## 2026-12-07 21:16 — Shape-made direction and worst-start term: the worst-start term removes the volumes' memory of their start; one seed is the best twist tree yet; not exact in every seed

**Run.** `PHASE=1 DIR=0.25 [UNIQ=1] GEO=hyp SEED=<1|2|3> python ribbon/tree/twisttree.py`, 6 runs in parallel, 16–21 minutes of training each.
- Results: `ribbon/tree/results/twist_hyp_a0.7_s<s>_phase1_dir0.25[_uniq1].json`.
- Logs: `ribbon/tree/logs/twist_hyp_<s>_phase1_dir[_uniq].txt`.

**Every node right at depths 3 / 4 / 5 / 6 / 7** (phase K 8 baseline at depth 3, 19:53: .84 / .875 / .90):
- **A (direction only):**
  - s1: .74 .445 .25 .005 0
  - s2: .905 .80 .62 .285 .025
  - s3: .925 .725 .47 .165 .025
- **B (direction + worst start):**
  - s1: **.99 .94 .81 .65 .36**
  - s2: .86 .675 .43 .13 .015
  - s3: .84 .61 .315 .115 0
- Blind: .085 / 0 in all six.

**Every node right from the worst start** (every node starting in the wrong phase), depths 3 / 4 / 7:
- A: .000 / .000 / .000 (s1), .010 / 0 / 0 (s2), .005 / 0 / 0 (s3). Node share .72–.84.
- B: .99 / .925 / .215 (s1), .89 / .695 / .015 (s2), .825 / .60 / 0 (s3). Node share ≥ .97.

**One edit at depth 3:** A .86 / .90 / .91; B .99 / .90 / .87.

**Predictions:**
- D1 (A depth 3 ≥ .95 in ≥ 2 of 3): **FAILED**, 0 of 3. Root both-off error not measured; A is no better than the baseline overall.
- D2 (B ≥ A in ≥ 2 of 3 seed pairs; B worst start ≥ .9 at depth 3 in ≥ 2 of 3): **FAILED**. B beats A in 1 pair (s1); worst start ≥ .9 in 1 of 3 (s1 .99; s2 .89, s3 .825).
- D3 (≥ .5 at depth 7 in ≥ 2 of 3): **FAILED** (best: B s1 .36).

**Reading.**
1. **New finding: without the worst-start term, the volumes remember how they started.**
   - Started in the wrong phase, the direction-only volumes (A) almost never reach a fully right tree (0–1%). They hold the start in about 20% of nodes.
   - So they are not pure functions of their inputs: they have many resting states, and from 0 they happen to land in the right one 74–93% of the time.
   - The worst-start term removes most of this. B's answers from the worst start are almost the same as from 0.
   - This is the lock-in the hand build predicted for symmetric links. In the trained volumes it is far stronger than the eigen direction at g = .25 can remove.
2. **One seed (B s1) is the best twist tree so far:** .99 at 8 inputs, .94 at 16, .36 at 128, the same from the worst start, and one edit .99. The other two seeds of B are worse than A at 8 inputs. B's training loss was still high at step 4,000 (s2 .17, s3 .15 against s1 .09), so the extra goal may need more steps.
3. **The direction term alone did not help** at g = .25. The hand tree needed only g = .25, but the trained volumes lock in much harder than the hand tree.

**Next, not started:**
- B at 12,000 steps (does s2/s3 reach s1?);
- B with a stronger direction (g = .5);
- check B s1 as a candidate part: more test trees, and other settle counts.

## 2026-12-07 21:20 — Handoff: plan for the next session; reviewer's rotation committed

**Owner:** "write a plan, I will retire you for a new session".

**New `ribbon/tree/PLAN_twist.md`.** It covers:
- where the project stands (the circuit-board goal; the bar "exact at the trained size in every seed");
- the twist-tree table (seven arms, 17:56–21:16);
- what we learned (hand build exact at 8 inputs; the drum-mode direction; the trained volumes remember their start);
- the next experiment, with code steps and predictions;
- other open threads;
- the working rules.

**Next experiment (not started):** the **mirror-paired motif**, a shape change discussed with the owner at 21:18.
- Each node's points come in mirror pairs, so a twist moves every point exactly onto its partner's spot: a clean swap of roles, as the ribbon's half-turn seam is.
- Arms: `PAIR=1 PHASE=1 UNIQ=1`, with and without `DIR=0.25`, 3 seeds each.

**Reviewer (REVIEW 20:27):** REVIEW.md is rotated into `review/` (`review/rotate.py`). As asked, one line added to CLAUDE.md next to the log rule; `REVIEW.md` and `review/` committed as left.

## 2026-12-07 21:22 — Owner: the tree may be useful for heuristic operations; PARTS.md gets "judgment parts"

**Owner:** "Maybe the tree will still be useful in the future for a more heuristic operation."

**Agreed.** The twist tree's flaws as logic are useful properties as a heuristic part:
- **Its errors lean to false alarms.** Almost every error is "on" where "off" is right; misses are rare. That fits a detector that pools many senses into "something is there".
- **The volumes trained without the worst-start term keep part of their start.** That is a sticky choice that does not dither, and the worst-start term is a dial for it.
- **Readout margins can serve as confidence.**
- **The curved shape keeps node accuracy at .97–.99 to 128 inputs.**

**Added to `PARTS.md`:** a "Judgment parts" section with the measured error profile of each candidate (twist tree, sticky variant, margins, the sphere's halfway circle). Still missing: a calibrated error profile.

## 2026-12-07 21:24 — Mirror-paired motif on the twist tree: design, geometry check and predictions (before running)

Following `ribbon/tree/PLAN_twist.md` section 3 (agreed in direction by the owner at 21:18).

**Change (`ribbon/tree/twisttree.py`, env `PAIR=1`, run names end in `_pair`).** Each node's 8 points are 4 learned positions z_m plus their mirror images conj(z_m) in the node's own frame (the real axis is the branch line to the parent). A twisted node conjugates its motif, so every point lands exactly on its partner's spot: the twist becomes a swap of roles, not a new geometry. Each of the 8 points keeps its own bias, input gain, free gain, read-out and phase entry. `rho`/`phi` of points 5–8 are unused.

**Geometry check (no training; scratch script, starting volume of seed 1, 3 random twist patterns at depths 3, 5, 7):** points of the twisted tree matched one to one to points of the untwisted tree with position gap 0; link matrix equal after that relabelling (largest difference 0); in every mirrored node, point m sits on its partner's spot (100%). So a twisted tree and a plain tree now differ only in which point plays which role. (A first, naive check by node index showed a difference of .30: that check forgot that a mirrored node also swaps its left and right children.)

**Arms** (curved α .7, K 8, 4,000 steps, `GEO=hyp`, seeds 1–3, 6 runs in parallel):
- C: `PAIR=1 PHASE=1 UNIQ=1`
- D: `PAIR=1 PHASE=1 UNIQ=1 DIR=0.25`

Compare with B (phase + direction + worst start, 21:16): every node right at depth 3 .99 / .86 / .84.

**Predictions (from the plan):**
- **P1.** C or D: every node right at depth 3 ≥ .95 in ≥ 2 of 3 seeds, and the spread between seeds ≤ .05 (B's spread: .15).
- **P2.** Worst start within .03 of the plain-start score at depth 3 (per run).
- **Risk:** the motif now has only 4 free positions; mirror pairs on the real axis sit on top of each other (a strong partner link). If the read-out is what limits the root's "off", pairing does not touch that.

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
- One edit at depth 3: C .82 / .96 / .80, D .82 / .99 / .83. Blind .085 in all six.
- Training loss at step 4,000: C .26 / .17 / .22, D .26 / .125 / .20. Seed 3 went backwards between steps 2,000 and 3,000 in both arms (77 → 62%, 78 → 59% on training trees).

**Predictions:**
- P1 (C or D: ≥ .95 at depth 3 in ≥ 2 of 3, seed spread ≤ .05): **FAILED** in both arms. 1 of 3 each (s2); spread .20 (C) and .26 (D), wider than B's .15.
- P2 (worst start within .03 of the plain start at depth 3): **held in 5 of 6** (C s1 misses by .005: .755 against .79). With the worst-start term, the volumes no longer remember their start, as with B.

**What the analysis shows:**
1. **Pairing gives dual rail in every volume.** The learned phase pattern of each point is the opposite of its partner's: cos(P[1–4], P[5–8]) = −1.00, −.98, −.87 (C) and −.98, −.99, −.91 (D). So a plain "off" and a twisted "on" look the same to the parent: the NOT is exact in the code, as intended. A point that sits on the branch line is its own partner and its phase goes to 0 (s2, point 3: P −.03 / −.02), as it must.
2. **The seed picks the solution; the direction term barely changes it.** C and D with the same seed end with nearly the same phase pattern and positions (s2: P +.33 −.95 −.03 −.95 | −.44 +.71 −.02 +.70 against +.36 −.95 −.01 −.95 | −.43 +.79 −.03 +.79). Three seeds, three motifs.
3. **The remaining failure is OR's "off" above the lowest level, not the twist.** In plain trees, all 256 inputs at depth 3 and 2,000 at depth 4: the four weak runs call **every** node "off" with 4 or more leaves below "on" (100% wrong, in C s3, D s1, D s3 from 4 leaves; in C s1, C s2 from 8 leaves). Every "on" is right, and every node just above the leaves is right. That is exactly where .880 = (15/16)² comes from. D s2 makes no error there. In twisted trees the weak seeds also err most at "off" nodes (root with one plain-off and one twisted-on child: 109–153 of 153 wrong in C s1, C s3, D s1, D s3), with fewer errors on "on" nodes.
4. So the twist problem of 17:29–21:16 is solved at the level of the code in every seed, and what is left is the old weakness of 19:08: "off" fades with height, and in this shape it fades completely in 2 of 3 seeds.

**Plainly:** pairing did what it was designed to do (a twist is a clean swap; every volume learned partner = opposite). One volume, D s2, is the best twist tree so far at every depth (.995 at 8 inputs, .97 at 16, .535 at 128, plain OR exact at every depth). But the bar is every seed, and 2 of 3 are not close (.735–.815), because they never learned to pass "off" up more than one level. 6 runs, 3 seeds per arm.

**Next (for the owner to choose; not started):**
- More seeds of D (4–9, about 30 minutes for 6) to see how often the good motif appears; if it is common, a fixed starting motif or a seed screen at step 1,000–2,000 is a fair recipe for a part.
- Attack the "off" directly: the hand tree (20:32) carried "off" through a bias that the plain OR tree in `treevol.py` also found (exact 3 of 3 without the phase code); a training term on "off" nodes above height 1, or balanced trees (19:08) together with pairing.
- The plan's other fallback: the tree of tubes (the twist as a ring half-turn seam).

## 2026-12-07 09:50 — Seamless composition of point-cloud volumes (`ca/compose.py`): built; a pilot that failed; predictions

- Owner: "I want to create a method that those volumes can be seamlessly composed". Approved: (1) **shared distance curve**: every school trained with one common distance → strength curve, then two trained volumes are placed together and tested with no glue; (2) **membrane** (fallback): both volumes frozen, only the positions of a thin layer of new points at the seam are trained. Baselines: a glue layer and a volume trained from scratch. 3 seeds.
- **New file `ca/compose.py`.** Above every board cell the same motif of 16 points (one rule everywhere). Point j speaks to point i with strength `s_j × C_i(d)`: s_j is the sender's speaking strength, d the distance between their positions (across neighbouring cells too, cut at 1.8), and `C_i(d) = f(d) + δ_i(d)`: the volume's curve f (4 band heights at 0, 0.45, 0.9, 1.35) plus the point's own listening offsets δ_i. Per point also a bias and a listening gain. No link has a number of its own; training moves the points.
  - **Sockets.** Input points at depth 0, output points ("ports") at depth 1.2, at fixed places in the cell, speaking with strength 1, so a port looks to the next volume exactly like a board cell. **Composing = put B 1.2 higher**, so B's input points fall exactly on A's ports: A's ports become B's inputs. Nothing else is done. Points of the two volumes within reach of each other now hear each other (cross-talk at the seam); a point listens with its own profile.
  - Schools: `life` (board → next Life state), `count` (board → 9 ports: own state and "count ≥ k", k = 1..8), `fromcount` (the 9 count ports → next Life state). Tasks: **T1** life → life (A = Life seed s, B = Life seed s % 3 + 1; target: two Life steps); **T2** count → fromcount (seed s; target: one Life step).
  - Curve modes: `own` (each school learns its f from the same start), `shared` (f learned once by a Life school, seed 0, then frozen for every school).
  - Per composition: parents; **hand-off** (A's ports thresholded to ±1 and given to B as a board: the best a chain of these two can do); **merge** (zero-shot, experiment 1); **merge one-way** (diagnostic: A cannot hear B, isolates the cross-talk); **membrane** (4 new points per cell, speaking +1, +1, −1, −1, listening with A's curve, only their 12 position numbers trained, 600 steps, depth kept within ±0.6 of the seam); **glue** (A's whole column → B's inputs through a learned 1×1 map, A and B frozen, no geometric contact; 600 steps). Scratch: one 32-point volume, depth 2.4, trained on the composed task directly, 5,000 steps (= the two parents' steps together).
  - Training: 2,500 steps, batch 64, Adam 3e-3 cosine, gradient clipped at 1, noise 0.05, cross-entropy on the port, scored at 5 and 8 settles (merged pairs at 12 and 16). Test: 256 boards (`ca.boards`, seed 999): % wrong cells, % boards fully right. Predicting "all dead" gives 22.3% wrong (Life) and 20.5% (two Life steps).
- **Pilot that failed (one seed each, kept as a finding):** with a single curve for the whole volume (only a listening gain per point, no per-point profile), a Life school did not learn: 22–26% wrong after 2,500 steps in 4 of 4 runs (curve school + 3 seeds; = "all dead"), and 12–15% after 800 steps with other settle schemes (2 runs); even copying the board failed (25%, 300 steps). With each point's own listening offsets (as in `clusterpass.py`, where Life was learned exactly) it learns: 0.2% wrong after 800 steps (1 run). So **one curve shared by every point is too weak for Life here**; the curve is kept as the common part of every point's profile. Consequence for experiment 1: when two volumes meet, each point already listens with its own profile, so sharing the curve changes nothing at the seam by construction; the `own` / `shared` comparison only asks whether a common starting curve matters at all.
- **Run:** `ca/run_compose.sh` (curve school, 18 schools, 12 compositions, 6 scratch volumes; 4 at a time). Lines: `ca/results/compose_runs.jsonl`; logs `ca/results/logs/cmp_*.log`.

**Predictions (written before any composition was run):**
- C1. Schools learn: Life ≤ 1% wrong cells and count ports ≤ 1% wrong in ≥ 5 of 6 runs each.
- C2. Hand-off works: T1 and T2 ≤ 2% wrong in ≥ 2 of 3 seeds per mode.
- C3. **Zero-shot merge is clearly worse than hand-off**: ≥ 3 points more wrong cells in ≥ 2 of 3 seeds, per task and mode. Reason: the points next to the seam were trained without neighbours across it, and B's input is now a graded neuron that also hears B.
- C4. One-way merge sits between: most of the damage comes from B talking back into A (one-way within 2 points of hand-off in ≥ 2 of 3).
- C5. Own vs shared curve: no difference larger than seed spread.
- C6. Membrane (12 numbers, positions only) recovers at least half of the gap between merge and hand-off in ≥ 2 of 3 seeds per task. Low confidence.
- C7. Glue reaches hand-off level or better (≤ 2% wrong) in ≥ 2 of 3.
- C8. Scratch (5,000 steps): T2 (one Life step) ≤ 1% in ≥ 2 of 3; T1 (two steps) harder, worse than hand-off in ≥ 2 of 3.

## 2026-12-07 11:55 — Composition, first round: the trained volumes do not rest, so nothing can be stacked; rerun with resting enforced

**Run (round 1, settings of 09:50 with settles scored at 5 and 8, merges at 12 and 16):** curve school + 18 schools + the first 6 compositions, then stopped. Lines kept in `ca/results/compose_runs_v1_notresting.jsonl`, logs in `ca/results/logs/compose_v1_notresting/`, weights in `ca/runs/compose_v1_notresting/`.

- Schools (worse of settles 5 / 8, % wrong cells): Life own 0.00 / 0.00 / 16.1, shared 0.82 / 0.01 / 3.7; fromcount 0.00–0.01 in 6 of 6; count 1.4–7.5 in 6 of 6 (per port: the thresholds "count ≥ 2..4" are the weak ones, up to 30% wrong).
- T1 (Life → Life), own curve, seed 1, both parents exact: **hand-off 0.01% wrong, zero-shot merge 20.5% (= "all dead"), one-way merge 20.8%, glue 22.9%.** Seeds 2, 3 (one weak parent): hand-off 14.5–14.7%, merge 79.5%.
- **Why (diagnosed on seed 1):** Life volume A alone is right at 5 and 8 settles and then flips every cell back and forth: 22.1 / 78.1 / 21.8 / 78.3% wrong at 12 / 16 / 24 / 40 settles. It found a passing pattern, not a resting point, so its port never holds an answer for B to read. Even with B hearing nothing of A but the ports and A deaf to B, the merge stays at 20.6–21.6%. B alone rests better (0.2–0.7% at 12–40).
- So this round tested nothing about seams. It repeats the addition lesson (2026-11): settling must reach a resting point; two settle counts 3 apart were not enough to force it.
- Glue and membrane were also capped by their learning rate (at 3e-3 for 600 steps a glue weight can move at most about 1.8).

**Changes in `ca/compose.py` (round 2):** schools scored at 8 and 16 settles (merges at 24 and 32), and every score also reported at a settle count never trained (32 for schools, 48 for merges) to show whether the answer rests; glue learning rate 3e-2, membrane 1e-2; the count ports' ring widened from radius 0.3 to 0.4; `fit` now clips gradients in the curve school too (it got a generator, so clipping was silently off). Predictions of 09:50 stand for round 2.

## 2026-12-07 13:25 — Composition round 2 stopped (asked to rest, Life no longer learned); settling pilot; round 3 started

- Round 2 (scored at 8 and 16 settles, full update, Adam 3e-3): Life own seed 1: 22.4% wrong (= all dead); curve school 5.9 / 8.7 / 13.2% at 8 / 16 / 32; count 5.9–7.6%; fromcount 0.10 / 0.17 / 0.37%. Stopped after these 4. Kept in `ca/results/compose_runs_v2_stopped.jsonl`, `ca/results/logs/compose_v2_stopped/`.
- **Pilot, Life school seed 1, 1,200 steps, one run each** (% wrong at the trained settle counts / at 32 and 33, never trained):

| settling | trained counts | at 32 / 33 |
|---|---|---|
| half step (x ← ½x + ½ tanh), Adam 3e-3 | 0.55 / 1.08 | 2.48 / 2.70 |
| **half step, Adam 1e-2** | **0.009 / 0.027** | **0.45 / 0.48** |
| 0.3 step, Adam 3e-3 | 0.09 / 0.47 | 2.41 / 2.48 |
| full step, scored at 8 and 9 (rules out a 2-cycle) | 0.95 / 0.82 | 12.1 / 10.5 |

- Half steps with a faster rate give a volume that is right and nearly at rest (drifts by 0.4 points by 32 settles). Chosen for round 3: `ALPHA=0.5`, Adam 1e-2 for schools and scratch (membrane 1e-2, glue 3e-2 as before), scored at 8 and 16; merges at 24 and 32, checked at 48.
- **Round 3:** `ca/run_compose.sh` (curve, schools, then compositions: shared curve first, then own); `ca/run_compose_scratch.sh` (6 scratch volumes, 32 points, 2,500 steps, own curve). Predictions of 09:50 stand; C8's scratch now has 2,500 steps (one parent's budget), not 5,000, to fit the time.

## 2026-12-07 14:45 — Round 3 restarted after a container reset; third option added: a frozen standard port slice; predictions

- The cloud container reset while round 3 was in its first batch (all running jobs lost, nothing written). Restarted from the start at 14:35 with `ca/run_compose.sh` (now also runs the 6 scratch volumes at the end). The scratch runs on the owner's PC were stopped (owner was using it).
- **Owner: "yes"** to the main log's proposal (14:21): a **standard port**, a frozen slice shared by every part, at the part's ends. Note: this experiment's sockets already fix the *signal* (ports at fixed places, ±1, read like a board cell); the standard slice also fixes the *neurons around the socket*.
- **Code, `ca/compose.py`:** `Slice`: 4 points per cell around a socket (depth within ±0.35 of it), each with its own speaking strength, bias, listening gain and listening offsets. `python compose.py portref life` learns it once in a Life school (seed 0, shared curve; the same slice at the input and the output end), `portref count` learns the ring socket's slice in a count school (input end: the frozen Life slice). Mode `std` (shared curve): every school has the frozen slice of its input socket at the bottom and of its output socket at the top, and learns everything else with them in place. In a merge the top slice of A and the bottom slice of B are the same points, kept once. Existing modes are unchanged (checked: identical outputs from the same weights).
- **Run:** `ca/run_compose_std.sh` (2 reference runs, 9 schools, 6 compositions), queued after `run_compose.sh`.
- **Predictions:** S1. Zero-shot merge with the standard slice is better than without it (mode `shared`) by ≥ 3 points of wrong cells in ≥ 2 of 3 seeds per task. S2. It still does not reach hand-off level (within 1 point) in most seeds: the slice fixes the neurons at the socket, not the cross-talk between the parts' interiors. Low confidence on both.

## 2026-12-07 18:50 — Composition runs moved to the owner's PC; corrections; stages 1–2 (partial) in

- The cloud container resets whenever the session goes idle (twice lost all running jobs), so all runs moved to the owner's PC (owner: "you can run it in this machine"), in a separate worktree, with the resumable `ca/run_compose_all.sh` job list. Results are pushed per stage (owner: "push").
- **Correction to 14:45:** the 6 scratch runs on the PC were **not** stopped; they finished at 14:23 (about 2.2 h each, code of 8b17aba, scratch path unchanged since) and are reused for stage 6. % wrong at 24 / 32 / 48 settles: T1 (two Life steps) seeds 1–3: 20.5 / 18.5–18.4–21.2 / 19.3–19.4–19.6 (≈ all dead, 3 of 3); T2 (one step) seed 1: 0.0 (all boards right), seeds 2, 3: 22.3, 23.0 (all dead).
- Stage 1–2 results so far (% wrong at 8 / 16 / 32 settles; 32 never trained), in `ca/results/compose_runs.jsonl`:
  - Life, own curve: 0.000 / 0.003 / 0.032; 0.000 / 0.002 / 0.041; 0.020 / 0.038 / 0.238. **Half steps fixed the resting problem (3 of 3).**
  - Curve school (seed 0): 22.3% at every count (failed). Yet Life schools listening with that frozen curve (plus their own offsets) learn: 0.000 / 0.003 / 0.104; 0.000 / 0.006 / 0.015; 0.000 / 0.002 / 0.009 (3 of 3).
  - Standard Life port slice (portref life): 0.000 / 0.000 / 0.075.
  - fromcount: shared 3 of 3 and own seed 1 exact (≤ 0.009). count (the weak school): shared 2.75 / 0.52 / 1.70 (worst count), own seed 1: 7.10.

## 2026-12-07 20:35 — Stage 3: joining with no glue fails in 6 of 6 because a trained part latches; new arm `track`; predictions

**Stage 3 (owner's PC, pushed 354a909):** compositions, shared curve, % wrong cells at 24 settles, seeds 1 / 2 / 3 ("all dead" ≈ 20–22%):

| | hand-off | zero-glue join | one-way join | membrane (12 numbers) | glue |
|---|---|---|---|---|---|
| T1 Life → Life (parents exact 3 of 3) | 0.01 / 0.03 / 0.003 | 33.8 / 65.0 / 20.8 | 72.6 / 70.3 / 20.9 | 37.2 / 24.0 / 27.6 | 8.9 / 20.5 / 20.0 (18 numbers) |
| T2 count → fromcount | 10.5 / 0.30 / 3.9 | 24.0 / 22.4 / 20.6 | 26.9 / 22.4 / 17.3 | 24.5 / 19.1 / 26.3 | 10.2 / 22.3 / 4.6 (234 numbers) |

portref count (ring socket slice): 1.24 / 1.25 / 1.36% at 8 / 16 / 32.
- Predictions of 09:50: C2 (hand-off ≤ 2% in ≥ 2 of 3) held for T1 (3 of 3), failed for T2 (1 of 3: the counter is weak); C3 (join ≥ 3 points worse than hand-off) **held, 6 of 6**; C4 (one-way close to hand-off) **failed, 0 of 6**; C6 (membrane recovers half the gap) **failed, 0 of 6**; C7 (glue at hand-off level) **failed** (0 of 3 for T1).
- **Diagnosis (T1, seed 1, B = Life school shared seed 2, no training):** A's port is saturated (mean |x| = 0.9997), and B on `sign(port)` or `tanh(3 × port)` is right (0.00–0.01%); yet B hearing *only* A's port, with A deaf to B, is 70.6% wrong. Then B alone, true board held back for k settles (zeros or −1 before it), scored at 16 / 24 / 40: k = 0: 0.01 / 0.02 / 0.02; **k = 2: 31.2 / 31.2 / 31.2**; k = 4: 31.4; k = 8: 68.7 / 65.0 / 62.6 (with −1 before: 22.8 at every k ≥ 2). `late_test` on the same volume: 31.2 / 31.4 / 64.9% for k = 2 / 4 / 8.
- **Reading.** A trained part rests, but *where* it rests depends on what it saw first, not only on its present input: it latches. In a join A needs a few settles before its answer is there, so B always latches on the empty early input and never lets go. This is why the join, the one-way join, the membrane and the glue (all of which hand B a late input) fail, and why hand-off (B starts with its input already in place) works. It is a property of the part, not of the seam. **Condition for seamless composition: a part must follow its present input (one resting state per input, no memory of the start).**

**New arm `track` (`ca/compose.py`, `ca/run_compose_track.sh`):** shared curve; each school is trained with its input arriving late or changing: for the first k settles (k = 0–8, random per batch) the input points hold zeros or another board; scored at 16 and 24 settles. Everything else as `shared`. Every school line now carries `late` (k = 2, 4, 8) and every composition `late_parentB`. 9 schools + 6 compositions, queued on the PC after stage 5.

**Predictions:**
- K1. Track schools learn their task (Life, fromcount ≤ 0.5% wrong at 16 / 24) in ≥ 5 of 6, and the late test is ≤ 1% at k = 2, 4, 8 in ≥ 5 of 6.
- K2. T1 zero-glue join of track parts within 1 point of hand-off in ≥ 2 of 3 seeds. This is the test of the method.
- K3. T2 join within 2 points of its hand-off in ≥ 2 of 3 (hand-off limited by the counter).

## 2026-12-07 20:55 — Owner: "We can build a delay layer". Tested on the stage-3 parts: a delay alone does not fix the join; delay + no cross-talk does (exact). New arm `gap`; predictions

- Test (no training; T1 = Life → Life and T2 = count → fromcount, shared curve, the stage-3 parts; % wrong at 16 / 32 settles after the delay). Delay = B's points held silent for k settles while A settles, then released:
  - T1 seeds 1 / 2 / 3, k = 0: 36.1 / 64.8 / 20.7; k = 8: 36.3 / 60.2 / 45.1; k = 16: 35.9 / 61.8 / 45.7. T2 k = 16: 23.1 / 28.5 / 16.8. **A delay alone does not help (0 of 6).**
  - T1 seed 1, k = 16, all three: full join 35.9; A deaf to B: 39.3; **A deaf to B and B hearing nothing of A but the port: 0.02 / 0.03** (k = 0 in the same setting: 71.0).
- **Reading.** Two separate causes, both needed for the join to fail, both needed to remove: (1) B latches on its first input (fixed by a delay, or by `track` training); (2) cross-talk: B's points hear A's interior points (and A hears B) because they lie within reach of each other (B's lowest free points 1.4–1.7 deep, A's highest 0.9–1.05; reach 1.8). With both removed the join is exact with no training at all.
- **Code, `ca/compose.py`:** every composition now also reports `merge_delay` (B silent for 16 settles) and `merge_delay_portonly` (delay, and B hears only A's ports). `ZV` (socket spacing) and `GAP` (free points kept ≥ GAP from both socket planes) are settable; defaults reproduce the old volumes exactly (checked: T1 seed 1 merge 33.8 as before).
- **New arm `gap` (`ca/run_compose_gap.sh`):** `track` training (late / changing input) **plus geometric insulation**: sockets 2.4 apart, free points ≥ 0.95 from both socket planes, so the free points of two joined parts are ≥ 1.9 apart (checked: 2.09 > reach 1.8) and touch only through the socket. Queued on the PC after `track`.
- **Predictions:** G1. Gap schools learn (Life, fromcount ≤ 0.5% at 16 / 24) in ≥ 5 of 6 (they hear the board from ≥ 0.95 away: some risk). G2. T1 zero-glue join of gap parts within 1 point of hand-off in ≥ 2 of 3, with no delay. G3. In `track` (no insulation), `merge` stays far from hand-off (≥ 3 points) in ≥ 2 of 3 while `merge_delay_portonly` is within 1 point: tracking removes latching but not cross-talk.

## 2026-12-08 05:20 — Stages 4–5, track and gap arms done (owner's PC); all pushed

Run on the owner's PC in the `cc-compose` worktree, 6 jobs at a time, 1 thread each: stage 4 (9 `std` schools), stage 5 (12 compositions, `std` and `own`, with `merge_delay` fields), `run_compose_track.sh` and `run_compose_gap.sh` (TS=16,24; gap also ZV=2.4 GAP=0.95). All 84 jobs finished by 04:09. Every line: `ca/results/compose_summary_1208.txt`; logs in `ca/results/logs/`. One run per seed, 3 seeds per arm. (Side note: on 12-07 the stage-2 runner was briefly doubled; duplicate copies were killed, the oldest kept; results are deterministic per seed.)

**Schools** (% wrong at 16 settles; seeds 1 / 2 / 3):
- std: Life 0.002 / 0.000 / 0.000; fromcount 0.003 / 0.012 / 0.018; count 1.64 / 0.81 / 0.98. Late test of the std Life parts: 22.8% at k = 2, 4, 8, i.e. **they latch completely**.
- track: Life 0.44 / 0.09 / 0.20, late 0.42–0.49 / 0.03–0.07 / 0.10–0.26; fromcount ≤ 0.04, late ≤ 0.05; count 0.49 / **18.2 / 16.7** (2 of 3 failed).
- gap: **all failed**: Life 13.6 / 21.9 / 8.9; fromcount 8.8 / 3.3 / 21.8; count 20.8 / 26.6 / 26.6.

**Compositions, T1 Life → Life** (% wrong at 24 settles, seeds 1 / 2 / 3):

| arm | hand-off | join | join + delay | delay + port only | glue |
|---|---|---|---|---|---|
| shared | 0.01 / 0.03 / 0.003 | 33.8 / 65.0 / 20.8 | – | – | 8.9 / 20.5 / 20.0 |
| own | 0.01 / 0.02 / 0.14 | 33.7 / 27.0 / 22.7 | 23.7 / 22.5 / 21.9 | **0.04 / 0.22** / 17.2 | 20.5 / 20.5 / 10.3 |
| std | 0.006 / 0.0 / 0.0 | 20.5 / 20.5 / 20.5 | 22.8 / 19.1 / 21.5 | 1.46 / 0.94 / 0.72 | 20.6 / 20.5 / **0.0** |
| track | 1.34 / 0.47 / 1.20 | 23.0 / 54.2 / 63.2 | 34.4 / 36.9 / 66.1 | **1.60 / 0.55 / 1.39** | **1.30 / 0.48** / 23.5 |
| gap | 20.6 / 20.4 / 20.2 (parents failed) | 40.9 / 26.6 / 20.5 | 29.1 / 22.9 / 25.6 | 30.6 / 24.5 / 23.0 | 20.5 / 23.9 / 26.7 |

**T2 count → fromcount:** hand-off own 27.1 / 1.21 / 0.74, std 4.24 / 2.55 / 2.65, track 1.51 / 22.3 / 29.0 (weak counters in seeds 2, 3). Join 21.6–77.8 in every arm and seed. Delay + port only: own 34.4 / **1.27 / 1.04**, std 23.9 / 29.0 / 12.5, track **1.45** / 24.1 / 21.5. Glue: own 2.3 / 22.3 / 0.32, std 2.6 / 9.5 / 0.98, track 0.70 / 20.8 / 3.8. Gap: everything ≈ 22.3 or 77.7 (parents failed). Membrane never better than all-dead in any arm (13.4 at best).

**Predictions:**
- S1 (std join ≥ 3 points better than shared in ≥ 2 of 3 per task): T1 2 of 3, but only by falling to "all dead" (20.5); **T2 0 of 3 (worse: 67.8 / 31.6 / 77.8 vs 24.0 / 22.4 / 20.6). Failed.** S2 (std join not at hand-off): held, 6 of 6.
- K1 (track schools learn and follow late input): **held**, Life and fromcount 6 of 6 (≤ 0.44% and late ≤ 0.49%). Count failed in 2 of 3.
- K2 (T1 track join within 1 point of hand-off): **failed, 0 of 3** (23–63%). K3 (T2): failed, 0 of 3.
- G1 (gap schools learn): **failed, 0 of 6**. G2: untestable (parents failed).
- G3 (track: join far from hand-off, delay + port only within 1 point): **held for T1, 3 of 3** (1.60 vs 1.34, 0.55 vs 0.47, 1.39 vs 1.20); T2 only seed 1 has a working counter, and there it holds (1.45 vs 1.51).

**Reading.** Tracking removes latching (the late test drops from 22.8% to < 0.5%), but the plain join still fails in every arm: cross-talk alone is enough to break it. Cutting cross-talk (B hears only A's ports) plus the delay gives a join close to hand-off in all arms with working parents (8 of 9 T1 runs ≤ 1.6%). Tracking also makes glue work (T1 1.3 / 0.48 vs shared 8.9 / 20.5). The geometric insulation tried (sockets 2.4 apart, free points ≥ 0.95 from both planes) stops the parts from learning at all, probably because most free points end up beyond reach of the input board. A softer version (gap 0.5–0.7) or insulation by links (port-only wiring at the seam, as in the diagnostic) is the obvious next test.

## 2026-12-08 05:40 — Track parts with only the port between them join without a delay; asymmetric insulation (`gap2`); predictions

- Check (cloud, no training, track parts of last night; `merged_fn(only_port=True)`, **no delay**; % wrong at 24 settles, seeds 1 / 2 / 3): T1 Life → Life **2.25 / 0.79 / 2.06** (hand-off 1.34 / 0.47 / 1.20); T2 count → fromcount 1.34 / 24.3 / 24.2 (seeds 2 and 3 have the failed counters, 18.2 and 16.7). So once a part follows its input, the delay is no longer needed: **tracking + insulation is enough**, and what is left to solve is insulation that the volume's own geometry provides.
- Why `gap` failed (0 of 9 schools learned): free points ≥ 0.95 from the board are too far to read it. But insulation only needs A's points and B's points to be more than the reach apart: clearance below the output socket + clearance above the input socket > 1.8. It need not be even.
- **New arm `gap2` (`ca/run_compose_gap2.sh`, code: `GAPB`, `GAPT` in `ca/compose.py`):** track training; sockets 2.4 apart; free points ≥ 0.5 above the input socket (close enough to read it) and ≥ 1.35 below the output socket (the port still within reach, at the curve's last band). Joined parts' free points ≥ 1.85 apart (checked on a smoke build: 2.05).
- **Predictions:** G2-1. Life and fromcount schools learn (≤ 0.5% at 16 / 24) in ≥ 4 of 6 (the port is heard only at the far band: real risk). G2-2. Where both parents learn, the T1 zero-glue join (no delay, no mask) is within 1.5 points of hand-off in ≥ 2 of 3.
