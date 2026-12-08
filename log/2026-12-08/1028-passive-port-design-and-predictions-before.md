## 2026-12-08 10:28 — Passive port: design and predictions (before running)


Owner: the hand-written field port (LOG 2026-12-08 10:19) is "fair game for now", but asked to test a passive one anyway, "for the sake of investigating".

**Design (`ribbon/fieldport.py`, `PORT=passive`).**
- The port slice keeps its 16 fixed points at even angles (r 0.6). Its states are no longer set by reading the arrow and writing a clean pattern.
- Each port point **hears** the points behind it (dz < 0, within reach 1.6) through one fixed, untrained kernel: weight ∝ exp(−(d/0.5)²), normalized to sum 1 for each port point. It settles like every other point, leaky with ALPHA 0.5 and no tanh: h ← ½h + ½ Σ w·h.
- So a port point copies, smoothly, the activity of the part's points that lie near it in space. Nothing in it is trained or computed from the arrow. The meaning still comes from places: an arrow pattern in the slice behind gives a smoothed arrow pattern in the port.
- The kernel is the same for every port. Parts still hear the port through their own learned curves.
- Everything else is as in 10:05: both codes, both jobs, 3 seeds, 4,000 steps, 0–3 ports per training chain. The parts are retrained, because they must learn with this port in their chains. Names end in `_passive`.

**Predictions.**
- P1. At least 4 of 6 parts learn in each code. The passive port is harder to train through, because the next part hears a smeared copy one tick late, not a clean pattern.
- P2. Pairs: at least 80% of pairs of learned parts join (phase-free) in `dip`. The language is still set by geometry, so different seeds should still agree.
- P3. 96-segment bodies are clearly worse than with the hand-written port (17 of 20 phase-free in `dip`), because nothing restores the signal at a join. I expect a median phase-free share of ≤ 0.8 and amplitude loss at the tail.
- P4. Direct joins (no port) stay clearly worse than passive ports.
