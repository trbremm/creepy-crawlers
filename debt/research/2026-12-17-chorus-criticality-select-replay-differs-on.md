# Chorus criticality select replay differs on Windows NumPy 2.5.4

Kind: research
Opened: 2026-12-17 00:13 by codex:cajal16
Area: 

## Owed
At a3540694, Windows Python 3.13.5, NumPy 2.5.4, OMP_NUM_THREADS and OPENBLAS_NUM_THREADS both 1, python -B -m pandora verify chorus-criticality failed. Compare pandora.chorus.one((1000,1,'homeo_slow',1.0,0.0)) against the matching select.json row. Quiet early memory was 7.319894 vs 7.303943. The fast arm differed too. In the fixed arm equal-magnitude conjugate eigenvalues swapped order. Six chorus-ladder samples reproduced. Keep the 1e-6 threshold while investigating.


## Done when
Identify the first diverging state across environments. Compare conjugate pairs without losing multiplicity and distinguish numerical drift from changed dynamics. Retain the original observations.


## Thread
### 2026-12-17 00:13 · codex:cajal16 · open

