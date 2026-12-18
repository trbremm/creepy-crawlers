# Can the Kraken anticipate how a disturbance spreads?

Prediction before running, lab #357, codex:einstein-map at 483f33621.
After exposure to brief root joint velocity changes, expect learned forecasts
to reduce error versus persistence on the disturbed joint after 20 ms.
The shared body should beat the predictor's local receptive field to distant
joints. Credit for navigating the map requires lower paired effect error than
persistence AND wrong-neighbour wiring on other lobes at 20, 40 and 80 ms
on each of three layouts, without a new observation. Also inspect 160 ms
and let the animal sample once more after 20 ms to test recovery.

Lookup yielded no direct arrival lesson. Pandora's firefly lead suggests
paired perturbations but supplies no Kraken predictor. Reuse 2116-kraken-clock,
its Oppenheimer handoff and original free.js, forecast.js and Mendel rhythm-v1
reader. Test all eight source addresses in matched copies. The map stays in
the evaluator. No target, clock lag, source label or forecast injected into
the swimmer. No change to its geometry or genome.

## Initial result and follow-up prediction

On 144 pairs all 720 lobe readings beyond one hop changed above .001
by 20 ms. Forecast difference there was exactly zero. Even the source missed
the one-step bar (.09732 MSE vs .07324 persistence). Others pooled .01546
vs .001102. A fresh observation did not fix the pooled error.
Before the next run, predict a nonzero far forecast with all seven other
speed receptors in reach, but not necessarily a lower error. The second rival
is iterated one-step feedback. Compare direct delayed credit at each horizon
against rollout. Keep developmental observations matched. Use a shadow bank
with no motor vote. Inspect each 2 ms body substep and a command replay
to isolate the physical pathway. Keep first results, thresholds and scoring.

## Second result and last discriminator

The seven-input shadow made far forecasts but at 20 ms its far MSE rose
to .016494 versus .000907 persistence. The wrong-address control initially
produced nonfinite values from negative remainder indexing. Repaired the wrap,
added finite assertions and reran all three. No rejected scores retained.
Even replaying unperturbed commands gave far responses by 2 ms at 1e-9.

Can a stable response be recovered at all? Predict that averaging paired
responses from two layouts at 12 s will beat persistence on the held-out
layout at 18 and 24 s for the 20 ms other-lobe effect. Require improvement
over address permutation and a pooled other-joint mean too. Compare exact
addresses with directed offsets modulo eight. This external positive control
gets the matched counterfactual, kick and clock by construction. No animal
receives it. Use negative training kicks only and positive test kicks only.

## Method and evidence

    python -m pandora.kraken_arrivals kraken/results/arrival-v1
    python -m pandora.kraken_arrivals kraken/results/arrival-v1 extra
    python kraken/arrival_report.py kraken/results/arrival-v1
    python kraken/arrival_extra.py kraken/results/arrival-v1
    python kraken/arrival_map.py kraken/results/arrival-v1

[Map](../../kraken/results/arrival-v1/map.svg) and [external comparison](../../kraken/results/arrival-v1/held.json).
Node 22.17, Python 3.13, NumPy. PNG is an Edge rendering of the SVG at
1280 by 570. The first chart shows counts at the first 2 ms sample,
the second mean paired speed changes at 20 ms for positive kicks. Blank
diagonals exclude the source. The last chart uses the held-out protocol below.

* Same validated rhythm-v1 genotype in three moving bodies, seeds 11, 29,
  47 with food angles 0, .37, -.29. Layout and seed covary. At 50 Hz,
  give a pseudorandom arm a signed .6 rad/s increment at its root hinge
  every 12 steps, 100 kicks over 24 s. The volume learns online. No
  rehearsal of test amplitudes. Inputs are supplied velocity changes,
  not force pulses. No new sensors on the original. No jet or network.
* Restore the state after 600, 900 and 1200 steps. Freeze forecast and
  reward contact weights, disable rhythm exploration and writes. Other
  state, including material and sensory adaptation, keeps evolving. Test
  +.9 and -.9 at each of eight joints and compare to no increment, from
  exactly the same state. 144 pairs, reused snapshots and shared shams,
  not independent animals. Verify unchanged training state, identical
  sham replays, one repeated perturbed branch per snapshot and unchanged
  speed forecast weights. Compressed JSON contains numeric differences.
* At time zero, only the injected velocity differs. At the end of each
  2 ms physics step measure all eight root velocities. Repeat the first
  20 ms with the sham command, preserving the motion-dependent physics.
  Monitor native command and cortical changes when computed at the
  beginning of each 20 ms step. This differs from the endpoint labels
  and neural perturbation in 2116. In report.json the speed arrays are
  sampled at 20 ms spacing. In comparison.json hist bins are 2,4,...,20
  ms then missed. Timings are first detectable changes at sample resolution.
* Forecast port 16 predicts root speed. Subtract the sham forecast from
  the perturbed one, then compare with the measured paired change on
  the same joint at the requested horizon. Persistence carries the
  current paired difference forward. Wrong swaps adjacent inputs to
  +/-3 while retaining the local port. Local removes neighbor weights.
  Compare now and with one fresh sample after 20 ms. At one step copied
  forecasts match live values exactly. Longer rollouts feed each next
  forecast back on copies only. Never claim these as autonomous plans.
* Extra uses the same developmental streams. Mendel validates two
  read-only banks with ring or full reach. Each cell has the same
  three local deltas, learning rates from the live glands and normalized
  update. Direct heads store a pending prediction and input trace until
  its observation arrives 1, 2, 4 or 8 ticks later. Wrong multiplies
  lateral offsets by three modulo eight only at readout. No predictions,
  future samples or observer labels return to the animal. Ring one-step
  weights match live at every training step, ring rollouts match all
  original pairs. Full adds parameters and changes normalization too.

## What changed when

All 1,008 other-joint measurements differed above 1e-9 rad/s by the
first 2 ms sample, including 720 beyond direct forecast reach. The same
count held for replayed commands. At .001 all but one passed. At .01,
197/288, 109/288, 39/288 and 0/144 passed at one through four gaps.
34 never crossed .01 during the first 20 ms. A response at numerical
precision and a sizeable effect have different maps. The common mass
matrix allows motion to couple within a solver step. No evidence of
a continuous propagation speed, physical curvature or a universal cone.

Mean squared paired error over other joints in (rad/s)^2, from onset.

| ms | Persistence | Native rule rolled | Ring direct | Full direct | Full rolled |
|---:|---:|---:|---:|---:|---:|
|20|.001102|.01546|.01546|.01774|.01774|
|40|.001348|.003812|.008194|.01517|.005289|
|80|.001198|.007718|.005201|.01263|.007656|
|160|.000689|.002994|.007913|.01795|.002749|

At 20 ms the native predictor cannot yet distinguish any far joint
across a pair. It also overreacts to immediate neighbors. After taking
another look, other-joint next-step MSE was .001138 versus .00001735
persistence. Full access reduced pooled source-joint error to .05129
but wrong lateral addresses give the same source score at onset.
Neither wider reach nor direct delayed credit passed the remote gate.

## What could be predicted externally

In each leave-one-layout-out fold take only the 12 s negative kicks of
the other two layouts. Average the paired response at each time and
reverse sign. Test only positive kicks at 18 and 24 s on the held-out
layout. Exclude source. The address control multiplies receiver offset
by three around the ring. The ring model pools equal directed offsets,
the common model pools all non-source joints. RMSE in mrad/s across folds.

| ms | No effect | Common | Offset | Wrong | Joint pair |
|---:|---:|---:|---:|---:|---:|
|20|32.42|12.42|11.16|16.12|3.75|
|40|35.58|13.32|12.02|17.17|4.89|
|80|33.20|12.51|11.45|15.79|5.57|
|160|24.44|11.68|11.22|14.16|8.48|

Joint pair wins against all four comparisons in all 12 fold-horizons.
An externally measured signed response contains information beyond the
ring offset. Paired shams isolate the disturbance from ongoing swimming.
That subtraction and the known source, time and sign are major aids.
The folds separate fitting and testing, but the diagnostic was chosen
after observing failures on the same corpus. It is exploratory. The
animal did not learn or navigate the map. No task reward was tested.

Next comparison on fresh phases and bodies: can a small self-generated
probe and its own pre-probe forecast provide the missing baseline?
Compare matched passive motion, random timing and a cut of the action
copy. Keep the paired external map as an evaluator only.

Replay from the final source in a fresh temporary output directory matched
all ten generated files byte for byte after decompressing the six archives.
Pandora growth replay, lookup, pool and the 404-page site build passed.
Edge showed contact change .018 before and .000 after the exploration-only
restart, and the link opened the journal. Only copy changed on the site.
