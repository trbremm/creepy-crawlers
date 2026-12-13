## 2026-12-13 03:58 — Vision ladder rung 5d: a medulla schooled on the band-pass lamina, design and predictions


Session claude:qrvqbe, overnight. Follows LOG 2026-12-13 02:40 step 5 (band-pass lamina glam_bp_s1-3, pool lead).
**Run.** The shelf recipe (gap.py, LOG 12-08) on the new lamina: `STAGE=medulla ARM=port MS=1,2,3 CURR=1000 LAMNAME=glam_bp SUF=_bp`,
pairs (SEED, LSEED) = (1,1), (5,2), (6,3); 3,000 steps from scratch.
**Predictions.** (1) wide-field motion (gap.py's own test, sign at 1-3x, N12) within 0.03 of the shelf gmed_port_s*_c13 (0.89-0.92);
(2) direction under a one-column figure from the new medulla's own read-outs (oppose.py, VEYE-style swap) above the shelf medulla's 0.58-0.62,
ideally near the hand-on-lamina 0.68-0.74. Would change my mind: (1) holds but (2) stays ~0.6, i.e. the medulla's school (all columns same
target) throws away local direction even when its input carries it; then it needs the per-column sign target (localmed LOSS=sign) on this lamina.

### Results (~05:55)

Wide-field motion (gap.py's own test, sign, N12, mixed textures; shelf c13 -> on glam_bp):

| seed | ½x | 1x | 2x | 3x |
|---|---|---|---|---|
| s1 | 0.60 -> 0.52 | 0.88 -> 0.92 | 0.94 -> 0.96 | 0.93 -> 0.92 |
| s5 | 0.55 -> 0.64 | 0.84 -> 0.84 | 0.95 -> 0.93 | 0.93 -> 0.90 |
| s6 | 0.55 -> 0.54 | 0.75 -> 0.90 | 0.92 -> 0.94 | 0.93 -> 0.94 |

Prediction (1) **held** (within 0.03 at 2-3x, better at 1x in 2/3; ½x stays a known limit). The band-pass lamina costs the turning skill nothing.
Prediction (2) **failed**: direction under a one-column figure from the medulla's own read-outs 0.53-0.57 (shelf 0.58-0.62; hand on the same
lamina 0.68-0.74). Opposition locator 0.30-0.44 (shelf 0.29-0.38), camouflage 0.19-0.31. The mind-changer was hit: the medulla's school (one
target shared by all columns) throws local direction away even when its input carries it.

**Next, running:** the per-column direction school on this eye: `SEED=1|5|6 LAMW=glam_bp_s<1|2|3> MEDW=gmed_port_s{seed}_bp LOSS=sign
OPP=0.5 LSUF=_bpsign localmed.py` (1,500 steps). Bar: direction >= 0.68 (the hand on this lamina) at 1-3x in 3/3, wide-field kept.

### Direction school on the new eye (~06:20): failed 3/3

| medulla | direction under figure 1x / 2x / 3x | opp locator | camouflage opp |
|---|---|---|---|
| gmed_local_bpsign s1 (lamina glam_bp_s1) | 0.56 / 0.56 / 0.57 | 0.37-0.42 | 0.23-0.27 |
| s5 (glam_bp_s2) | 0.56 / 0.53 / 0.58 | 0.30-0.41 | 0.19-0.25 |
| s6 (glam_bp_s3) | 0.54 / 0.51 / 0.53 | 0.36-0.41 | — |

Weights moved (max change 1.1-1.4), so the school ran; bar (>= 0.68) failed 3/3.
**Where this leaves rung 5.** The band-pass lamina carries a one-column figure's direction (hand two-neighbour detector 0.68-0.74), but
no medulla of the shelf's slice part has learned to read it out per column: 15 schools tonight (magnitude, sign, fresh, short reach,
on either lamina) all sit at 0.45-0.63. The open question is the part, not the target: a 16-point slice per column with the port relay
seems to favour pooled motion. Candidate next steps for the owner to choose: (a) a two-point correlator as a geometric operation between
neighbouring lamina columns (a named hand scaffold, like the hand detector) and a school to replace it later; (b) a medulla with two
strata (delay + compare, vision.md: the earlier motion work needed a delayed second stratum); (c) leave figure-from-flow and use
brightness contrast (0.60-0.64) for figures.

Notes (~06:35). (1) `results/gmed_local_bpsign_s*.json` hold localmed's built-in tests, which pair the medulla with glam_s2, the wrong
lamina: ignore their 'figure'/'signs' blocks; the numbers above come from `oppose.py` with LAM=glam_bp_s<k>
(`results/oppose_probe_bpsign_s*.json`). (2) Codex (codex:nightlamina) reframed the band-pass lamina lead while this ran: on matched fresh
scenes across densities the slower code scores 64-65% vs the old 56% (raw image 70%), 3/3 seeds; the 70% bar does not hold
(log/2026-12-13/0420-...). My per-density worlds were different pictures at each density. The site now carries the matched numbers.

[04:50 correction](0450-check-which-lamina-feeds-the-local-medulla-tests.md). The three built-in bpsign result files now carry the trained pairs. The warning above applies to the earlier files at 919526bc.
