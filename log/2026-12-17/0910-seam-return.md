## 2026-12-17 09:10 — Can Chorus push back on a sensory seam?

Prediction before running, d16cdc20. Intervenability. Lookup "chorus outer
seam" returned L233 and no shelf job. Reuse the absolute load, both
physical assignments, identical pulse and fast drives, separate refits and
the frozen comparison from [outer seams](0849-outer-seams.md). Test the
return at individual projection contacts. Add an exponential mean of
absolute previous site activity (16 ticks, unit weight) to each incident
port's raw load (256 ticks) before reciprocal transmission. I expect
a local increase of activity to reduce next gain only there, with no
such effect under cut or tape. Expect bounded gains, lower drive and
higher fast and lag-16 pulse recovery than continuous input alone after
settling. Require both improvements over independent same-board tapes
in all six pairs to credit live timing. Exact playback should tie.
Expect frozen to lose lag-16 after exchange and continuous gain order
to reverse near 182. Keep 32 and known-event sign as separate checks.
Fresh boards 101–103, paired orientations, exchange at 8192, another
8192 ticks. Score the first 256 after exchange separately. Fit readers
on independent histories, select by the original port at encoding.

### Follow-up prediction after the mismatch

The independent signs nearly tied live after exchange (.591 vs .590 at
16), but kept pulse phase, geometry and the swap. Test whether a uniform
constant .5 in place of absolute activity also suffices. Chosen after
seeing .403 fast gain, implying roughly .48 pressure. Expect within .02
mean pulse R² at 16 after settling and within .2 fast capacity. This is
a descriptive control. Add fast lag 32 and split the transition at the
observed crossing. Retain the original windows and arms.

### A contact that pushes back

This is a fixed external replay into live recurrent tissue. Pandora
[sets up the trial](../../pandora/chorus_return.py) using Mendel
chorus.write and validated grow, with the original 600 points, 12
neighbours, noise .02, bias .3, recurrence 1.5 and 300 observed sites.
No new genome word. The [boundary](../../volumes/chorus_return.py)
is a supplied experimental law, not grown behaviour. No hive, action,
task signal or reader in the update. Each physical port projects across
the cloud. Local here means the receiving end of that projection, not
a spatial skin. Pressure is dimensionless, not a measured force.

At tick t, let L be the input load after today's sample and P the
site's pressure after incorporating |x(t−1)|. Both use the old
exponential update with rates 1−exp(−1/tau). Multiply the existing
projection coefficient by 1/(1+L+P) before summing the two drives.
Each site shares P across its two contacts. Increasing P reduces both.
Consequently **P cannot reverse their ordering**. The unchanged tick
182 in all adaptive arms follows from the design. This return can
change local sensitivity even between pulses. It cannot pick a port.

[Intervention](../../pandora/test_chorus_return.py) on a short twin
(seed 101, draw 2, length 512, Python indices). After 256 updates,
site 234 had the smallest absolute state, .000524. Set just that state
to 1, keep noise and the two samples identical. On the next tick its
gains fell from (.40968, .58881) to (.39976, .56854), its drive from
.13104 to .12858 and its state from .00555 to .00308. All other
gains and drives stayed identical. With pressure cut or its source
clamped to the original tape the intervention changed no gain or
drive. Recurrence can still carry the perturbation to neighbours.
The same tests regrow a board and restore JSON state (x, P, L) 65
ticks into an exchange. Given the remaining samples and innovations,
all 191 successive gains, drives and states matched exactly.

### How to replay

From the repository root with NumPy 2.5.4 and OPENBLAS_NUM_THREADS=1
run `python -m pandora.chorus_return` and
`python -m unittest pandora.test_chorus_return pandora.test_chorus_outer`.
[Rows](../../chorus-arrow/return.json) are in physical port order.
Means weight both orientations per seed equally. They share histories,
so there are three independent geometries. No failed seeds dropped.

Start both runs with the same physical absolute loads calibrated on
draw 3 for 4096 ticks, zero site state and zero pressure. Frozen keeps
those loads on the physical ports. Input continues updating them with
the return cut. Live adds pressure. Replay of live's absolute states
reproduced the entire recorded state sample and sensitivity trace on
all 12 runs. Mismatch substitutes a fresh live recording from draws
11 and 12 respectively, same board, phase and exchange but independent
signs and noise. Constant substitutes .5 every tick through the same
filter. All arms receive identical draws 1 (fit) and 2 (test) and
identical innovations for each comparison. Unlike the earlier 9000-tick
experiment, use expected unit stream powers to normalize projection
RMS to .6 before attenuation, avoiding future information. Compare
within this rerun.

Refit ridge readers per arm and orientation on draw 1, excluding
the first 1024 ticks of each half. At test time use the reader for
the port assignment at the target tick, even across the exchange.
This grants the observer switch timing. Fast capacity sums squared
correlations at delays 1–20. Pulse correlations include silence.
Sign accuracy grants event timing. Crossing has only 16 events per
pair and lag, settled windows have 448. Short windows can inflate
squared correlations. Compare arms within a window.

### What survived the exchange

Means on draw 2. Columns 16 and 32 are squared correlations, signs
are percentages. Crossing covers ticks 1–256 after the switch, settled
covers 1025–8192. Full rows include the intervening 768 ticks.

| Window | Return | Fast sum | Fast 16 | Fast 32 | Pulse 16 | Pulse 32 | Sign 16 | Sign 32 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Crossing | Frozen | 12.04 | .202 | .003 | .159 | .039 | 86.5 | 60.4 |
| Crossing | Input | 11.55 | .205 | .004 | .198 | .034 | 91.7 | 67.7 |
| Crossing | Live | 12.77 | .312 | .011 | .348 | .046 | 97.9 | 66.7 |
| Crossing | Mismatch | 12.76 | .312 | .010 | .356 | .049 | 97.9 | 66.7 |
| Crossing | Constant | 12.84 | .317 | .012 | .348 | .048 | 99.0 | 70.8 |
| Settled | Frozen | 12.24 | .227 | .001 | .170 | .001 | 85.7 | 51.3 |
| Settled | Input | 11.61 | .215 | .002 | .548 | .026 | 99.4 | 59.9 |
| Settled | Live | 12.53 | .299 | .008 | .590 | .058 | 99.96 | 66.4 |
| Settled | Mismatch | 12.53 | .298 | .008 | .591 | .058 | 99.96 | 66.0 |
| Settled | Constant | 12.60 | .304 | .009 | .594 | .059 | 99.9 | 67.0 |

Before exchange pulse 16 averaged .538 frozen, .535 input and .587
live. The frozen port kept favouring what became fast. Live pulse 16
went through .328 on ticks 1–181, .413 on 182–256 (only four events
per run), and .560 on 257–1024. The gain crossing preceded recovery.
Settled fast and pulse gains averaged .403 and .578 live versus .500
and .800 input. Across scored live windows gains stayed within
.334–.746. Settled drive RMS fell from .398 input to .299 live,
state RMS from .577 to .568 and the fraction above .99 in magnitude
from .75% to .32%. This checks saturation and bounded operation over
these runs only.

Live beat input after settling in all six pairs on fast sum and pulse
32, but only four on pulse 16. Against mismatch it won four, three
and two respectively. The timing prediction failed. Even the constant
met both follow-up tolerances. A simple reduction of drive suffices
to reproduce the average benefits here. No equivalence test, useful
memory specific to the return, or selective attention established.
Next try changing pulse spacing unexpectedly while holding the tape
on its old schedule. Keep the constant comparator.

[Independent verification lead](../../debt/pool/2026-12-17-chorus-contact-pressure-changes-gain-but.md).
