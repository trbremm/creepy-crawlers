## 2026-12-13 11:12 — Vision ladder rung 6: does the flying fly need a copy of its own rotation, probe

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L06 A relay-warm-started cell cannot flip a sign; a straight join failed 3/3 where a half-turn input join worked. **Do:** supply sign changes by geometry (`port.turn 'half'`, a seam), and make every s
  reflex L05 (you changed vision/results/bad/gmed_local_sign_s1.log) Parts are schooled on one upstream checkpoint (every shelf medulla on lamina glam_s2), and tests have loaded the wrong one silently. **Do:** load upstream parts by the name recorde
  reflex L18 (you changed fly/fly.py) Wiring gains are often already best; a 5x5 grid showed the fly's hand gains could not be beaten. **Do:** grid first, ES second. ([SCHOOLS failures])
  reflex L21 (you changed vision/results/bad/gmed_local_sign_s1.log) A raw sense that is nearly flat over the range that matters cannot be schooled into a reflex (loom on raw brightness 0/3). **Do:** adapt and amplify the sense first. ([SCHOOLS fail
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 12-13 10:58 paused figure-from-flow ("ladder moves on, e.g. copy in the flying fly"). Session claude:qrvqbe (Director).
**Lookup:** L06 (sign changes by geometry), L08 (lag budget), L29 (lateness, not loudness, caps steadying), the integrator's note
(L53/L54, rhythm fly cannot tell its own turn from a second lamp without a turn copy; rationality/BACKLOG cog-turn) -> kept as a second
test bed. Reused: fly/fly.py board (shelf adders, bearing eye), rung 3's forward-cell recipe (vision/efference.py) for the copy step.
**Question.** fly.py's `flow` is a hand sense: the true horizontal velocity. A real downward eye reads velocity / height PLUS the flow of the
fly's own pitching and rolling (omega x height-free). Does that contamination hurt the flying fly, and does removing the rotational part fix it?
**Probe** (`FLOW=perfect|eye|eye_halt`, fly/fly.py `flow_sense`): eye = v_xy H0/h + H0 (q, -p), H0 = 0.15 m; eye_halt = the rotation removed
exactly (halteres as a sense: the upper bound for any copy). Adders exact and part (seeds 1-3), shelf bearing eye, 10 worlds x 20 s, gust 0 and 0.3.
**Predictions** (written while the runs started; the 4-world smoke run is not counted): (1) eye costs food or adds crashes vs perfect, most
with gusts; (2) eye_halt recovers most of it; (3) if (1) fails, the attitude loop is fast enough that rotation flow averages out and the
copy rung is not needed in this fly (say so and use the rhythm-fly cog-turn bed instead).

### Results (13:00, all 10 worlds x 20 s per arm and seed; mean fruit / crashes per world; raw logs and `agg.py` in fly/results/rung6/)

**Probe** (adders exact | part, seeds 1-3):

| flow sense | calm | gust 0.3 |
|---|---|---|
| perfect (old hand sense) | 19.6-20.4 / 0 (part 18.7-21.2 / 0) | 7.7-8.3 / 3.4-4.4 (part 6.4-11.3 / 0.6-4.4) |
| eye (own rotation mixed in) | 10.6-12.3 / 0 (part 12.4-14.4) | 1.6-1.8 / 21 (part 0.9-1.0 / 26-29) |
| eye_halt (rotation removed exactly) | 22.8-23.5 / 0 (part 22.0-24.8) | 5.2-5.6 / 11-12 (part 4.5-7.9 / 6-10) |
| eye_copy, ExactCopy (true torque law from commands) | 18.9-20.3 / 0 (part 16.3-19.4) | 5.5-6.1 / 7.6-9.5 (part 4.6-6.9 / 7-11) |

Predictions (1) and (2) hold: the real eye halves calm food and wrecks gust flight; removing rotation recovers it (calm even above the old
hand sense: the eye's 1/h scaling helps near the floor). A copy built from commands recovers calm fully, gusts partly.

**Copy from a shelf part** (FollowCopy: one follow cell per axis on a /10 clock; adders exact):

| copy | calm | gust 0.3 |
|---|---|---|
| shelf follow_chain_avg_s1-3, unchanged | 1.7-3.0 / 17-20 | 0.5-0.6 / 38-43 |
| copy_school (warm from the shelf cell, fly's own commands, 1,500 steps, 3 seeds; rmse vs exact lag 0.036 -> 0.033-0.040 at 1x) | 2.3-3.6 / 18-21 | 0.6-0.8 / 38-45 |
| exact leak, same clock (control) | 19.3-19.8 / 1.4-2.4 | 4.1-5.2 / 13-17 |

**Which fault?** Step response (stepresp.py): the cells add ~2 clock ticks of port delay and settle at 1.13-1.33x the input for small
inputs (the fly's commands are small), overshooting. Exact leak with each fault alone, calm, seeds 1-3:
- 1 tick late: 19.3-19.9 / 1.5-1.9; 2 ticks late (20 ms): 13.4-15.4 / 3.4-3.9
- **25% too big: 5.5-6.0 / 20-21** (as bad as the cell); **20% too small: 19.5-20.5 / 0**
- cell readout x0.8: 6.8-13.3 / 6-13; **cell readout x0.6: 20.9-21.4 / 0-0.1** (= ExactCopy); at cell density 0.5x 18.8-20.1, 3x 20.0-21.7 / 0
- **unschooled shelf cell x0.6: 20.6-21.7 / 0** (the school was not needed; the shelf lag was right, only its size was wrong)
- cell x0.6, gust 0.3: 3.7-3.9 / 12-15 (eye 1.6-1.8 / 21; ExactCopy 5.5-6.1 / 8-10)

**Reading.** The copy's failure is asymmetric: an over-sized copy predicts more rotation than happens, the residual flow is the eye's
rotation term with its sign flipped, and the velocity loop chases it (positive feedback, crashes). An under-sized copy leaves some
rotation in, which the loop already tolerated. So the copy must be conservative; its size matters far more than its timing (20 ms late
costs a third of the food, 25% too big costs three quarters). The school did not fix the size (and was not needed: the unschooled shelf cell x0.6 flies as well) because it fits rmse over all inputs and
the fly's commands sit at the small end where the cell's gain is highest. CSCALE 0.6 is a HAND SCALAR (named scaffold); what should
set it is a calibration the fly can do itself (shrink the copy until the residual stops correlating with it; halteres or the eye's own
reafference as teacher). Gusts stay worse than ExactCopy: the cell's lag is late for gust-driven turns.
**Caveat.** This fly also has halteres (eye_halt, the best arm). The copy is not needed by this fly; it is the test of whether a shelf
lag can stand in for the body's dynamics, and of what kind of error is tolerable. Not a pool lead (hand scalar in the loop).

**Next.** Retire CSCALE with a self-calibration (the copy's size learned from the residual it leaves; L08/L29 say timing limits steadying,
here size limits safety). Second bed: rhythm fly cog-turn (L53/L54). Lesson L101.
