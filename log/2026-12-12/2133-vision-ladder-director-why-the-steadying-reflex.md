## 2026-12-12 21:33 — Vision ladder director: why the steadying reflex is weak, design and predictions


Director thread "Direct the vision ladder" (owner 12-12 21:31: "start a new director for the vision ladder"). Session claude:qrvqbe.
Starting point: main 5c4a100; fly ladder results in LOG 2026-12-12 20:21 (PR 165).

**Question.** The steadying reflex with the efference copy cuts drum slip only from 0.123 to 0.088-0.110 (3 seeds). Is it late (right
size, arrives ~20 ticks after each drum change) or wrong in size (never cancels the drum even when the drum holds still)? The answer picks
the next school: latency -> an anticipating inverse cell or a shorter loop; size -> a gain school (or the density size drift of F).

**Loop budget already measured.** Eye (lamina + medulla, s1) lags the true slide by ~5 ticks with gain ~0.6 (`results/drum_probe.json`);
body follows the command with TAU = 3; G reproduces wanted flow 8-11 ticks late. Drum speed holds 30-60 ticks.

**Run.** `python -B vision/steady_diag.py`: the optomotor board (same episodes as optomotor.py at eye s1 2x, cells 2x), seeds 1-3 (F and G
of the same seed), K = 0.5 / 1 / 2, arms none / raw / copy / FIR copy. Slip split into transient (0-19 ticks after a drum change) and settled
(20+ ticks), as a ratio slip / |drum speed|.

**Predictions.** (1) copy arm settled ratio <= 0.3 in 3/3 seeds (reflex right in size, just late); transient ratio >= 0.7. (2) Raw arm
settled ratio also low at K = 1 but oscillating at K = 2 (copy arm should not oscillate if F cancels the reflex's own effect; the earlier
K = 2 run said it does, which would mean F's timing or size is off). Would change my mind: copy settled ratio > 0.5 -> size, not latency.

### Result (28 s; `vision/results/steady_diag.json`)

Ratio = slip / |drum speed| while the drum turns, eye s1 2x, cells 2x, 48 drums, seeds 1/2/3 (F and G of the same seed).

| arm (K = 1) | transient 0-19 ticks | settled 20+ ticks | settled, signed (scene still sliding with the drum) |
|---|---|---|---|
| no reflex | 1.00 | 1.00 | 1.00 |
| raw (no copy) | 0.85 / 0.94 / 0.85 | 0.66 / 0.74 / 0.72 | 0.60 / 0.47 / 0.69 |
| learned copy | 0.90 / 1.04 / 0.89 | **0.55 / 0.75 / 0.58** | 0.36 / 0.15 / 0.50 |
| FIR copy | 0.92 / 1.20 / 0.88 | 0.59 / 0.94 / 0.60 | 0.33 / 0.00 / 0.50 |

K = 2 with the copy: signed ratio -0.13 to 0.16 (the drum's mean is cancelled) but unsigned 0.82-1.16 (it wobbles). K = 0.5: 0.60-0.79.

Two extra probes (`/tmp`-style checks, numbers here): (a) **still drum, no command, copy arm**: the reflex alone makes the bug wobble,
|w| 0.061 / 0.098 / 0.054 (sd over time 0.06 / 0.10 / 0.05; drum speed in the episodes is 0.123); G(0) = -0.02 / -0.07 / -0.05, F(0)
-0.01 / -0.03 / -0.02 (small biases). (b) **G's static gain in the real drum** (hold wanted flow s for 120 ticks): seen/wanted at s = 0.15,
0.30, 0.45 is 0.32 / 0.60 / 0.72 (seed 1), 0.91 / 1.18 / 1.15 (seed 2), 0.26 / 0.41 / 0.52 (seed 3): a dead zone for small flows in seeds 1, 3.

**Against the prediction.** Prediction (1) failed: settled slip with the copy is 0.55-0.75 of the drum, not <= 0.3. It is not only late. Three
causes, all in 3/3 seeds: **late** (the first ~8 ticks after a change slip 1.1-1.3x, still compensating the old speed); **too small at rest**
(signed 0.15-0.50 left; G under-reaches small flows, it was schooled with a command penalty and large wanted flows); **self-made wobble** (in
a still drum the reflex chases eye noise and texture changes; the copy cannot remove what its own command did not cause). Raising K cancels
the mean but turns the wobble up, so the copy does not open the loop enough to allow high gain: F explains 55-70% of own flow variance
(corr 0.73-0.83), the rest leaks back with a ~15-tick loop delay.

**Decision.** The next school is a closed-loop steadying cell S schooled in a dream: the frozen F stands in for eye + body (the person's
"two-way route": the forward model is the world the inverse side practises in), with eye noise and drum steps injected, loss = slip. A cell
schooled that way can learn integral action (no rest error) and to ignore noise. Hand baseline: a leaky integrator of the residual with tuned
gain (scaffold, the bar to beat). Design and predictions in the next entry.
