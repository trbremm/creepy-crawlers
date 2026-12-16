## 2026-12-17 00:49 — The volumes memory is a duration not a number of events

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L102 A volume can recall in context like a transformer (a strip carries the past one slice per tick; a content-weighted mean reads it), but only while its links are wider than the gaps between points:
  lesson L210 Prism's first stress control also silenced hypercloud restoring force and changed a command before any memory returned. **Do:** check intervention names down the whole call path and require ident
  reflex L117 (you changed added line matches ~grow|molt|prune) At growth, carry what the small self learned only where it differs from the grown genome, then practise: in the live bug (½x → 1x leg) that gate reached the learned-at-1x ceiling i
  reflex L208 (you changed pandora/chorus_levels.py) A walking toddler bypassed its intended brain. **Do:** swap the hive choice, cut communication in the developed genome and disconnect the field. Check delivered motor forces and po
  reflex L233 (you changed volumes/chorus_levels.py) Being at the edge did not keep information: in a quiet/loud world one steady gain beat 12 harmonic and homeostatic gain schemes at 1k-16k points; moving moiré removed the switch di
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Predictions: `log/2026-12-17/0043-prediction-how-many-streams-fit-in-one-volume.md` and
`log/2026-12-17/0044-prediction-does-a-volume-hold-several-levels-at.md` (both with
amendments written before their runs). Evidence: `chorus-pack/README.md`,
`chorus-levels/README.md`.

    python -m pandora grow "yes" --body Frankenbolt --test chorus_pack --out chorus-pack
    python -m pandora grow "really go deep into this" --body Frankenbolt --test chorus_levels --out chorus-levels

600 points, gain 1.5, 3 seeds an arm, 9,000 ticks, matched total drive, readers fitted
on one run and scored on another. No reader inside anything.

## 1. Packing: there is no one budget

| arm | K=1 | K=2 | K=3 | K=4 | K=6 |
| --- | --- | --- | --- | --- | --- |
| overlap | 12.01 | 18.26 | 23.11 | 27.58 | 35.49 |
| segregated | 11.95 | 17.33 | 20.62 | 23.56 | 27.67 |
| grown | 11.64 | 17.02 | 21.59 | 26.12 | 34.03 |

Total capacity grows with the number of superposed streams, and superposing beats giving
each stream its own region at every count, by a widening margin. P1 failed upward: the
~9-bit horizon is not a quantity the streams divide. P3 (segregation winning somewhere
between 2 and 6 streams) does not happen at all. P4 held: a self-grown volume tracks the
fixed one and never beats it, as it should, having no sense of the input.

## 2. Levels: the same window for everybody

In the `levels` arm (stream i changes every 2^i ticks), a level's capacity in its own
steps halves whenever its rate halves, so capacity times period is flat:

| period | 1 | 2 | 4 | 8 | 16 |
| --- | --- | --- | --- | --- | --- |
| capacity in own steps | 7.06 | 3.45 | 1.62 | 0.74 | 0.33 |
| times period | 7.06 | 6.90 | 6.47 | 5.95 | 5.33 |

and the same at L=2 (9.05, 9.30), L=3 (7.96, 8.14, 7.62), L=4 (7.36, 7.38, 6.85, 6.48).
Each level's curve falls under half its first point after 8, 10, 12 and 16 ticks for
periods 1, 2, 4, 8.

**Every level is given the same window, about 7 to 9 ticks, whatever its rate.** The fast
level holds 8 of its own steps; a level sixteen times slower holds half of one. Slow
things are not expensive; they are given as much past as everything else, which for them
is nearly nothing. The horizon from the harmonics run was never a number of bits. It is
a duration, and it explains the packing result: more streams fit because each one is
cheap, and no stream reaches further back than any other.

**For a hierarchy:** slower input into one tissue buys nothing. Levels that look further
back need slower tissue. That is the next thing to build, and the first mechanism this
line has produced rather than a negative.

## 3. A hierarchy does pay its fast level, by 1.6

At L=4, the fast level reaches 11.0 in `nested` (each slow level the majority vote of the
one below) against 7.4 in `levels` (independent streams of the same rates). The control
`scramble`, which keeps each level's own statistics and destroys only its alignment with
the fast level, gets 9.4. So of the 3.6 gain, about 2.0 comes from the slow signal simply
being smoother and **1.6 from the alignment**. P5 held, the prediction I had least
confidence in.

`nested` saturates past four levels (39.3 then 39.7 over ticks) where `equal` keeps
climbing, because the levels are one signal seen several ways. P4 held.

## 4. Two yardsticks, both true

`slow_only` is the worst arm in a level's own steps (2.02 at L=5) and the best over ticks
(63.89). Reporting one measure alone would have decided the question by the measure, so
both are in the evidence and in every table. This was caught in the pilot and amended into
the prediction entry before the run.

## Next

The obvious build: a volume whose own time constant varies by region (a leak or a gain
that differs across the cloud), so that the slow part has a longer window rather than a
slower input. Then ask whether a slow region and a fast region, wired together, hold a
nested signal better than one uniform volume does. That is the owner's "thinking at
different levels" with a mechanism under it, and it also gives the valve question a world
where direction should matter: the slow region should reach the fast one and not the
other way round.

## 5. The held-input confound, tested (sub-experiment, 00:55)

The pool item named a confound in its own verdict criteria: a slow level's bit is *held*
in the drive between its steps, so the volume may be reading a present input rather than
remembering a past one. Tested by driving each level as a single-tick pulse at its own
step instead, scaled by sqrt(period) so each step carries the same energy. Same volumes,
seeds 51-53, 9,000 ticks.

| period | 1 | 2 | 4 | 8 | 16 |
| --- | --- | --- | --- | --- | --- |
| capacity x period, held | 7.08 | 6.94 | 6.52 | 6.04 | 5.32 |
| capacity x period, pulsed | 7.09 | 6.54 | 5.39 | 3.12 | 0.22 |

(means of 3 seeds; per-seed numbers in the run above.)

**The confound is real past period 4, and it sharpens the finding rather than softening
it.** With a pulse, a slow level's capacity collapses to 0.42 at period 8 and 0.01 at
period 16: one of its own steps is already 8 or 16 ticks back, outside the window, so
there is nothing to recover. The held version survives only because the input keeps
re-presenting the bit, which is a property of the input, not of the volume's memory.

So the honest statement is stronger: **the window is about 8 ticks, full stop.** A level
whose steps are further apart than that keeps nothing of its own past; what looked like
flat capacity times period was, beyond period 4, the drive doing the remembering. Within
periods 1 to 4 the flatness is real either way (7.09, 6.54, 5.39 pulsed).

This makes "slower tissue, not slower input" the only route to a slow level, and it also
says how to test it: a slow region should hold a *pulsed* slow level, which no uniform
volume can.
