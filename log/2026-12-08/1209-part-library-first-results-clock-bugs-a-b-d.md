## 2026-12-08 12:09 — Part library: first results (clock, bugs A, B, D; port lag; leg turning bar)


Follows the design in LOG 10:34. Roland, CPU, one thread per process. Code: `library/` (port.py, lib.py, compose.py, school.py, arena.py,
mixcheck.py, rescore.py). Shelf: `library/parts/`. Results: `library/results/` (arena_*.json, school_*.json, mix_relay.json), logs in `library/results/logs/`.

**Runtime check.** `library/port.py` Strip reproduces `ribbon/fieldport.py` run_t on a 6 + 6 board with a field port to 1e-7.

**Shelf after this entry** (`python library/lib.py`): wave body s1–s3, invert s2, s3 (copied from fieldport, not retrained; invert s1 failed there);
relay s1–s3; seek v3 s1–s3; leg s3. Not ready: leg s1 (never walks), leg s2 (does not turn), antenna v1–v3 (all seeds). Earlier seek and
antenna versions are kept and marked superseded.

**Clock (L1 failed in part).** Ring of n `invert` slices + 1 field slice, half-sine kick, 3,000 ticks:
- n = 7 (period 16): exact in both learned seeds (15.92 / 15.84 late, amplitude 1.01 / 1.04).
- n = 9, 11, 13 and rings with field slices every 3–5 slices: the wave jumps to a period of about 8 ticks (or dies, s3 at n = 9–13). The
  parts amplify short periods. The design's 2(n + 1) holds only at n = 7. Body rings: n = 7, 9 hold (period 8, 10), longer die.
- Invert s1 (failed part) makes no clock. So the library clock is 7 + 1 slices, period 16. The leg school was given periods 12–28 to cover it.

**Cord relay school (3 seeds, 4,000 steps, ~30 min each).** All 12 slices followed in 3 of 3. Alone at 96: 0.23 / 0.36 / 0.25 of slices.
With field slices every 4: 96 of 96 followed in s1, s2, 0.51 in s3. **Mixed seeds (L3 held):** 20 random mixes of 4-slice pieces at 16
segments, every slice followed 20 / 20; at 96, 17 / 20 (`mixcheck.py`).

**Leg school (3 seeds, 3 DAgger rounds × 1,500 steps, ~33 min).** Cell [F(wave, steer), P, P, F(angle, lift)]. s1 never stands (on its belly,
0.4 m). s2 and s3 walk straight as far as the teacher or further (19.8 / 21.4 m against 19.8 at 4 segments; 21.6 / 21.2 against 11.4 at 16).
**But s2 hardly turns**: heading change at steer ±0.5 is 2.0 against the teacher's 5.4 (37%); s3 4.8 (89%). The first bar (straight walking
only) let s2 through. The bar now also asks for turning ≥ 70% of the teacher's. 1 of 3 ready (L5 failed). Seeds 4–6 training now.

**Seek school, and the port's lag.** v1 ([F, P, P], 2,000 steps) and v2 ([P, F, P, P], 4,000 steps) both stall at RMSE 0.15 against the teacher
(old seek 0.05–0.07). Cause: a field slice is heard one tick after it is written, so a cell cannot answer before the next tick, and the
teacher **itself**, one tick late, scores 0.161 against the on-time teacher (two ticks: 0.190). Against the teacher one tick late, v1 s2
scores 0.092. v3 (v1 layout, taught the one-tick-late target, 2,000 steps): **0.078 / 0.081 / 0.090, 3 of 3 under 0.10** (L4 holds
on the corrected bar). The old parts had trained input gains and answered in the same tick. Here every join costs one tick, and the bar must count it.

**Antenna school.** Teacher: turn away from the touched feeler, left when both touch. v1–v3: RMSE against the one-tick-late teacher
0.11–0.16, none under 0.10. The teacher has corners (max/min of the feelers). Not ready.

**Bugs (food arena of bug/bug.py: 20 m disc, 10 food, 60 s; median food over 8 random seed mixes × 10 worlds; every module's seed drawn at random, legs one draw each).**

| Bug | library parts | 4 seg | 8 | 12 | 16 |
|---|---|---|---|---|---|
| hand rules, period 16 | none (10 worlds) | 13.8 | 7.1 | 4.6 | 3.0 |
| old bug (LOG 07:30) | none, seed-matched | 12.9–15.0 | 8.2–9.5 | – | – |
| **A** | clock + wave | **15.4** | **8.1** | **5.6** | 2.7 |
| B | + cord | 15.3 | 5.6 | 3.5 | 2.2 |
| D (first) | all; legs drawn from s2 and s3, seek from v1/v2 | 5.8 | 3.7 | 2.2 | 1.5 |

- **A (L2 held):** within the old bug's range at 4 and 8 segments and above hand rules at 12. The wave seed makes no difference: both invert
  seeds give the same beat to the tick, and with the old (sign-reading) legs the bug ends up with the same food counts either way. Mixes differ only by the old seed (2 or 3) of cord, legs and seek.
- **B:** at 8 segments the loss is all in bugs with old leg seed 2 (4.8–5.7 against 8.1 in A); with old seed 3 B and A match (8.6 / 9.0).
  The library cord follows the steer line as well as or better than the old cord (RMSE 0.005–0.08 against 0.02–0.08, one more tick of lag at each join).
  So old leg s2 seems tuned to quirks of its own old cord. 10 worlds per mix, sd about 3: the difference is about 2.5 standard errors.
- **D (L6 failed):** every mix had s2 legs (half the legs, on average); s2 under-turns, so the bug forages badly. Rerun with ready parts only is running.

**Next.** D with ready parts (seek v3, leg s3); leg seeds 4–6; antenna in an arena with logs despite its bar (as a labelled test); tentacle
parts from the tentacle thread (branch claude/project-thread-idlgi7) when they land.
