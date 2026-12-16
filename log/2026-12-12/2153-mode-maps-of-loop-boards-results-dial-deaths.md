## 2026-12-12 21:53 — Mode maps of loop boards: results (dial deaths, relay travel, how perpendicular the modes are)


Results for LOG 2026-12-12 21:47. Nothing trained. Also the coordinator's 21:48 addition from the owner's "randomly flying rods" video
(in many dimensions random directions are nearly perpendicular): how perpendicular a board's modes are.

```sh
OMP_NUM_THREADS=1 JOB=dial   python zeta/modemap.py   # M1, zeta/results/modemap_dial.json
OMP_NUM_THREADS=1 JOB=relayx python zeta/modemap.py   # M2 on the carried arrow x, zeta/results/modemap_relayx.json
OMP_NUM_THREADS=1 JOB=perp   python zeta/modemap.py   # mode perpendicularity, added to modemap_dial.json
OMP_NUM_THREADS=1 JOB=maps   python zeta/modemap.py   # docs/zeta/modes.json (eigenvalues for the page)
```

### M1. Dial ½× deaths (Spearman with heads alive; kit 18 rings / fresh 18 rings)

| feature | kit | fresh |
|---|---:|---:|
| F1 holding modes (\|lambda\| > .8, angle < .3) | -.05 | -.56 |
| F2 flicker mass (real part < 0) | -.58 | -.35 |
| F3 transient amplification max ‖J^t‖ | -.34 | -.34 |
| F4 drift from the part's 1× map | -.15 | +.05 |
| mode perpendicularity (median \|cos\| between eigenvectors) | +.29 | +.08 |
| eigenvector condition number | +.22 | -.16 |
| rho_max (baseline) | -.64 | -.58 |
| zeta at 1 (LOG 21:37) | +.61 | +.59 |

Prediction (F2 <= -.5 on fresh and beating rho_max): FAILED (-.35). No mode feature beats rho_max or zeta-at-1 on the fresh rings;
F1 flips between sets. The mode map adds nothing as a predictor of ½× head death. The cause stays open.

### M2. Relay chains: a travelling pulse is not a mode
First run (JOB=relay) measured the full arrow angle; the relay parts carry only arrow x ("dip code", port in relay_avg_*.json), so that
run is void and kept only as a file. Redone on x (JOB=relayx): 45 open strips (relay_avg_s1-3, 16 slices, ½× seeds 0-5, 1×-3× seeds 0-2;
1× clouds are identical across seeds, so 1× counts once per part), pulses x = ±.4, ±.8 into slice 0.
- (a) Spearman with |gain| at slice 15: rho +.68, zeta-at-1
  per point -.17, linear transfer |T00| +.10, transient amplification +.48. The rho result is the part, not the ring: within parts it is
  -.36 (s1), +.40 (s2), +.59 (s3), and relay_avg_s3's quiet state has rho 1.05-1.29 (a linearly unstable rest state) while it relays
  best. Prediction (a) failed for rho, for a part-level reason.
- (b) |T00| >= .7: FAILED (+.10). (c) the linear sign is right in 67% of rings. The quiet-state linearization does not describe a
  travelling pulse. A front is a nonlinear object (it saturates and rebuilds every slice), and a pure shift has every eigenvalue at 0:
  travel lives in how the modes lean on each other, not where they sit.
- Unplanned: the sign of x survives 16 slices in 15/15 relay_avg_s3 strips, 5/15 relay_avg_s2 and 2/15 relay_avg_s1 (pulses set
  directly in slice 0, no field slice in front, which differs from how the shelf tests the relay; treat as a probe, not a datasheet line).

### Perpendicular rods
- Dial rings (loops): modes are almost perfectly perpendicular, median |cos| between eigenvectors .024 at ½×, .003-.005 at 1×-3×,
  condition number ~350-950. More points = more dimensions = more perpendicular, as in the owner's video.
- Relay chains (travel): median |cos| .05-.22 but condition numbers 1e8-1e10: most modes are perpendicular and a few are nearly the same
  direction. That near-parallel bundle IS the travelling pulse (non-normality). A chain needs leaning modes; a ring that holds a pattern
  has perpendicular ones.
- Perpendicularity does not predict dial survival within ½× (+.29 / +.08). Across densities it does (-.66), but that is density again.

Verdict: the mode map is a good picture and a poor predictor here. Nothing new for the pool: no feature held on fresh rings. What the picture
does show plainly: loops hold patterns in perpendicular modes, chains move them through leaning modes, and neither the spectral radius nor
the zeta sees the leaning. A measure of leaning that works on nonlinear fronts (not the quiet-state linearization) is the open question;
the obvious next tool is the Jacobian along the moving front (a Lyapunov-style product over the actual trajectory), not a zeta.
Ring harmonics as separate channels: not tested; the perpendicularity of ring modes says there is room for them.
