## 2026-12-13 02:40 — Vision ladder rung 5b: a figure by its opposite direction, design and predictions


Session claude:qrvqbe (Director, overnight; coordinator asked to continue with the opposite-direction idea). Follows LOG 2026-12-13 02:21
(rung 5a: column motion magnitude reads texture loudness; figure from flow by magnitude fails 3/3).

**Idea.** The sign of motion survives texture loudness where its size does not (rung 2c: one turn reads +-70% across textures but
keeps its sign; the BOLT "listen twice" thread found the same for side vs loudness). Flies' figure-detection cells respond to a patch
moving AGAINST the wide-field flow. So: pick the column whose smoothed motion is most opposed to the shared flow.

**Step 1, hand probe** (`vision/oppose.py JOB=probe`): shelf eye glam_s2 + gmed_port_s1_c13, figure_probe worlds (96 per cell, 1/2/3x).
Locators: `opp` argmax_i -sgn(LP(mean m)) * LP_tau(m_i); `oppn` same on m_i / LP(|m_i|) (own units). Scored on all moving-bg ticks and
separately on worlds where the figure truly moves against the background (sgn vfig != sgn vbg), plus camouflage.
**Predictions:** opposing worlds >= 0.55 (vs magnitude 0.32-0.35); same-direction worlds near chance (the idea cannot see those, by design);
camouflage <= 0.30. Would change my mind: opposing worlds < 0.45, meaning even sign is swamped per column.

**Step 2, school** (if step 1 holds): a shared per-column cell on the frozen eye's outputs (density-averaged ring links, 1-3x),
target = figure column when it opposes; 3 seeds; compared with the hand rule on fresh worlds.

### Results (added ~03:45): direction does not rescue figure from flow on this eye; the medulla part blurs columns

**Step 1, hand probe.** The original moving-bg worlds hold few truly opposing figures (33-40 of 96, and slow: |v_fig| 0.08), so I added a
fair condition `oppose` to figure_probe (figure at 0.12-0.24 col/tick against the bg). Results on `oppose`, 96 worlds, eye s1 (seeds 5/6 alike):

| eye | direction right under the figure (best shift -1..+2) | opp locator | magnitude locator | camouflage: opp / magnitude |
|---|---|---|---|---|
| shelf s1/s5/s6, 1-3x | 0.58-0.62 | 0.29-0.38 | 0.35-0.55 | 0.20-0.26 / 0.29-0.45 |
| hand Reichardt, 2 neighbours | 0.73-0.80 | 0.33-0.41 | — | 0.16-0.20 |

Prediction (opposing >= 0.55) **failed**; my stated mind-changer (< 0.45) was hit. What the sign DOES buy: the camouflage false alarm goes to
chance (0.20-0.26 vs magnitude 0.29-0.45). Even the hand detector, right about the figure's direction 3 times in 4, locates it only 0.33-0.41:
background columns flip sign too (texture finer than the eye's spacing aliases), and with 11 of them one usually opposes harder.

**Step 2, direction school** (`LOSS=sign OPP=0.5 localmed.py`; target = sign of each column's slide, softplus; half the figures oppose).
First launch had a bug of mine (the optimiser step sat inside the `else` branch, weights never moved); those results are in `results/bad/`.
Rerun, 1,500 steps, 1-3x after 300 at 1x; warm from shelf s1/s5/s6 and fresh (COLD=1):

| medulla | direction right under figure 1x/2x/3x | opp locator | camouflage opp |
|---|---|---|---|
| warm s1 / s5 / s6 | 0.56-0.59 / 0.53-0.57 / 0.54-0.60 | 0.29-0.41 | 0.19-0.27 |
| fresh s1 / s5 / s6 | 0.58-0.61 / 0.45-0.47 / 0.46-0.51 | 0.32-0.47 | 0.27-0.41 |
| shelf (control) | 0.58-0.62 | 0.29-0.38 | 0.20-0.26 |

**Failed 6/6**: no schooled medulla knows the figure's direction better than the shelf one, and all stay far under the 2-neighbour hand
detector (0.73-0.80). Fresh starts are worse (two seeds below a coin flip).

**Reading.** The eye's medulla is one shared 16-point slice per column whose points sit 0-1 column round the ring (z 0.01-1.0) and hear
neighbours out to the link reach: it was built to pool, and its read-out smears motion over ~2-3 columns (the figure's direction score
falls from 0.58 at shift +1 to 0.31 at +-3). A one-column figure is below what this part can resolve, whatever the loss. Figure from flow
needs either a part with a short reach (a two-neighbour correlator is all the hand detector is) or an eye with many more columns than the
figure is wide AND finer than the texture (aliasing). Both are new parts, not schools on the shelf medulla.

**Next (proposed, not started):** (a) a "narrow" medulla school: same slice part but reach capped at one column, sign loss; bar = direction
under figure >= 0.72 at 1-3x, 3 seeds; (b) then the opposition locator integrated over time along the figure's path (a small tracking
memory), because single-tick argmax is defeated by aliasing even for the hand detector.

### Step 3 (rung 5c), design and predictions, ~03:55: a short-reach medulla

Code: `vision/stack.py` gets `MREACH` (listeners in layers >= 1 hear only within this distance; 0 = the shared 1.6). The medulla sits
RHO = 0.7 radially out from the lamina, so MREACH 1.0 lets it hear about +-0.7 column of lamina, 1.3 about +-1.1.
Arms: `MREACH=1.0|1.3 LOSS=sign OPP=0.5 localmed.py`, warm from shelf s1/s5/s6 (6 runs), 1,500 steps, 1-3x. Probe `oppose.py` with the same MREACH.
**Predictions:** direction under the figure >= 0.72 at 1-3x in 3/3 for at least one reach (bar = the hand two-neighbour detector, 0.73-0.80);
wide-field sign scores (stillmed.sign_scores) drop by <= 0.05. Would change my mind: if direction stays <= 0.65, pooling is not in the reach
but in the slice's own point layout or in the lamina (glam_s2 itself, frozen, reach 1.6), and the next step would be a short-reach lamina too.

### Step 3 results (~04:25): a short-reach medulla does not sharpen it; the blur is already in the lamina

| medulla (warm, sign school) | direction under figure 1x / 2x / 3x | opp locator | camouflage opp |
|---|---|---|---|
| MREACH 1.0, s1 / s5 / s6 | 0.57-0.61 / 0.58-0.61 / 0.59-0.63 | 0.25-0.45 | 0.17-0.30 |
| MREACH 1.3, s1 / s5 / s6 | 0.57-0.60 / 0.56-0.60 / 0.53-0.59 | 0.28-0.41 | 0.17-0.25 |
| shelf s1 at MREACH 1.0 / 1.3, unschooled (control) | 0.40-0.46 / 0.44-0.51 | 0.30-0.51 | 0.29-0.36 |

Prediction (>= 0.72) failed 6/6; the mind-changer (<= 0.65) was hit, so I checked the lamina.
`vision/lamina_blur.py`: the same hand two-neighbour detector on the raw image 0.74-0.80, on the frozen lamina glam_s2's read-outs
**0.57-0.60**. The detail is lost before the medulla. glam_s2's school (gap.py STAGE=lamina) asked each column for its own brightness
change, but only on wide textures, where a neighbour's change is nearly one's own, so pooling cost nothing.

### Step 4 (rung 5c), running: a sharp lamina
`vision/sharplam.py`: same target and port as glam_s2, warm from it, 60% of batches with small figures (localmed.scenes), 1,000 steps,
1-3x after 200 at 1x, seeds 1/2/3. **Prediction / bar:** hand detector on the new lamina >= 0.72 at 1-3x in 3/3, plain-scene target error
within 10% of glam_s2. Would change my mind: if the target error falls but direction stays ~0.6, the slice part's own point layout
(z 0.1-0.94, link reach 1.6) sets the blur and the lamina needs a shorter reach too (MREACH-like for layer 0).

### Step 4 results (~04:40) and a CORRECTION of my reading

Sharp lamina (`sharplam.py`, s1/s2/s3): plain-scene target error fell 7-35% (e.g. 2x 0.0139 -> 0.0087-0.0090) but hand-on-lamina direction
stayed 0.58-0.62 (glam_s2 0.57-0.60). Bar failed 3/3.

**Control that overturns the "blur" reading.** The hand detector on the IDEAL lamina code (lamina.target computed exactly from the image,
perfectly local, no learned part at all) scores 0.57-0.59, the same as the learned lamina and medullas. A [1/4, 1/2, 1/4] spatial blur of the
raw image costs only 0.04-0.06 (0.68-0.76). Splitting the code: plain one-tick change 0.57-0.59 (the clamp never bites: 0.1% of samples);
change smoothed over 3 ticks 0.67-0.71; image + change 0.66-0.70; image 0.75-0.80.
So the earlier sentence "the medulla pools 2-3 columns" (PR 246, site, journal) is **not supported**: the loss is in the lamina's CODE, a
one-tick temporal difference, which keeps the image noise (0.03 per tick) and drops the steady pattern a two-point correlator compares.
Across the whole eye the noise averages out (wide-field motion works 0.89-0.92); under a one-column figure it does not.
The readout-shift curve (0.58 at +1, 0.31 at +-3) shows the background's opposite direction on far columns, not a blur.

### Step 5, running: a band-pass lamina
`TGT=bp sharplam.py`: same school, target = clamp(3 (x - LP5 x)) (the hand detector's own input band), warm from glam_s2, s1/s2/s3.
**Prediction:** hand-on-lamina direction >= 0.70 at 1-3x in 3/3 (ideal band-pass input 0.74-0.80). If it holds, the medulla must be
re-schooled on it (every shelf medulla was schooled on glam_s2 only), which is a new rung, not tonight.

### Step 5 results (~04:55): a band-pass lamina brings local direction back (partly meets the bar)

`TGT=bp SEED=1|2|3 python -B vision/sharplam.py` (1,000 steps, warm from glam_s2, 1-3x). Hand two-neighbour detector on the lamina's read-outs,
direction under a one-column figure moving against the background (96 fresh worlds per density, figure_probe 'oppose'):

| lamina | 1x | 2x | 3x |
|---|---|---|---|
| glam_s2 (shelf, one-tick change) | 0.60 | 0.58 | 0.57 |
| glam_bp s1 / s2 / s3 | 0.74 / 0.73 / 0.73 | 0.69 / 0.68 / 0.68 | 0.71 / 0.70 / 0.70 |
| raw image (ceiling) | 0.80 | 0.74 | 0.75 |

Band-pass target error on plain scenes 0.007-0.012 (glam_s2 against the same target 0.048-0.060). Prediction (>= 0.70 at 1-3x in 3/3):
held at 1x and 3x, **missed at 2x by 0.01-0.02** in 3/3. Gain over the shelf lamina +0.11 to +0.14 at every density, 3/3 seeds.
Evidence type: isolated part + hand read-out on fixed worlds; no learned medulla on it yet, no live body.
Submitted to the verification pool as a lead. **Next:** re-school the medulla on glam_bp (every shelf medulla was schooled on glam_s2), keep
its wide-field skill, then rerun the opposition locator and, if it holds, a fixation board in the drum.
