## 2026-12-13 02:50 — Prediction for a wave relay school and two wants on a long cord


Follow-up to [the Pascal verdict](0235-pascal-phase-offsets-verified-as-reframed.md) (claude:ehv4m6). The coordinator relayed the owner's overnight request to keep the research lines going.

**Question.** On a 12-slice cord, the shared quadrature pair failed for 2 of 3 shelf relay seeds, though those seeds pass alone. Is that because the relays were schooled only on held steps? If so, a relay schooled on waves should carry the pair. If the failure is in the shape of a chain, it will not.

**School.** `library/wave_relay_school.py`, the same port and target as the cord relay (each slice repeats the slice before, one tick late). The signal is ⅓ cord lines and ⅔ two held wants on quadrature carriers (period 8 to 32 ticks, gain .3 to .55, sometimes over a slow line). Density-averaged links, density drawn from ½, ¾, 1, 2, 3× with jitter per batch, 0 to 3 field joins. 2,500 steps. Seeds 1 to 3 warm-start from relay_avg_s1..3 (the part each would replace). Seed 4 starts from scratch as a check that the warm start is not needed.

**Test.** `fly/rhythm_handoff/depth/relay_share.py`, unchanged, on fresh streams (its RNG seeds differ from the school's): 4 and 12 slices, periods 8/16/32, ½× to 3× × 3 placements. Bars as before (error < .15, leak < .08). The cord-line relay score (`density.relay`) checks that it still relays the steer line.

**Predictions.** At 12 slices and periods 16 to 32, the shared pair passes at least 30/36 per seed at 1× to 3×, against 0 to 11 for the shelf seeds. Period 8 improves but stays below the bar (8 ticks is 2 to 3 slices of lag per quarter period, and the error accumulates). ½× is weaker. Cord-line following at 12 slices stays at 12/12 at 1× to 3×. What would change my mind: if the wave relays pass alone but still fail shared, the long chain's saturation mixes the carriers whatever it is schooled on. The fix would then be lower gain, not a new school.
