## 2026-12-12 22:55 — Choice dial at half density: even half ring and field relay dial


Thread "Analyze energy balance in assembled creatures" (owner 12-12 21:51 "Energy: yes"). Settles the tests owed in
debt/research/2026-12-12-dial-heads-die-at-half-density.md. Follows LOG 2026-12-09 22:01 (that entry's "lopsided cloud" reading did not
replicate on fresh rings: zeta line, LOG 2026-12-12 21:37, tilt vs survival Spearman -.13).

Code: energy/dial.py renamed energy/dial_energy.py (it shadowed decide/dial.py as module `dial`); energy/dial_geo.py (new): MODE=shelf |
even (½x keeps every other point by angle, an even half ring, instead of a random 8 of 16) | field (dial from the field relay frelay_L1H3_s*,
backward strip = same field part with G negated). Nothing trained.
Run: MODE=... PART/FPART=... MS=0.5,1 SEEDS=0-11 python energy/dial_geo.py (12 clouds per part; 1x of the shelf/even part has no jitter,
so its 12 rings are one ring). Results energy/results/dial_geo_*.json. Walk = 32 dials x 1000 random +-1 ticks; bench = decide bench, 32 dials.

Predictions (written before the run in the debt item): if the cause is the lopsided cloud, the even half ring and the field dial both keep
½x heads alive in the walk.

| dial | ½x walk alive | ½x bench alive (rings fully alive /12) | 1x walk / bench |
|---|---|---|---|
| shelf twoway_s1 / s2 / s3 | .05 / .24 / .11 | .78 (4) / .77 (2) / .83 (4) | 1.00 / 1.00 |
| even half twoway_s1 / s2 / s3 | .10 / .43 / .39 | .72 (0) / .97 (9) / .98 (8) | 1.00 / 1.00 |
| field frelay s2 / s4 | .29 / .54 | .99 (9) / .98 (8) | .62-.64 / .98-1.00 |
| field frelay s1 / s3 | 0 / 0 | 0 / 0 | 0 / 0 |

Reading:
- Even angles help 2 of 3 parts (s2, s3: bench .77 -> .97, .83 -> .98; walk doubles or more) and not s1 (.78 -> .72). So evenness is part
  of the cause, not all of it: an even half ring still loses half the part's distinct points (the density-fields thread's second cause).
- Field relay dials are density-flat (s2, s4: ½x = 1x within .02 on the bench) but weaker under reversals at every density (walk .3-.6 vs
  the shelf two-way's 1.0 at 1x), and 2 of 4 field relays cannot run backward at all (G negation only reverses a relay that was schooled
  both ways, as twoway_s* were). Prediction "both keep heads alive in the walk": FAILED; no ½x dial here survives the random walk.
- Next step this points to (not taken here; decision line): a field two-way school (field_school JOB=relay with the twoway lesson),
  expected to give a density-flat dial with the two-way part's reversal strength.
