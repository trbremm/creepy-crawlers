## 2026-12-13 03:03 — Design: fatigue spike makers from two ring clocks and compare copies


Thread "Replace handwritten parts with trained ones" (claude:b88n99), rank 2, the last hand piece of the counted drives: fatigue's spike
makers (`decide/integrator.py Drives._spike`: q += NS dt TIRE w^2 while alive, -= NS dt REST_F while v < STILL; a tick at |q| >= .5).
Rates at NS 16, DT .1: up .0356 w^2 per tick (one tick per 28 ticks at full effort), down .133 per tick while still.

**Measured first** (this entry, 8 lanes x 300 ticks, 3 ring seeds): the RingClock lap tick (relay ring with a half-turn seam, read by 3
compare copies) gives n=3: .127 ticks/tick at 1x-3x, 9/9 (relay_avg_s3; s2 8/9); n=4: .100 (s3 9/9, s2 6/9). ½x fails 1 in 3 as before.
The n=4 ring's slice arrows (mapped 0..1) swing .12-.87 in a rounded triangle, period ~10.

**Design (no training):**
- REST: down = AND(still, lap tick of an n=3 ring). still = s(.15, v) (compare copy). .127 per tick vs the body's .133 (-5%): the
  ring's length stands for the recovery rate, as the meal's line length stands for the meal.
- EFFORT: up = AND(pwm, lap tick of the same n=3 ring); pwm = s(e', x0') with x0' the n=4 ring's slice 0 (period 10, beats with 7.9
  so the phases drift), e' = .12 + SPAN w^2. The duty of pwm rises with w^2; SPAN is one geometry constant set once at 1x so that the
  duty at w = 1 is .28 (.127 x .28 = .0356). No other constant.
- AND = s((s1 + s2 + 2) / 4, .75) as in RingClock.

**Predictions.** Rest rate within 5% at 1x-3x for 3/3 seeds; ½x fails for some seeds. Effort rate vs w^2: monotone, but not linear
(the triangle wave's duty is about linear in e', and phase locking between 10 and 7.9 adds lumps): error up to 20% of full rate at middle
efforts. Meadow (FDRIVE=ring with HCLOCK=1): a tie with the hand spike makers on the hand board (fatigue only sets when to rest), within
noise on the dial; if the dial loses it will be at 1x as with the meal. What would change my mind: if the effort rate is badly
non-monotone (phase locking), the PWM needs an incommensurate clock or a trained ramp.

## Results (same entry, after the runs)

`python decide/integrator.py fatigue` -> `decide/results/fatigue_ticks.json` (3 ring seeds x ½x-3x, 1500 ticks, SPAN .25 set at 1x);
`python decide/integrator.py prescaler` -> `decide/results/fatigue_prescaler.json`.

- **Rest ✓ where the clock holds**: .125 per tick vs .133 (-6%) at 1x for all seeds. Off 1x, ring B ticks once per lap in most cells but 0 or
  twice per lap in some (m2 s0: 0; m3 s1 and ½x: .25). No false rest ticks while moving.
- **Effort ✗.** At 1x, SPAN .25 gives .0368 at w = 1 (target .0356), but the middle levels are lumpy (w .8: .0153 vs .0228). At 2x and 3x
  most levels give 0. Diagnosis: the PWM duty itself is graded and monotone (.10/.12/.22/.28/.40 for w .2-1 at 1x; similar at 2x and 3x).
  But both clocks have exact even periods (A 10, B 8; a half-turn ring's period is two laps, 2(n+1)), so B's tick samples only 5 of A's 10
  phases, and which 5 depends on density. My prediction of "lumps" was too mild: it is phase locking.
- **Prescaler instead of the second clock ✗.** A two-way dial of 12 (decide/dial.py) shifted on each PWM tick has the right mean rate
  (PWM/12: .0082-.0332 at 1x vs target .0014-.0356). But its carry, a 1-tick coincidence of a shift and the head edge at slice 0, is never
  seen through the compare copies at 1x: 0 ticks for all 3 seeds. At 2x and 3x it is seen only at full effort, and then at 1-2x the right
  rate. Same root cause as the meal one-shot: a 1-tick event is shorter than the compare part's ~3-tick settling.
- Meadow arms (FTICKS=1) were started, then stopped once the bench failed; no meadow numbers.

**Verdict ✗ for effort, ✓ for rest (1x; most cells off 1x).** What the shelf lacks: (1) a clock with an odd or non-integer period, or any
incommensurate pair, so that sampling one wave with another averages (a ring with a whole-turn seam plus one odd delay slice might give
an odd period; untested); (2) a fast coincidence detector, or a carry port on the two-way chain: the dial knows when its head crosses
slice 0 in the same tick it shifts, so a carry written by the chain itself (geometry, like the twoway tape's head/tail field) would
avoid reading a 1-tick event through a slow part. Both are design questions for the next pass, not hand rules. FatigueTicks stays in
`decide/integrator.py`, marked FAILED, off by default (FTICKS=1).
