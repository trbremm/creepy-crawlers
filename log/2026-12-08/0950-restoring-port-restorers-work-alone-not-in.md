## 2026-12-08 09:50 — Restoring port: restorers work alone, not in boards; the long-body failure is timing, not fading


Follows the design in LOG 2026-12-08 09:41. All runs in the cloud: sine wave, LAG 1, `TAG=_l1n24`, 1 run per seed.

**Run.**
- `TAG=_l1n24 LAG=1 SEED=1..3 STEPS=4000 python ribbon/gait.py restore`. Each takes about 1.3 minutes.
- Then `python ribbon/gait.py rboards`, twice:
  - The first pass compared the reference port with restorers on their own. Its summary is in `results/logs/gait_rboards_l1n24.log`; its JSON was overwritten by the second pass, the same file name. The second pass repeats those same boards and ports exactly (same seeds), so nothing is lost.
  - The second pass added two ports: padded restorers, and a length control. Its JSON is `results/gait_rboards_l1n24.json` and its log `results/logs/gait_rboards_l1n24_r2.log`. From now on, `rboards` writes `_r2` instead of overwriting.

**Code (`ribbon/gait.py`).**
- `make_clock(damage=True)`: damaged head input, with amplitude 0.3–1.5 and a second harmonic of size 0–0.3.
- `PORTS=3`: restorer training. The chain is reference 2–6 slices → restorer ×2 → reference 2–4 slices. The loss is on the clean wave, from the restorer onward.
- `restore_test`, `restore_main`, `rboards`.
- Score: each board now also gets a phase-free score. For each segment and sequence, the output is compared with a unit sine at the best-fitting phase, and must be within RMSE 0.25. The score also records the fitted amplitude and the phase error at the tail.

**R1: restorers alone (reference 4 → restorer ×2 → reference 6, pure sine at head amplitudes 0.3–1.5, 64 sequences).**
All 3 learn. The amplitude reaching the port is 0.44–1.10, and the port puts out 0.88–1.03 (s1), 0.88–1.03 (s2) and 0.90–1.03 (s3). The phase-free RMSE 6 slices later is 0.04–0.13. Each restorer costs 2–4° of phase. **R1 held, 3 of 3.**

Worth knowing: the reference port alone already pulls the amplitude up a little. Head amplitude 0.3 arrives at the port as 0.49 and leaves it as 0.53.

**Boards: the same 20 random boards per length, with the round-3 sandwich parts.** Ports:
- `ref`: 2 reference slices, as in round 3.
- `ref6`: 6 reference slices, the length control.
- `restore`: 2 restorer slices.
- `pad`: reference 2 + restorer 2 + reference 2.

| port | 24 seg: strict all / median | 24: phase-free all / median | 96: strict median | 96: phase-free median | 96: tail amplitude | 96: tail phase |
|---|---|---|---|---|---|---|
| ref | 4 / 0.94 | 14 / 1.00 | 0.25 | **0.81** | **0.89** | −72° |
| ref6 | 8 / 0.96 | 20 / 1.00 | 0.25 | 0.81 | 0.82 | −52° |
| restore s1 / s2 / s3 | 0 / 0.65, 0.44, 0.25 | 5, 4, 0 / 0.88, 0.81, 0.25 | 0.17, 0.11, 0.06 | 0.32, 0.29, 0.06 | 0.58, 0.48, 0.04 | −30°, +45°, −10° |
| pad s1 / s2 / s3 | 0 / 0.73, 0.75, 0.71 | 20, 20, 19 / 1.00 | 0.19 | 0.81, 0.63, 0.62 | 0.90, 0.81, 0.65 | −72°, −38°, −58° |

Pair check (`/tmp` script; 9 pairs of sandwich parts, 6 + 6 segments, phase-free share / tail amplitude):
- reference port: 9 of 9 pairs at 1.00.
- bare restorers: s1 has 2 of 9 pairs at 1.00, s2 has 3 of 9, s3 has 1 of 9 (s3 mostly 0.50, with tail amplitude down to 0.01).
- padded restorers: 27 of 27 pairs at 1.00.

A bare restorer between two reference stretches works: 1.00 for all 3 seeds.

**Predictions (09:41).**
- R1 held.
- R2 **failed**. The premise was wrong: through the plain reference port the tail amplitude at 96 is already 0.89, not about 0.7. Restorers lower it (bare: 0.04–0.58; padded: 0.65–0.90).
- R3 held, but only because nothing helps: the strict score is 0.06–0.19, against 0.25 with the plain port.
- R4 **failed**. The plain port already gets a median phase-free share of 0.81 at 96. Restorers get 0.06–0.32 bare and 0.62–0.81 padded.

**Reading.**
1. **My earlier diagnosis (LOG 07:20, "fading") was wrong.** Long bodies do not mainly lose the wave's size. They lose its timing. Through plain ports, the 96-segment tail still carries a wave of amplitude 0.89, and 81% of segments (median) have the right shape. But the tail is 72° late (median), which is 2.4–4.8 ticks at period 12–24. The strict score asks for exactly 1 tick per slice from the clock, so it fails. Each of the 15 joins adds about 5° of lag; the 24-segment boards (3 joins) lag 15°.
2. **For a gait, the timing error may not matter.** A wave that runs a few percent slower is still a travelling wave. Whether 72° over 96 segments matters depends on what drives the legs. The bug thread's legs follow their own segment's wave, so for them the shape matters more than exact timing.
3. **A restorer trained against reference slices only joins reference slices.** On its own it breaks the sandwich parts' joins: they were trained to read and write the reference's full 16-number code, and the restorer's code differs in the unlabelled numbers. Padding it with 2 reference slices on each side fixes the pairs (27 of 27). This is the same rule as in round 3: **whatever touches a part must be what the part was trained against.**
4. Padded restorers still do not beat the plain port at 96 segments. There is nothing to restore, and each restorer adds 2–4° of lag.
5. A longer reference port (`ref6`) is a little better at 24 segments (strict 8 / 20 against 4 / 20; phase-free 20 / 20 against 14 / 20) and lags less at 96 (−52° against −72°). It is the cheapest improvement found here. 1 board set, 20 boards per length.

**Next options.**
- (a) Measure the timing error as a speed: the lag per join against the period. If it is a fixed delay, the design can simply allow it, by scoring the wave against its own measured speed.
- (b) Train sandwich parts on a target that lets them run a little early, so a join's extra lag is paid back inside the part.
- (c) Score the bug with a 96-segment wave chain, to see whether a 72° lag at the tail changes walking at all.
