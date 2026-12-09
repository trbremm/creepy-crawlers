## 2026-12-09 08:23 — Calibration without retraining: part results (geometric calibrations fail, probe works on the adder)


Design and predictions: log/2026-12-09 07:59. Code: `library/calib.py` (`CalibStrip`, `probe`). Raw: `library/results/calib/{relay,wave,sum}.json`
(geometric modes), `*_oracle.json` (gain sweep), `*_probe.json` (probe). Every row: one part × density × cloud; 3 seeds (s1-s3 of
`relay_avg`, `wave_body_avg`, `sum_avg`) × 3 clouds per density (2 for the oracle), jitter .05 off 1x, the same clouds for every mode.
Commands: `python library/calib.py relay|wave|sum`; `MS=0.5,2,3 DRAWS=2 TAG=_oracle MODES=avg,avg+g0.8,... python library/calib.py <job>`;
`MS=0.5,0.75,2,3 TAG=_probe MODES=avg,probe,probeg python library/calib.py <job>` (~2-6 min each, 1 thread).

**Bug found and fixed on the way:** the reference (exact 1x) cache was keyed by object id; ids are reused after garbage collection, so
some rows used another part's reference (seen as 1x rows that differed from `avg`, which is impossible). Keyed by content now; first
results moved to `results/calib/bug_idcache/`, everything below is the rerun.

**1. Geometric calibrations (deg, ring, spec): all worse than plain averaging, at every density ≠ 1, 3/3 jobs.** Means over 3 seeds × 3 clouds:

| | ½x avg | ½x deg | ½x ring | ½x spec | 3x avg | 3x deg | 3x spec |
|---|---|---|---|---|---|---|---|
| relay, followed chain 12 / 24 | .69 / .43 | .50 / .29 | .49 / .32 | .51 / .33 | .95 / .68 | .81 / .66 | .69 / .67 |
| body wave, followed 12 / 24 | .66 / .46 | .53 / .32 | .56 / .42 | .64 / .40 | 1.00 / 1.00 | 1.00 / .86 | .96 / .88 |
| adder RMSE sum / diff | .159 / .155 | .172 / .161 | .213 / .200 | .178 / .180 | .057 / .054 | .069 / .067 | .080 / .077 |

Combined modes are worse still (½x relay deg+ring .27 / .16). All modes equal `avg` at exact 1x (prediction 1 holds; check passed after the fix).
Predictions 2-4 wrong. **Why (my reading):** the parts were schooled at mixed density with links / m. The school already fitted the rule to
the clouds that global averaging makes, including their scatter. "Correcting" each cloud back toward the exact 1x geometry moves the part
away from what it learned. The spectral gain even goes the wrong way for the adder (g .92-.97 at 2x-3x where the part needs more gain).

**2. Oracle sweep (one scalar on all links `g`, or on the read-out `o`, chosen with hindsight):**
- Chains (relay, body wave) sit at a sharp optimum: ±10% on the links costs 20-60 points of "followed" at every density. Read-out ±7%
  costs less. Only ½x relay with joins every 4 gains (.45 -> .68 at g .9; -> .65 at o .85).
- **½x is not a gain problem**: no scalar brings it near 1x for any part. 8 points per ring lose information that no scale puts back.
- **The adder is under-gained at 2x-3x**: g 1.1-1.2 or o 1.07-1.15 take RMSE .054-.057 -> .041-.046 (1x: .034).

**3. Probe calibration (`probe` = read-out scalar, `probeg` = link scalar; set by matching the part's own exact-1x arrows on random held
inputs; no teacher, no task, ~0.1-1 s per strip):**

| | ½x | ¾x | 2x | 3x |
|---|---|---|---|---|
| adder RMSE sum, avg -> probe | .159 -> .152 | .128 -> .125 | .054 -> .042 | .057 -> .042 |
| adder RMSE diff | .155 -> .150 | .103 -> .099 | .061 -> .044 | .054 -> .038 |
| relay followed 24, avg -> probe / probeg | .43 -> .38 / .39 | .60 -> .61 / .69 | .75 -> .82 / .82 | .68 -> .83 / .73 |
| body wave followed 24, avg -> probe / probeg | .46 -> .44 / .47 | .59 -> .60 / .75 | .98 -> .98 / .99 | 1.00 -> 1.00 / 1.00 |
| body wave ports every 6 | .51 -> .43 / .40 | .70 -> .77 / .84 | .89 -> .75 / .81 | .88 -> .61 / .83 |

- Adder: better in 3/3 seeds at 2x and 3x (s1 3x .055 -> .036, s2 .052 -> .038, s3 .064 -> .052 sum). s3 now under the .06 bar at 3x
  (mean .052 / .052; worst cloud .059); at 2x its difference is .063 (was .077). Small gains at ½x-¾x.
- Relay: seed-dependent. s2/s3 at 3x: followed 24 .56 -> .89 and .99 -> 1.00; s1 small; **s2 at ½x-¾x worse** (.57 -> .46, .90 -> .67).
- Body wave: `probeg` helps at ¾x, the read-out probe hurts the ports test at 2x-3x. The held-arrow probe is the wrong probe for a wave chain
  (it runs on a sine clock); not adopted for waves.

**So far:** calibration without retraining works where the part is a gain-shaped instrument (the adder: its arrow comes out ~10% short at
2x-3x) and where the probe matches how the part is used. It does not rescue ½x. Next: the same in creatures (fruit fly: calibrated adders,
and the bearing eye scaled to its unit-arrow spec; grasshopper: its relay delay line + adder + range cell).
