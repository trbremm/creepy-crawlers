## 2026-12-17 08:49 — Outer seams?

Prediction before running at 0cdb233a. Intervenability. Lookup "chorus seam
strain" found no matching part. "plastic seam" found L218. Borrow the
exponential load from volumes/seams.mjs but replace bend contrast and
polarity with independent absolute input load and reciprocal transmission
1/(1+load). No access even to the other port. L233 supplies the half-fast
control and L164 suggests refitting each reader. Use the pulse-axis flat
board, seeds 91–93, both physical assignments. From rest, accumulate over
4096 separate calibration ticks with time constant 256, freeze before fit.
Unit fast signs should settle near .5 transmission and intermittent fours
near .8. This supplies a preference for lower mean absolute input. Squared
load should largely erase it. Predict absolute improves fast capacity and
16-tick pulse R² over fixed and exchanged gains in each pairing. Withdraw
joint success if either fails. Expect weaker recovery at 32 than manual
half-fast. Include equal attenuation at matched drive power to isolate
balance. Score both delays including sign with known timing.

### What the seam supplied

[Local code](../../volumes/chorus_outer.py) stores one load per physical
inlet before projection. Add (1−exp(−1/256)) times the difference between
absolute raw sample and current load each tick. Only this smoothing step
comes from [the bond law](../../volumes/seams.mjs). I supplied magnitude
as a strain proxy, time constant, unit scale, reciprocal gain and freeze
time. No mechanical measurement, neighbour contrast or polarity latch.
Signs cannot affect the answer. Mean magnitudes are 1 and .25 while
both mean squares are 1. At the final pulse its load was .2574 and 15
quiet ticks later .2427, hence gain .805. Fast gain was .500. Squaring
instead gives .500 and .507 at that phase.

Gains followed the streams on reversing physical projection rows and
restarting calibration. A [continuous swap](../../pandora/test_chorus_outer.py)
retained old loads and reversed gain order on tick 182 after the switch,
through tick 4096. No receiver was scored during that transient.

### What the receiver got

Run `python -m pandora.chorus_outer` and `python -m unittest pandora.test_chorus_outer`
with NumPy 2.5.4 and OPENBLAS_NUM_THREADS=1. Pandora uses Mendel
chorus.write/grow and the [prior recipe](0824-pulse-axis.md). Flat 600
points, 300 read, gain 1.5, noise .02, bias .3. Signal draw 3 calibrates.
Draws 1 and 2 start from zero for 9000 ticks each, fit then test with
frozen gains. Refit ridge readers per condition. No feedback. Replaying
fixed and manual on 81–83 reproduced fast, both pulse R² and 16-tick
sign counts exactly. [Fresh rows](../../chorus-arrow/outer.json) give
physical loads in port order and gains in fast, pulse order. Means over
three seeds each in two paired orientations. Fast sums R² at 1–20 ticks.
Pulse R² includes silence. Sign uses 542 known events per run.

| Inlet | Fast | R² 16 | R² 32 | Sign 16 | Sign 32 |
|---|---:|---:|---:|---:|---:|
| Fixed | 9.90 | .154 | .001 | 79.2% | 51.1% |
| Manual half-fast | 10.73 | .600 | .065 | 99.3% | 66.3% |
| Absolute load | 11.30 | .553 | .064 | 99.1% | 65.6% |
| Exchange absolute gains | 11.85 | .154 | .008 | 83.4% | 54.0% |
| Common .670 | 11.51 | .317 | .024 | 94.1% | 58.5% |
| Squared load | 12.50 | .414 | .048 | 97.5% | 64.6% |

Absolute beat fixed throughout. The stronger prediction failed in every
pair. Exchanging gains or matching their raw mean square with a common
gain improved fast recall and cost pulse recovery. The match is before
projection, so spatial drive power can still differ. Simply quieting both
helps substantially. Manual always beat absolute at 16 on R² and lost on
fast. At 32 they split three each. Seed 91 alone went from .006 to .151
at 32 on reversing physical assignment with unchanged stream gains.

This is a fixed replay lead. No task value, pulse clock or preferred ratio
was learned. The rule cannot tell two streams with identical magnitude
histories apart even if only one matters. Try changing pulse spacing
while holding mean absolute input fixed.
