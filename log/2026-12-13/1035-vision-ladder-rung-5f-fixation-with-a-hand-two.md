## 2026-12-13 10:35 — Vision ladder rung 5f: fixation with a hand two-point detector scaffold, design and predictions

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L29 Motion detectors report temporal frequency: the same turn reads ±70% across textures, and lateness, not loudness, caps steadying. **Do:** fix the loop's lag before cleaning the eye. ([constancy], 
  reflex L05 (you changed vision/fixate.py) Parts are schooled on one upstream checkpoint (every shelf medulla on lamina glam_s2), and tests have loaded the wrong one silently. **Do:** load upstream parts by the name recorde
  reflex L21 (you changed vision/fixate.py) A raw sense that is nearly flat over the range that matters cannot be schooled into a reflex (loom on raw brightness 0/3). **Do:** adapt and amplify the sense first. ([SCHOOLS fail
  reflex L30 (you changed vision/results/glam_bp_s1.log) A lamina that reports one-tick change drops local direction; a band-pass lamina restores part of it. **Do:** check what the upstream code keeps before schooling the next layer hard
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner's choice (12-13 10:33, Director card): **hand two-point detector scaffold**. Session claude:qrvqbe.
**Lookup and reuse** (`python lookup.py vision`, `steer`): L14 (tanh cells cannot make a product, incl. my two-layer medulla) is why the
product is a scaffold; L08 (count the loop's lag) noted, the body lag is drum.py's TAU = 3; shelf job navigation/steer (steer_s1-3)
is the named replacement for the turn-gain scaffold S3 (not wired yet). Learned part reused: band-pass lamina glam_bp_s1-3 (pool lead, reframed).
**Board** (`vision/fixate.py`): live body, the bug turns and the eye sees the world rotated by its heading. Scaffolds S1 two-point detector,
S2 opposition evidence map (leaky, 6 ticks), S3 turn gain K = 1.5. Arms on the same worlds: twopoint (glam_bp), twopoint_old (glam_s2),
bright (brightness contrast), shelf (glam_s2 + gmed_port_s1_c13 magnitude locator), none. 64 worlds x 300 ticks, 1/2/3x, lamina seeds 1/2/3.
Smoke run (8 worlds, 2x, not counted): twopoint 0.37 front, bright 0.07, none 0.14.
**Predictions:** (1) twopoint keeps the figure within +-1 column of the front >= 2x the none arm and above bright and shelf, at 1-3x, 3/3 seeds;
(2) twopoint (glam_bp) > twopoint_old (glam_s2) in 3/3 (the lamina lead carries into behaviour); (3) camouflage: twopoint front <= none + 0.05
(no false fixation). Would change my mind: if bright matches twopoint, a figure is as easy to fixate by contrast and motion adds nothing here.

### Results: the two-point scaffold barely steers; a perfect locator fixates; brightness fixates everything

First full run (K = 1.5) was invalid as a test of the eye: an ORACLE arm (true figure column) never held the figure within +-1 column
(front 0.00, mean |bearing| 1.65): a proportional turn at that gain lags a figure moving 0.12-0.24 col/tick. Moved to `results/bad/`.
Gain retuned on the oracle loop only (K = 5, worlds rng 5, 32 worlds, 2x; oracle front 1.00), then all arms rerun on the test worlds
(rng 9000+, 64 worlds x 300 ticks, 1/2/3x, lamina seeds 1/2/3). I also tried, on the tuning worlds only, relative-motion evidence
(identical argmax, as it must be) and evidence leaks 2/15/30 ticks (0.19-0.21): no change, so I stopped tuning.

Share of ticks with the figure within +-1 column of the front (chance ~0.17), 1x/2x/3x:

| arm | figure against the bg, lamina s1 / s2 / s3 | camouflage (moves with the bg), s1 / s2 / s3 |
|---|---|---|
| twopoint (S1-S3 on glam_bp) | .22/.24/.20 · .21/.26/.23 · .27/.20/.24 | .21/.20/.20 · .18/.19/.21 · .23/.22/.19 |
| twopoint_old (on glam_s2) | .21/.20/.20 · .20/.20/.20 · .21/.19/.20 | .19/.18/.18 · .17/.21/.18 · .18/.15/.18 |
| bright (contrast) | .47/.57/.53 · .51/.46/.44 · .50/.49/.46 | .57/.61/.57 · .47/.60/.62 · .64/.54/.58 |
| shelf medulla magnitude | .15/.18/.20 · .18/.18/.24 · .22/.20/.22 | .22/.21/.17 · .19/.20/.23 · .21/.19/.26 |
| oracle (true column) | 1.00 everywhere | 1.00 everywhere |
| none | .16-.17 | .16-.17 |

Predictions: (1) twopoint >= 2x none and above bright and shelf: **failed** (0.20-0.27 vs none 0.17; bright 0.44-0.57).
(2) glam_bp > glam_s2 under the scaffold: weakly held (by 0.00-0.07 in 8/9 cells). (3) camouflage <= none + 0.05: held (0.18-0.23).
Brightness fixates the camouflaged figure just as well (0.47-0.64): it is not motion vision.

**Reading.** The loop works (oracle 1.00) and the scaffold supplies the product, so the missing link is the LOCATOR: a per-column direction
right 64-74% of the time cannot pick one column of twelve. In the probe (rung 5b) even the hand detector on the raw image located the figure
only 0.33-0.41; in closed loop it is worse, because steering changes the slip the evidence map is integrating. Figure from flow in this
12-column eye needs evidence pooled over space and time along the figure's path (a tracking memory that shifts with the bug's own turn,
the efference copy rung 3 already has), not a better per-column detector. Scaffolds kept as written (S1-S3), none retired.

### Two quick tries on the tuning worlds only (rng 5, 32 worlds, 2x; not test results)
- S4 tracking (TRACK=1): the evidence map shifted with the bug's own turn (true turn; the forward cell would supply it). Front 0.17-0.19
  (leak 6/15/30) vs 0.21 untracked: no help. The evidence itself is too weak to accumulate.
- S5 both (BOTH=1/2/4): brightness candidates weighted by the two-point opposition evidence. Front 0.29-0.34 against the bg, 0.21-0.27 on
  camouflage (brightness alone 0.52 / 0.55): motion makes the pick more specific but loses more than half the fixation. Not pursued.
Stopping rung 5 tuning here; the owner decides whether to continue (bigger eye with path pooling) or pause figure-from-flow.
