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
