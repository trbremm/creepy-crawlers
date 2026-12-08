## 2026-12-08 10:43 — Passive port results: a port that only hears is no better than no port; the hand-written read-and-write does the work


Follows the design in LOG 2026-12-08 10:28. Run: `PORT=passive CODE=dip|rot JOB=body|invert SEED=1..3 python ribbon/fieldport.py`, then `PORT=passive CODE=dip|rot python ribbon/fieldport.py boards`. Settings as in 10:05, 1 run per seed. Files end in `_passive` (`ribbon/results/`, `ribbon/results/logs/`, `ribbon/runs/`).

**Parts.** 5 of 6 learn in each code. Invert seed 1 is stuck again, in all 4 settings now. With a passive port every 6 slices at 96 slices (strict / phase-free):
- dip: 0.19 / 0.20, 0.44 / 0.69, 0.38 / 0.38, 0.28 / 0.51, 0.90 / 0.97;
- rot: 0.14–1.00 / 0.33–1.00.

With the hand-written port, dip had 4 of 5 parts at ≥ 0.94.

**Joins (learned parts only; the "direct" rows are this run's parts joined with no port).**

| | pairs pf / strict (of 20) | 24 seg: strict all / pf all / pf median | 96: pf median | 96: tail amp |
|---|---|---|---|---|
| dip, passive port | 14 / 9 | 1 / 5 / 0.81 | 0.15 | 0.18 |
| dip, direct | 13 / 12 | 6 / 8 / 0.62 | 0.16 | 0.10 |
| rot, passive port | 16 / 11 | 5 / 10 / 0.96 | 0.21 | 0.18 |
| rot, direct | 12 / 8 | 5 / 8 / 0.83 | 0.15 | 0.17 |
| *dip, hand-written field port (10:19)* | *20 / 20* | *20 / 20 / 1.00* | *1.00* | *0.96* |

**Predictions (10:28).**
- P1 held: 5 of 6 in each code.
- P2 **failed**: 14 of 20 dip pairs (70%, the bar was 80%). rot reaches 16 of 20.
- P3 held: much worse than the hand-written port; 96-segment bodies are gone (tail amplitude 0.18).
- P4 **failed**: a passive port is about as good as no port at all.

**Reading.**
1. **The gain in 10:19 comes from the active port, not from the geometric language alone.** The parts still output an arrow defined by places. But when the port only hears, through a fixed smooth kernel, the next part receives a smeared, weakened copy, and errors add up as with direct joins.
2. The hand-written port does two things that a passive one cannot:
   - it **insulates**: only the arrow crosses, and the next part cannot hear the rest of the slice;
   - it **restores**: the arrow is rewritten as a clean, full pattern.
   These are the same two needs found on 12-07 and this morning: insulation, and restoring the level.
3. The owner's call stands: the hand-written port is the standard for now. A trained or physical port would have to do both jobs, for example a gain stage with a nonlinearity. That is a possible later study, not needed now.
