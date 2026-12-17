## 2026-12-17 01:08 — Prediction: does slow tissue hold what the fast volume cannot

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L233 A volume's memory is a duration, not a count: every input rate got the same 7-9 tick window, and no gain scheme beat one steady gain (16.7-17.1 of 40 at 1k-16k). Streams pack: 12 to 35 of capacit
  reflex L13 (you changed added line matches ~latch|pulse|window) Small leaky cells make one smooth monotone kink; window, latch-with-reset and pulse-stretcher cells failed (0/9, 0/3, 0/12). **Do:** split a two-kink job into one-kink parts (two c
  reflex L98 (you changed added line matches ~product|mult_|correlat|times) A product needs a twist or time: arrow ports cannot (3 seeds); as phases, two opposite twists give a·b in 1 tick, a seam on one the other products; a count takes K ticks for 1/K, d
  reflex L15 (you changed added line matches ~chooser?|CHOOSE) No ring school has learned to pick one of several equal peaks (GAP, CHOOSE 0/8; chooser ring picks only while running hot). **Do:** do not re-run a choosing school without a new in
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


The genome word `needs[].patience_ticks` (registered tonight) claims that a need whose
evidence must outlive the volume's 8-tick window needs *slower tissue*, not a slower
input. That claim has not been measured: the window was measured, the remedy was not.

## The test

One leak per point: `x' = (1 - a) x + a tanh(g W x + drive)`. With `a = 1` this is the
chorus volume unchanged; a smaller `a` is slower tissue (time constant about `1/a`).

Driven with two levels at once, both as single-tick pulses (the honest drive: a held bit
lets the input do the remembering, log 00:49):

- a fast level, one pulse a tick;
- a slow level, one pulse every 16 ticks.

Arms, all at matched total drive: `fast` (a = 1 everywhere, today's volume), `slow`
(a = 0.2 everywhere), `mixed` (half the points a = 0.2, half a = 1, split by position),
and `mixed_shuffled` (the same counts of slow and fast points scattered at random rather
than in two regions, the control that asks whether being a *region* matters).

600 points, gain 1.5, 3 seeds, 9,000 ticks. Capacity per level in its own steps.

## Predictions

- **P1** `fast` keeps almost nothing of the pulsed slow level (we measured 0.01 of 20).
  Confidence: high; it is the same volume and the same drive.
- **P2** `slow` keeps the slow level and loses the fast one. Confidence: high.
- **P3** `mixed` keeps both, and beats both uniform arms on the total. Confidence:
  medium. This is the word's claim. If it fails, `patience_ticks` asks for something
  that does not work and the row must say so.
- **P4** `mixed` beats `mixed_shuffled`, because a slow region can hold a state while a
  scattered slow point is dragged by its fast neighbours. Confidence: low, and this is
  the more interesting half: if being a region does not matter, then slow tissue is a
  property of points, not of places, and the genome should say which points rather than
  where.

What would change my mind: P3 failing means the remedy is wrong, not just unmeasured.

## How to replay

    python -m pandora grow "Genome first" --body Frankenbolt --test chorus_slow --out chorus-slow
    python -m pandora verify chorus-slow
