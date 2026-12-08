## 2026-12-08 15:09 — Normalization audit results: parts break at other densities; a mean over neighbours plus density in school fixes the relay


Follows the design in LOG 2026-12-08 14:52 (code read + predictions). Cloud container, CPU.

**Runs.**
- `MS=0.5,0.75,1,2,3 python library/density.py` -> `library/results/density_sweep.json` (relay_s1..3, seek_v3_s1..3; jitter sigma 0.05; 2 draws)
- controls: `SIGMA=0 MS=2,3 TAG=_sigma0` (exact copies) -> `density_sweep_sigma0.json`; `JIT1=1 MS=1 TAG=_jitter` and `SIGMA=0.02 ... TAG=_jitter02`
  (points moved, no copies) -> `density_sweep_jitter.json`, `density_sweep_jitter02.json`
- new school `ARM=<norm|raw> SEED=1..3 python library/density_school.py` (relay, 4,000 steps, every batch a new density m in
  {0.5, .75, 1, 2, 3} and jitter 0.05; norm = links divided by m) -> `library/results/density_school_<arm>_s<seed>.json`,
  parts `library/parts/relay_dens_<arm>_s<seed>` (not ready, experimental; ~11 min each, 6 in parallel)
- code: `library/density.py` (new; DenseStrip = port.Strip at any density, differentiable), `library/density_school.py` (new).

**Sanity.** m = 1, no jitter reproduces the shelf exactly (relay_s1 median RMSE .0231 at 12, seek_v3_s1 .0775). Prediction 1 holds.

**Shelf parts at other densities** (relay: share of slices followed at 12 / 24 slices; seek: RMSE to the one-tick-late teacher, shelf .077-.090).
Values are seeds 1 / 2 / 3, first jitter draw (second draw in the JSON, same picture).

| m | relay raw (12) | relay norm (12) | seek raw | seek norm |
|---|---|---|---|---|
| 0.5 | .08 / .08 / .00 | .58 / .17 / .00 | .43 / .34 / .71 | .36 / .38 / .69 |
| 0.75 | .17 / .08 / 1.00 | 1.00 / .42 / .42 | .17 / .19 / .37 | .18 / .20 / .33 |
| 1 (shelf) | 1.00 / 1.00 / 1.00 | = | .077 / .081 / .090 | = |
| 2 | .17 / .42 / .17 | .92 / .17 / .08 | .14 / .28 / .15 | .17 / .24 / .17 |
| 3 | .17 / .17 / .08 | .50 / .08 / .08 | .14 / .25 / .17 | .14 / .14 / .14 |

Loudness: mean |input from neighbours| per point grows with m under raw (relay_s1 .86 -> 2.3 -> 3.8; seek_v3_s1 5.2 -> 9.4 -> 15.3) and stays
near the trained value under norm (.64, .60; 4.5, 5.3). So the sum really does get louder, and dividing by m does undo it.

**Controls: which part of "denser" does the damage?**
- Exact copies (sigma 0, only the copies' links to each other are new): raw breaks the relay in 3/3 (followed .08-.17 at 12 slices);
  norm restores it at m = 2 in 2/3 (1.00, 1.00, .33 at 12; .67, .67, .17 at 24), less at m = 3 (.83 / .50 / .25). Seek with norm
  .082-.115 at m = 2-3 (shelf .077-.090), raw .107-.146.
- Points moved, no copies (m = 1): sigma 0.05 breaks the relay at 24 slices in 2/3 (followed .17-.42 for s2, s3; s1 .58-.96) and seek
  rises to .11-.27; sigma 0.02 already costs (relay s3 .71-.83 at 24; seek s3 .14).
So two things go wrong: (a) loudness, which a mean fixes; (b) the parts are tuned to the exact places of their 16 points, and moving them by
2-5% of a slice breaks some of them. (b) is not about normalization: these parts are small tuned circuits, not smooth fields.

**Fix tried: the relay schooled at varied density** (3 seeds per arm; followed share at 12 / 24 slices, 2 jitter draws each):

| m | norm (mean) s1 / s2 / s3 | raw (sum), same school |
|---|---|---|
| 0.5 | .75,.25 / .92,.58 / .67,.75 (24: .08-.92) | .17-.67 |
| 0.75 | 1.00 / 1.00 / .83,1.00 | .25-1.00 |
| 1 jittered | 1.00 in 6/6 (24: .67-.96) | .33-1.00 |
| 1 exact | 1.00 in 3/3 (24: 1.00 in 3/3) | .83 / 1.00 / 1.00 (24: .50-.62) |
| 2 | 1.00 in 6/6 (24: s2, s3 1.00; s1 .71-.79) | .17-1.00 |
| 3 | 1.00 in 6/6 (24: s2, s3 1.00; s1 .62-.79) | .08-.75 |

Final training loss: norm .008-.025, raw .024-.082. With a mean over neighbours, one relay serves every density from 0.75x to 3x at its
trained length in 3/3 seeds, and at twice its length in 2/3; with the plain sum, the same school cannot find one rule for all densities.
Half density (m = 0.5, 8 of 16 points) stays weak in both arms.

**Against the predictions.** 1 held. 2 held (raw breaks at every m != 1 in both parts; for seek "breaks" is RMSE .14-.71 against .08).
3 only half held: norm without retraining was **not** much better in general (relay 1/3 seeds at m = 2, seek about the same as raw at m = 2);
it only works once the points stay where the part learned them (exact copies) or the part is schooled with varied places (density school).

**Per part, where non-normalization would bite** (from the code read in 14:52):
- ribbon / field-port parts (wave, relay, seek, leg, angle, nangle, mult, antenna, bearing, steer; TM tick, tape, head): safe as used
  (always 16 points per unit slice, grown only in length); would break with any change of points per slice or slice spacing, and even
  with small moves of their points. Ends and joins hear fewer neighbours, but schools include ends and joins.
- trees: the hyperbolic layout is the normalization (same surroundings at every depth); flat trees are the evidence that the sum fails.
- sphere: fixed spacing; the neighbour count within reach changes about 5% from radius 2 to 6 (a geodesic disc on a small sphere is smaller).
  Small, but the trained sphere also fails beyond radius 2; not tested here whether this is why.
- tentacle cells: per hop, two message slots (above, below), so no loudness problem; distance only through the segment-length input.
  The touch skin is the per-hop case the other thread is fixing (drum mode).

**Proposal (not done).** (1) Make the mean the rule: divide every link by the expected neighbour weight at the part's density (or the
sampled point density), as density.py's norm arm, in port.Strip, vol.Ribbon and wave2 for new schools. (2) School parts with varied density
and jitter (density_school.py), so a part is a rule over a field and not 16 tuned wires. (3) Old parts stay as they are: their schools never
change density, so nothing on the shelf breaks today. Next: if the owner wants it, move the shelf's relay to the norm rule and try the
seek and wave parts the same way; then a density-mixed board (dense head, sparse tail).
