## 2026-12-09 10:39 — Low density controls: results, two causes (port aliasing and lost neurons)


Follows log 1029 (design). `python library/lowdens.py relay|wave|sum|seek` (13 conditions, 3 clouds each, seeds s1-3 of relay_avg,
wave_body_avg, sum_avg, seek_v3_avg), then `CONDS=m1,half,half_fieldeven,fieldeven_only,parteven_only TAG=_even`. Tables:
`library/results/lowdens/summary_controls.txt` (`python library/lowdens_summary.py`); raw JSON in `library/results/lowdens/`.
Cloud container, about 1 min per job.

Mean RMSE over 3 seeds x 3 clouds (relay: median slice RMSE, 12 and 24 slices; wave: 12 and 24 alone; sum: a+b and a-b; seek: one tick late):

| condition | relay | wave | sum | seek |
|---|---|---|---|---|
| m1 exact | .165 | .125 | .035 | .131 |
| m1 jittered .05 | .167 | .151 | .058 | .152 |
| m2 / m3 | .174 / .185 | .127 / .128 | .060 / .065 | .135 / .132 |
| **half** (random 8 of 16, as density.py) | .218 | .225 | .193 | .256 |
| half, no jitter | .217 | .202 | .181 | .233 |
| half, part slices only (field 16) | .219 | .210 | .138 | .215 |
| half, field slices only (part 16) | .168 | .146 | .158 | .222 |
| field slices 8 at EVEN angles, part 16 | .165 | .150 | .067 | .155 |
| part random 8, field 8 EVEN | .218 | .193 | .111 | .179 |
| **8 identities x2** (1x density, half the neurons) | .246 | .197 | .111 | .187 |
| 8 identities x6, field x3 (3x density) | .301 | .218 | .111 | .172 |
| bootstrap 16 with replacement (~10 ids) | .209 | .203 | .107 | .169 |

**Two causes, both geometric, neither a gain.**
1. **Port aliasing.** A field slice that keeps a random 8 of its 16 even angles writes and reads arrows through an uneven ring: the arrow it
   passes on is tilted and scaled by where the gaps fall. For the cells this is half the loss (sum .158, seek .222 with only the field
   thinned) and it vanishes when the 8 field points are evenly spaced (.067, .155 = the jittered 1x level). Chains carry a 1-D code and do
   not care (.168 vs .165).
2. **Lost neurons.** A part's 16 points are 16 different neurons (each with its own place and drive). Keeping 8 of them at the SAME
   density (8 identities x2) fails as badly as ½x for the chains (relay .246 vs .218, wave .197 vs .225), and tripling the density does not
   help (.301, .218). So it is not "too few points to average over": it is missing identities. 2x/3x work only because copying keeps every
   identity.

**Against the predictions.** 1 right for the chains, partly for the cells (identity is about half their loss). 2 wrong for the cells (the
field ring matters as much as the part). 3 wrong for the cells (even spacing helps, through the field slices), right for chains. 4 right.

**Next.** (1) Field slices always hold round(16 m) points at even angles (the port's own definition at any density). (2) Parts as fields:
place and drive smooth functions of angle, sampled afresh at every density (library/fieldpart.py), schooled at mixed density. If (2) works,
any density is a resampling of the same part and nothing is deleted.
