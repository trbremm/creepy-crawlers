## 2026-12-13 12:03 — Shelf-wide settle ladder: predictors frozen before results

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L20 Check the information limit before tuning: the first hard end of the tap ladder was past it, and velocity noise above ~0.02 m/s blocks the settle rule. **Do:** show an oracle can do the task at th
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 11:02 chose "Both, measured before results". Tool `library/settle_survey.py` (see its docstring). Predictors measured on each part at 1x (no jitter) on its own test inputs, BEFORE any ladder result (`library/results/settle_survey/predict_frozen_1110.json`):

| part | kind | L (linearity, 1 = straight tanh) | saturated share | BW (state not carried by harmonics 0-3) |
|---|---|---|---|---|
| relay_avg_s3 | 16-pt avg | .725 | .001 | .0005 |
| frelay_L1H3_s1 | field | .361 | .424 | .051 |
| frelay_L1H3_s3 | field | .448 | .319 | .022 |
| wave_body_avg_s2 | 16-pt avg | .758 | .010 | .005 |
| wave_invert_field_s3 | field | .486 | .242 | .005 |
| seek_v3_s1 | 16-pt summed | .228 | .679 | .194 |
| seek_v3_field_s1 | field | .801 | .069 | .036 |
| nangle_avg3x_s2 | 16-pt avg | .213 | .679 | .329 |
| nangle_field_s1 | field | .276 | .574 | .170 |
| angle_s2 | 16-pt summed | .239 | .618 | .265 |
| angle_field_s1 | field | .413 | .353 | .170 |
| leg_field_half2_s3 | field | .612 | .122 | .183 |
| leg_s3 | 16-pt summed | .221 | .665 | .714 |
| antenna_v3_avg_s1 | 16-pt avg | .572 | .292 | .105 |

Ladder (each part's own test, ½x, 3 clouds with jitter 0.05; settle 60 steps on random slow field inputs, target the same slots at 1x): none, rowsum (0 numbers), global (1), point (N), link (N^2). Score = each part's main metric (relay followed j4_24, wave ports_every6_24, seek/antenna rmse, angle gain_rmse, nangle cos_rmse, leg walk_ratio in the millipede). Rescue = (rung - none) / (exact 1x - none); "settle rank" = the first rung with rescue >= 0.5 (or none needed if ½x is within 10% of 1x).

**Predictions written now.**
- Domain adviser (fineness): ½x loss rises with BW; parts with BW above ~0.3 (leg_s3, nangle_avg3x) are not rescued by any rung (information beyond what 8 points carry); per-point settle rescues the middle band (BW .1-.3).
- Project adviser (settle rank): the useful label is the rung; L predicts the rung (high L -> low rank, a gain fix suffices); summed 16-point parts (seek_v3, angle_s2, leg_s3) need rank N or fail.
- Mine: BW predicts the ½x loss better than L (Spearman |rho| BW > L); L does not predict the rung; rowsum and global rescue nothing anywhere (as in the leg); point >= 0.5 rescue on most parts that lose.
- Caveat known before results: the leg's millipede test barely shows its ½x loss (log 1057), so its row may read as "holds".

## Results (14 parts, one checkpoint each, ½x, 3 clouds per rung; `library/results/settle_survey/`, `analysis.txt`, `analyse.py`)

| part | L | BW | ½x loss | rescue: rowsum / global / point / link | settle rank |
|---|---|---|---|---|---|
| relay_avg_s3 | .72 | .001 | .65 | .53 / .68 / .60 / .70 | 0 (rowsum) |
| frelay_L1H3_s1 | .36 | .051 | .06 | (holds) | holds |
| frelay_L1H3_s3 | .45 | .022 | .26 | .68 / .26 / 1.0 / 1.0 | 0 (rowsum) |
| wave_body_avg_s2 | .76 | .005 | .33 | -.04 / -.29 / .88 / 1.0 | N (point) |
| wave_invert_field_s3 | .49 | .005 | .00 | (holds) | holds |
| seek_v3_s1 | .23 | .194 | .66 | -.07 / .04 / .11 / .12 | none works |
| seek_v3_field_s1 | .80 | .036 | .40 | -.60 / .08 / .66 / .97 | N (point) |
| nangle_avg3x_s2 | .21 | .329 | .74 | .39 / -.18 / .41 / .77 | links |
| nangle_field_s1 | .28 | .170 | .25 | -1.3 / .13 / -.25 / 1.0 | links |
| angle_s2 | .24 | .265 | .89 | -.04 / .13 / .42 / .65 | links |
| angle_field_s1 | .41 | .170 | .18 | .29 / -1.3 / -.23 / 1.2 | links |
| leg_field_half2_s3 | .61 | .183 | .39 | -.63 / -.46 / .24 / .65 | links |
| leg_s3 | .22 | .714 | .99 | 0 / 0 / 0 / 0 | none works |
| antenna_v3_avg_s1 | .57 | .105 | .37 | -.23 / -.16 / .15 / .68 | links |

Loss = (1x - ½x) / 1x for scores, (½x - 1x) / ½x for errors. Rescue = share of the gap closed; settle rank = first rung closing >= half.

**Against the frozen predictions.**
- Who loses at ½x: fineness predicts it better than linearity (Spearman over 14 parts: loss vs BW +0.58, loss vs L -0.35). Mine: right.
- Domain ("BW above ~0.3 is beyond any settle"): half right. leg_s3 (BW .71) is rescued by nothing; nangle_avg3x (BW .33) is rescued by per-link settling (.77). seek_v3_s1 (BW .19) is not rescued either, so the floor is not BW alone; both unrescued parts are summed 16-point parts schooled at 1x only.
- Project ("L predicts the rung"): among the 12 losing parts, per-point rescue correlates with L +0.53 and with BW -0.55, about equally. Neither alone sorts the rungs.
- Mine ("rowsum and global never rescue"): wrong for the relays (relay_avg_s3 global .68, frelay_s3 rowsum .68). Chains that only carry a wave lose a total or a gain that one number puts back; cells (seek, angle, nangle, antenna, leg) need one factor per link.
- The leg here (task-free settle on random slow inputs, millipede walk) is rescued per point only .24, while per-point settling on recorded leg movements gave 9.6 / 10.2 food in the bug (log 1126). What the sample replays while it settles matters.

**What it says.** Two axes, not linear vs nonlinear: *fineness* (how much of a part's state needs more than 8 points; predicts the ½x loss) and *settle rank* (how many free numbers the sample needs to answer like its 1x self: 0-1 for wave-carrying chains, one per point for some, one per link for cells, none for summed 16-point parts that never learned a field). Linearity adds little beyond them. One checkpoint per part, 3 clouds per rung.

**Owed.** Controls the project adviser asked for: per-link settle fitted to shuffled targets, and a read-out-only fit with the same number of free values (settling vs extra capacity); a second checkpoint per part; the leg settled on recorded inputs in this harness.

## Controls (owed above), same parts, ½x, 3 clouds (`*_controls.json`)

- **Shuffled targets** (per-link factors fitted to the 1x strip's answers to *other* inputs): every part collapses (relays and wave 0 followed, cells rmse .41-.64, leg walk .03). So the per-link rescue is not spare capacity: what the sample settles towards matters.
- **Read-out only** (one gain per point on how the slice's arrow is read, links untouched; same freedom as "point"): rescues about as much as settling the links on most parts. frelay_s3 1.00 (none .74), relay_avg_s3 .72 (none .35, point .74), nangle_field .063 (none .077, link .057), nangle_avg3x .103 (none .161, point .112), leg_field_half2_s3 walk .78 (none .56, point .64, link .79); not wave_body_avg (.68 vs point .96), angle_field (.101 vs .105), seek_v3_field (.245 vs point .195); nothing for leg_s3.
- **In the bug** (`bug_density.py LEGARM=settle-readout`, recorded leg inputs, worlds 500000+, 10 each): read-out-only settling of the ½x leg eats **9.2 / 9.6** (none 5.3 / 5.9, per-point link gains 9.6 / 10.2, 1x 11.6 / 11.0).

**What this adds.** For the leg and most cells, the thinned part still *computes* what it computed at 1x; what it lost is how its answer is *read* from 8 points (the arrow read from a sparse ring of a fine pattern picks up the pattern's higher harmonics). This is the domain adviser's harmonic-1 projection explanation, and the split it asked for ("does the rescue live in the read-out?") answers yes for the leg. In the project's terms (AGENTS.md, "did we lose the value, the index, or the ability to read it?"): below 1x the value survives and the ability to read it is lost. Wave chains are the exception: there the links themselves must settle.
