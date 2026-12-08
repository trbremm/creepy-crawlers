## 2026-12-08 09:41 — Restoring port for the gait chain: diagnosis, design, predictions (before running)


Owner: "Start" (the restoring port offered in LOG 2026-12-08 07:20, option b). Also (via the project chat): no Game of Life from here on; this work does not use it.

**Diagnosis first (`/tmp` script, 4 random 96-segment boards of round-3 sandwich parts `_l1n24`, 32 sequences each).** At every 6th slice I fit the output to the designed wave and its quarter-shifted twin, giving an amplitude ratio and a phase error. Both go wrong, not only the amplitude:
- amplitude falls to 0.45–0.9 in places (it dips at some pieces and recovers at others, so it does not shrink steadily);
- phase falls behind steadily: about −10° after 24 slices, −25° to −68° after 120 slices (all 4 boards lag; none lead). At period 12–24 ticks, −45° is 1.5–3 ticks late.
- RMSE against the design passes 0.25 near slice 30 in all 4 boards.
So a port that only restores amplitude can fix part of the error but not all of it. The phase lag cannot be fixed by a local part, because the design asks for an exact lag of 1 tick per slice from a clock that the port never sees.

**Design.**
- New job `restore` in `ribbon/gait.py` (`PORTS=3`). The restorer is one trained slice, used as the 2-slice port. It is trained between frozen reference stretches: 2–6 reference slices, then the restorer (2 slices), then 2–4 reference slices. So it reads and writes the reference's code, like the sandwich parts.
- The input is damaged on purpose. The head clock's amplitude is random in 0.3–1.5 per sequence, with a second harmonic of random size (0–0.3) and phase added, plus the usual training noise. The loss is on the restorer and the slices after it, against the clean, full-amplitude wave (1 tick per slice). It is not on the damaged slices before it.
- 3 seeds, 4,000 steps, `TAG=_l1n24`.
- Boards: the same random boards of sandwich parts as round 3 (20 per length, 24 and 96 segments). They are joined through the reference port (as before) or through the restorer.
- A second score is added: "followed up to phase". Each segment may shift its output in time by any whole or fractional number of ticks (best fit), and is then held to RMSE < 0.25. This measures whether the wave is still there with the right shape, which is what a gait needs, apart from the exact timing.

**Predictions.**
- R1. At least 2 of 3 restorers learn. On their own (reference → restorer → reference), they bring input amplitudes 0.3–1.5 to an output amplitude of 0.85–1.15.
- R2. At 96 segments through restorers, the median amplitude at the tail is ≥ 0.85, against about 0.7 through the reference port.
- R3. With the strict score, restorers help only a little (median share at 96 ≤ 0.5), because the phase lag is not restored.
- R4. With the phase-free score, restorers clearly help: median share at 96 ≥ 0.8 through restorers, against ≤ 0.6 through the reference port.
