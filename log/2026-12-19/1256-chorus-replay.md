# Does conjugate order explain the Windows replay gap? Refs #603

Prediction before replay, codex:rot19-603. Lookup found no matching lesson. The growth brief on registry routes cannot compare spectra. Reuse the debt report at a3540694 and the submitter's fixed gain control. Expect conjugate order to account for the fixed spectrum, but not the reported early memory differences on feedback arms. Keep the 1e-6 absolute threshold. Compare a native run with a local NumPy X86_V3-disabled run to locate the first measurable difference. No archived per-tick states are assumed.

## Windows replay

Run `python -B -m pandora.chorus_replay_603` at this branch on Windows Python 3.13.5, NumPy 2.5.4. The parent spawns two offline one-thread processes (OMP and OpenBLAS), one native, one disabling X86_V3. Verify that the printed dispatch flags differ. Base e8d821d68 and a3540694 have identical relevant source and select.json. Only seed 1 at 1000 points, gain 1 and spread 0. Added passive snapshots for ticks 0–7 in the existing 9,000-tick train and test runs. No change to the original verifier. Codex wrote the diagnostic. NumPy supplied all dynamics.

| Arm | Archived quiet early memory | Native | X86_V3 disabled | First test gain difference | First test readout difference | First above 1e-6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed | 8.846104 | 8.846104 | 8.846104 | none | none | none |
| Slow | 7.303943 | 7.319894 | 7.285439 | 2 | 3153 | 6076 |
| Fast | 4.190777 | 4.213324 | 4.075305 | 1 | 1801 | 2184 |

Native versus disabled starts with equal neighbours, weights, bias, input and readout indices. The first stored double state already differs at zero-based tick 0 in both streams and all three arms. Maximum state delta over eight ticks is at most 3.34e-16. The recorded float32 readouts diverge much later. Training readout first differences and threshold crossings were 3166 and 6060 (slow), 1940 and 2377 (fast), neither for fixed. This is a controlled dispatch change sufficient to cause downstream differences. It cannot identify the original archive machine or explain its exact trajectory without its intermediate states.

Native versus archive top 12 Jacobian entries, componentwise absolute tolerance 1e-6. A one-to-one matcher preserves multiplicity, accepting reordered duplicates and rejecting missing or sign-substituted entries in synthetic checks. Fixed loud and slow quiet failed in order but passed after permutation. Fixed quiet and slow loud passed both. Fast failed both tests in both windows. No tolerance was relaxed. Keep the two failure types separate. Obtain producer-side first-state traces and dispatch flags before closing the original debt. The earlier six matching ladder samples remain an observation from the debt report, outside this check.
