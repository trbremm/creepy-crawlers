# One knock, two competing wants

Can hunger change a reflex before the animal moves? This first [integration experiment](../BACKLOG.md#13-integrate-sensation-wanting-and-action) joins synthetic BOLT motion to frozen meadow cells. The first break appears between detecting a tap and sustaining evidence long enough for a choice.

Run from the repo root with Node 22 and the project Python environment.

    node cns/sense.cjs
    python -B cns/replay.py

The [sensory comparison](../log/2026-12-13/0025-cns-raw-tilt-hides-roll-acceleration-and-eight.md) retains raw because motion prediction could not reduce zero false events. It recovered eight missed taps and deserves a fresh test with different rocking. Both detectors are scaffolds.

## Follow one tap

[Trace](trace-raw.json) uses the first clean pair, 11/-0.8/-1/0, at tick 36. Each row is indexed relative to detection at 20 ms per tick. The three runs use matching frozen hold_d97_avg_s1–3, gate_flee_es_v2_s1–3 and gate_rest_es_v2_s1–3 at trained density. A mirrored hold reads the imposed danger cue. The selector reads its output one tick later and exposes its gates after another tick. The direct control bypasses hold with the same one-tick delay. Compare signed drive at +5 (100 ms) using opposite unit vectors for approach and escape. Positive means approach. This is an intended command only.

| Input to selector | Fed flee by seed at +5 | Hungry flee by seed at +5 | Opposite directions |
|---|---|---|---|
| One tick through hold | .226 / .157 / .148 | .041 / .031 / .002 | 0/3 |
| One tick direct | .149 / .076 / .123 | .009 / .000 / .000 | 0/3 |
| Five ticks direct | .796 / .665 / .745 | .150 / .305 / .121 | 3/3 |
| Five ticks through hold | .592 / .298 / .249 | .122 / .176 / .024 | 1/3 |

At +7 the last row splits in all three sets. That timing was noticed after the test. The five-tick input is a handwritten extension. Hunger, fatigue, zero latch, cue strength, timing and directions are imposed. The frozen gates provide graded wants. No learned tap recognition, physical movement or mood is established.

## What persists?

Compare hungry, prior, reset and priorOnly in hold1. A full scare 400 ms earlier barely changes seed 1. In seeds 2 and 3 it raises flee by about .02. Substituting the unscared hold trajectory from detection onward removes almost all the difference. Residual fear can explain it. [Prediction](../log/2026-12-13/0025-cns-prediction-for-one-tap-and-competing-needs.md) and [diagnostic](../log/2026-12-13/0026-cns-pulse-fades-before-choice.md).

## Follow-up in the rolling twin

[Knock twice](BOLT.md) takes this replay through a trained pulse memory, counted needs and planar movement. [Play](../docs/bolt/echo.html) or inspect the [fresh comparisons](echo-fresh.json). The original decision and failed controls stay below.

## Original next decision

Test a frozen pulse memory at the scalar danger port against direct and extended cues. Require opposite commands by +5 across all three sets on fresh timings, no reversal on quiet rolls, release and correct response to a second tap. Keep the failed one-tick arm. Then match the immediate fear signal across histories before asking whether a slower state biases more than one reflex. Check a live body only once routing survives replay.
