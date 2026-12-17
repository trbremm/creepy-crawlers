## 2026-12-17 14:22 — Continuous reception (#217)

Before running from e916f3e5. Lookup L06 concerns signed turns, not
timing. Reuse 1407-valves, branch_school and the relay. Prediction:
keeping the firing site for delay calibration beats a causal ridge on
pooled sign counts in exact event F1. Strict beats reversed at equal
contact count. If pooling ties, do not credit site information. Test
unseen schedules and the probe split, no test boundaries at either
reader. Count false replies as well as misses.

### The site supplies a useful delay

Run python -m pandora.valve_chorus with OPENBLAS_NUM_THREADS=1
and python -m unittest pandora.test_valve_chorus. See
[rows](../../pandora/results/valves/valve_chorus.json) and [code](../../pandora/valve_chorus.py).
24 reused boards 237–260, three questions, 36,864 event signs over
299,505 ticks. Predict positive and negative counts 32 ticks after
onset. Every correct event requires exact timing and sign. Extra
counts anywhere reduce F1. No test-time packet IDs or boundaries.

| Wiring and observer | F1 | Hits | Misses | Extra | Silent second | Exact simultaneous pairs |
|---|---:|---:|---:|---:|---:|---:|
| Strict site | .9845 | 35897 | 967 | 167 | 389 | 3260 |
| Strict ridge | .7211 | 25534 | 11330 | 8421 | 4567 | 1458 |
| Reversed site | .1163 | 36110 | 754 | 547788 | 332 | 0 |
| Open site | .9489 | 33419 | 3445 | 151 | 1218 | 2792 |

Strict site matched 298386 ticks exactly and both signs/counts at
3694/3819 gap-two pairs. Simultaneous denominator 3459, separated
14973. Silent second means zero replies at its exact expected tick.
Strict and reversed share 6587 links. Opening unused edges gives
32119 links and fewer extras but more misses. Counting silent seconds
alone would reward reversed flooding. The orientation result does
not compare ordinary forward to strict.

School a cheap delay table on 256 isolated growth-split walks per
question and board, using known training boundaries. Each reporting
site schedules its signed reply at its modal remaining delay, dropping
unseen sites. Compare ridge with unit penalty on 33 ticks of pooled
signed counts, rounded and clipped to 0–2 per sign. Test 256 pairs
from probe paths with replacement per board and question, start gaps
8–24, repeat gaps 1/2/3/5 on the same path or two distinct origins
at once. Superpose active coordinates by union. No resets inside the
stream. This is a fixed replay, with supplied paths and inhibition.
Receiver comparisons change representation and algorithm together.
Signs and counts cannot identify two same-sign senders. Next vary
propagation speed to break the site's learned delay.
