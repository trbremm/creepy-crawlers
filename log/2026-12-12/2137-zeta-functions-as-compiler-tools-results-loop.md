## 2026-12-12 21:37 — Zeta functions as compiler tools: results (loop zeta of the dial ring, zeta of the shelf)


Results for the predictions in LOG 2026-12-12 21:28. Nothing trained.

```sh
OMP_NUM_THREADS=1 PARTS=twoway_s1 SEEDS=0-11 SEEDS_HI=0-3 TAG=_twoway_s1 python zeta/loopzeta.py   # and _s2, _s3 (about 2 min each, 1 thread)
python zeta/loopzeta_summary.py
python zeta/shelfzeta.py
```

### Test 2: loop zeta of the choice-dial ring (72 rings)

Rings: 3 parts (twoway_s1-3) x cloud seeds 0-11 at ½x and 0-3 at 1x/2x/3x = 72. The energy-kit set (seeds 0-5 ½x, 0-1 others; 36 rings,
measured on 12-09 before this hypothesis) and a fresh set (seeds 6-11 ½x, 2-3 others; 36 rings). The walk outcome reproduced the kit's
numbers exactly on the old seeds (e.g. twoway_s1 ½x seeds 0-3: alive 0, .06, .09, .13). Full table: `zeta/results/loopzeta_summary.json`.

Spearman with heads alive (old set / fresh set):

| measure | all densities (n=36/36) | ½x only (n=18/18) |
|---|---:|---:|
| rho(J) median (baseline) | +.23 / +.21 | -.27 / -.46 |
| rho(J) max over head places (baseline) | -.22 / +.01 | -.64 / -.58 |
| points in the thinnest slice (baseline) | +.73 / +.74 | constant (8) |
| links (baseline) | +.77 / +.77 | +.44 / +.37 |
| slice tilt max (the "lopsided cloud" reading) | -.62 / -.72 | **+.65 / -.13** |
| Z1 dynamical zeta log zeta(1), median | +.74 / +.74 | **+.61 / +.59** |
| Z1 per point | +.14 / +.15 | +.61 / +.59 |
| Z2 Ihara rho(B), median | +.46 / +.49 | -.07 / -.32 |
| Z3 winding drop rho(0) - rho(pi), min | -.10 / -.30 | +.59 / +.38 |

Against the predictions:
- P2a (Z1 adds nothing over rho): mostly right. Across densities Z1 is a point count in disguise (per point: +.14). Within ½x it ranks
  survival as well as the worst-place rho on both sets (+.61/+.59 vs -.64/-.58) and the two overlap (Spearman -.73 between them).
  Rank regression over all 36 ½x rings: R² .28 with rho_max, .35 with Z1, .37 with both; with the part as a factor .34 / .39 / .40.
  So Z1 adds a little, not much.
- P2b (Ihara separates densities better than rho): FAILED. Non-backtracking loops carry no extra signal here (½x -.07 / -.32).
- P2c (winding zeta best within ½x): FAILED on the fresh set (+.59 -> +.38), and the winding drop is tiny (rho changes by .005 when the
  character flips), because the leading loops of one step are local; going round the ring takes 12 steps.
- P2d (no zeta beats the cloud counts across densities): right.
- Side result, unplanned: the slice tilt that the 12-09 study read as the cause (lopsided ½x clouds) did not replicate: +.65 on the old
  ½x rings, -.13 on the fresh ones. The "lopsided cloud" reading of the dial's ½x deaths rests on 18 rings and is not supported by 18 more.
  (Noted on the dial debt item.)
- Where Z1's signal comes from (36 ½x rings): splitting -log|1-lambda| by eigenvalue, the part from eigenvalues with real part < .5 has
  Spearman +.58 with survival; the part from the slow modes (real part >= .5) -.19. The leading eigenvalue's angle: -.30. So the
  information is in the bulk of fast modes, not in the leading pole, which is why the leading pole (rho) and Z1 are different numbers.
  Rings whose fast modes sit far from 1 (oscillating, sign-flipping modes) lose heads.

Verdict: the zeta of the wiring is not a stability tool for the compiler yet. The one zeta number that carries signal is the plainest one
(the dynamical zeta at z = 1, a log-determinant of I - J), it explains about a third of the rank variance of head survival among ½x rings,
and most of that is shared with the worst-place spectral radius. A lead, not a tool. Submitted to the pool.

### Test 1: zeta of the shelf

`zeta/results/shelfzeta.json`. Primes: 27 ready jobs (cheapest ready part per job, cost = learned numbers). Costs are nearly all the
same: 14 of 27 jobs cost 73 (the 16-point slice), 3 cost 31, 1 costs 19, the rest 106-1072. Only the three habituation jobs are declared
as built on another part (`base`), and they are fine-tunes of the startle part, not composites of two parts.
- P1a: the Euler product equals brute-force enumeration (code check): yes.
- P1b: the saddle-point estimate from the zeta is within 11% of the exact number of boards (multisets of parts) at every budget tested
  (100, 155, 250, 500, 1000, 2000 learned numbers: ratios 1.11, .97, .94, .99, 1.01, 1.01). The leading polynomial asymptote is useless
  at these budgets (off by 10^-8 to 10^-30). The saddle point gives a growth rate: at the fruit fly's budget (155) the number of
  possible boards grows by 3.9% per extra learned number (doubles every 18); at 1000 it doubles every 49.
- P1c: right. Exact counting by the same product takes milliseconds, so the zeta adds no information a compiler needs. It also cannot see
  composites in disguise: the three habituation jobs and gate_flee / gate_rest count as separate primes. Holes: 113 budgets below 179
  cannot be built exactly; every budget from 179 up can. Nothing a designer would use.
- What it misses: a board is a wiring, not a bag of parts; counting multisets undercounts by every way of wiring them.

Next: none planned on this line unless the pool's verifier finds Z1 holds on another loop board (a relay ring, the ring bit, the chooser).
The cheap check a verifier can run: compute Z1 and rho_max on a different family of rings with a known survival outcome.
