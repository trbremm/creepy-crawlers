## 2026-12-17 00:44 — Prediction: does a volume hold several levels at once

<!-- Lookup for this title (python lookup.py <words> for more):
  reflex L117 (you changed added line matches ~grow|molt|prune) At growth, carry what the small self learned only where it differs from the grown genome, then practise: in the live bug (½x → 1x leg) that gate reached the learned-at-1x ceiling i
  reflex L208 (you changed pandora/chorus_pack.py) A walking toddler bypassed its intended brain. **Do:** swap the hive choice, cut communication in the developed genome and disconnect the field. Check delivered motor forces and po
  reflex L233 (you changed volumes/chorus_pack.py) Being at the edge did not keep information: in a quiet/loud world one steady gain beat 12 harmonic and homeostatic gain schemes at 1k-16k points; moving moiré removed the switch di
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


Owner 2026-12-17 00:43 Amsterdam: "really go deep into this, the brain thinking at
different levels is my philosopher's stone".

## The question

The packing pilot said streams do not divide one budget: total capacity grows with how
many streams you superpose. The next question is whether all streams are equal. A level
is a rate: a stream that changes every tick is fast, one that changes every 16 ticks is
slow. A brain that thinks at several levels needs a tissue where a slow level is not
simply a fast level that costs sixteen times as much.

So: drive one volume with L streams at once, stream i changing every `2^i` ticks, and
measure what a reader recovers of each level, in bits of its own time (a slow stream's
delay d is counted in its own steps, not in ticks).

Arms:

- `levels` L = 1, 2, 3, 4, 5, rates 1, 2, 4, 8, 16, all superposed over every point at
  a matched total drive.
- `equal` the same L streams, all at rate 1, as the control for "is it the rate or just
  the number of streams?".
- `slow_only` L streams all at rate 16, the other end of the same control.
- `nested` the slow streams are not independent: level i+1 is the running sign of level
  i over its window, so the levels are a hierarchy of one signal rather than L signals.
  This is the arm that is closest to the owner's question.

600 points, gain 1.5, 3 seeds an arm, 9,000 ticks.

## Predictions

- **P1** A slow level is cheaper per bit held: at equal L, `levels` beats `equal` in
  total bits recovered. Confidence: medium-high. A slow stream repeats itself, so the
  volume's own forgetting hurts it less; the same reason a low frequency survives a
  leaky filter.
- **P2** Within `levels`, per-level capacity rises with the rate's period: level 16 is
  recovered best, level 1 worst. Confidence: high.
- **P3** `slow_only` beats `levels` on total bits, because every stream is cheap.
  Confidence: medium. If it does, "levels" is not a win over "all slow", and the reason
  to have a fast level must come from the task, not from the tissue.
- **P4** `nested` costs less than `levels` at the same L, because the levels are
  correlated and the volume need not hold them separately. Confidence: medium-high.
- **P5** In `nested`, the fast level is recovered *better* than in `levels`, because
  the slow levels predict it. Confidence: low. This is the one that would mean something
  for thinking at levels: a slow level paying for a fast one rather than competing with
  it.

What would change my mind: if per-level capacity is flat in the rate (P2 fails), then a
level is nothing but another stream and the hierarchy has no basis in the tissue. That
would be a clean negative for the whole idea and I would say so.

## How to replay

    python -m pandora grow "really go deep into this" --body Frankenbolt --test chorus_levels --out chorus-levels
    python -m pandora verify chorus-levels

## Two amendments, 00:50, before the full run

**The measure was loaded.** Asking every level for 20 of its own steps means asking the
slow levels for 320 ticks of past, far beyond the volume's ~9-tick horizon, so P1 and P2
would have been decided by the yardstick. Both readings are now recorded: `per_level`
counts 20 of a level's own steps, `per_level_ticks` counts the same 20 ticks for every
level. A pilot shows they disagree in opposite directions, which is the honest answer to
"is a slow level cheaper": cheap over a fixed window, expensive if you want many of its
own steps.

**The drive was loaded too.** A nested hierarchy's levels are correlated, so superposing
them yields a louder drive than independent streams at the same port scale. Each arm's
ports are now divided by the realized drive's own standard deviation, so every arm drives
the volume equally hard. A fifth arm, `scramble`, permutes each slow level's sequence,
keeping its statistics and destroying its alignment with the fast level, to separate "a
slow level helps a fast one" from "a correlated drive injects the fast signal twice".
