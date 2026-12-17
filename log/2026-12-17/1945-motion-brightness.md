## 2026-12-17 19:45 - Does a brighter scene impersonate faster motion? #443

Prediction before replay, codex:einstein443 at c1da37ff. Lookup for retinal
motion brightness returned no shelf job. Oppenheimer's unequal-pitch
eye failed 0/3 (12-08 12:31). Use the still-image bands in
vision/moire_gain.py instead and the activity denominator from
fly/rhythm_handoff/shift/gain.py. The 23:19 log shows divisive gain
helped synthetic reconstruction. Test displacement itself.

Expect spot strength to change retinal gain and a contrast term to help.
Drum activity may absorb real speed changes. Compare scalar, division,
contrast alone and all bands with matched training and unseen scenes.
Reject useful correction if speed error fails to fall or the fast-minus-
slow response collapses. Include additive brightness and both directions.

### Fixed-input lead

Run `python -B vision/brightness443.py` from the root, with VEYE unset.
[Code](../../vision/brightness443.py) and [per-seed results](../../vision/brightness443.json).
A scene supplies both signs, two speeds and rest, each at four light
settings. There are 64 training and 64 fresh scenes per reader (world
seeds 44301 and 44302), shared across three frozen starts. Within each
reader that gives 1,280 fresh conditions per start, 512 matched fast/slow
pairs. Do not count repetitions across starts as more scenes.

Retinal starts 1/2/3 see a single Gaussian with random phase and width.
Speed is 0.03 or 0.06 columns/tick. Compare spot strengths 0.24 and
0.63 at floor zero. Separately compare backgrounds 0 and 0.15 at
strength 0.4. Drum starts 1/5/7 see mixed textures at 2x density,
geometry seed 443, 55 noiseless ticks, last 40 averaged, no self-turn.
Speeds are 0.1 and 0.2. Compare texture gains 0.15 and 0.4 at floor
0.45, then floors 0.3 and 0.6 at gain 0.22. Drum clipping can also
change contrast. Only the retinal offset pair is guaranteed unclipped.

All arms fit response divided by signed speed on moving training rows,
then divide the same frozen output by predicted gain (minimum 25% of
training mean). Scalar is constant. Activity uses a nonnegative affine
denominator on ring encoding energy or mean squared drum lamina output.
The nonnegative retinal slope hit zero. Contrast uses still-image
standard deviation. Moire adds four band shares. Both use a stationary
preview. These are matched supervised calibration tools at the motion
port. They adapt the other reader's operation, without retraining either
eye or replicating the original reconstruction or closed-loop objectives.

Mean absolute speed error includes rest. Gaps are mean absolute paired
changes at fixed nonzero speed. Slope is the direction-adjusted change
divided by the true speed increment. Ordered counts strictly positive
changes. Values below average the three seeds equally.

| Eye and gain | Error | Strength gap | Floor gap | Slope | Ordered |
|---|---:|---:|---:|---:|---:|
| Ring scalar or activity | .01281 | .02203 | .03782 | .983 | 100% |
| Ring contrast | .01199 | .00760 | .03883 | .995 | 100% |
| Ring moire | .01117 | .00648 | .04844 | 1.005 | 100% |
| Drum scalar | .14546 | .17981 | .07743 | 1.249 | 92.8% |
| Drum activity | .13928 | .14395 | .08354 | .760 | 86.1% |
| Drum contrast | .19408 | .18689 | .14242 | 1.179 | 92.8% |
| Drum moire | .19361 | .18935 | .15148 | 1.143 | 92.8% |

At +.06, ring moire gave .06177 and .06091 for faint and bright spots,
yet .09167 and .02705 across backgrounds. Centering cancels an additive
constant. The largest feature difference was 4.81e-8 while the raw
mean absolute response difference across moving trials was .0291-.0304.
The denominator has no reliable evidence for that offset. Contrast alone
supplied most of the strength improvement. The added background is
outside the single-spot training generator of the frozen eye.

Drum division narrowed the strength gap but lost speed ordering on all
three starts. Error fell only on seed 1. At rest mean absolute false
speed rose from .11304 to .13720. No shared replacement recommended.
The next discriminating input is absolute mean light alongside the same
centered features. Check unseen backgrounds before trying live pursuit.
