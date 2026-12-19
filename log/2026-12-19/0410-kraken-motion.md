# Does pressure feedback help a disturbed swimmer recover?

Precommit #833 on f4e0db62b. Reuse L231, the original order-two
free swimmers, moire_tank, gain .18 and scale 7. The earlier shifted
replay sometimes swam farther. No suitable Pandora growth case.
Prediction: live feedback changes movement but need not reduce
deviation from the undisturbed path. At tick 180 fork the same
body, add opposite horizontal velocities of 0.30. Reserve opposite
angular velocities of 0.65 for the second panel. No tuning. Use
240 more ticks. Compare live and opposite-kick replay with identical
aggregate sensory commands across the sign pair. Replaying a tape
on its own kick must reproduce the original run exactly. Also replay
the undisturbed tape for a conventional open-loop reference.

Primary measure is mean distance from undisturbed mass center over
the last 60 ticks. Require lower sign-averaged error versus crossed
tape for each of the three bodies in both panels before claiming
robust recovery. Report terminal drift, angular error, work and
path length separately. Evaluate action at the mantle only. Replay
intervenes at its eye terminals. No return objective was trained.

## Method and replay

Run from the root with Node 22 and Python 3, offline.

    foreach ($i in 0..2) { node kraken/k19_motion.mjs kraken/results/moire-v1 $i kraken/results/k19 }
    python -B -S kraken/k19_motion.py
    python -B -S -m unittest kraken.k19_motion_test

The [earlier swimmer](../2026-12-18/2238-kraken-moire-loop.md)
uses body pose in a supplied spatial field. Arm strain contributes
to pressure. The frozen Voice fringe drives eight sensory terminals.
The live mantle always controls the arms, with jet disabled, no
food or external pull. Each disturbance is a single addition to
mantle velocity at the fork. Nothing steers the return.

Each body supplies one positive and one negative trace per panel.
Exchange the complete 240-tick eye sequences between the signs.
SHA-256 equality checks every exchange. All six panels had distinct
positive, negative and neutral command hashes. The neutral control
uses the uninterrupted reference commands for both signs and is
not budget matched. The mantle retains other live feedback in every
condition. Arm work integrates absolute actuator power in the
simulator. It may change even with identical command budgets.

The first script assumed a saved movie for every pupil. Only body
zero has one. Regenerate all 900 steps and compare the archived
scores for all three and the full movie for zero. The first
continuation check compared local tick 0 with original 180.
Adding the 180-tick origin to the frame index restored exact
agreement through the sampled continuation. All same-kick replays
matched the entire recorded trace. A second complete run reproduced
all three output files byte for byte. Three audit tests include a
broken tape exchange and altered work. Growth check passed 43 tests.

## Results

36 scored trajectories plus restart and identity controls. Each
entry averages the two signs. Lower late position error is better.

|Disturbance|Body|Live|Crossed|Neutral|
|---|---:|---:|---:|---:|
|Horizontal|0|.27778|.51332|.30529|
|Horizontal|1|.28799|.31390|.28894|
|Horizontal|2|.29751|.28240|.35894|
|Turn|0|.22368|.18237|.04064|
|Turn|1|.16236|.15246|.05466|
|Turn|2|.11997|.15871|.08682|

|Panel|Arm|Late error|End error|Late angle error rad|Path|Work|
|---|---|---:|---:|---:|---:|---:|
|Horizontal|Live|.28776|.28053|.10705|.45799|733.69|
|Horizontal|Crossed|.36987|.37529|.10272|.49576|735.32|
|Horizontal|Neutral|.31772|.32428|.02440|.44795|716.42|
|Turn|Live|.16867|.18008|.18826|.35160|761.51|
|Turn|Crossed|.16451|.16990|.25658|.34622|761.52|
|Turn|Neutral|.06071|.06771|.20216|.30928|715.91|

Live won two of three horizontal comparisons. On the reserved turn
only body two won, and neutral beat live on position in all three.
Angular deviation improved on average versus crossed after turning
even while position worsened. More travel cannot settle recovery.
The robust recovery criterion failed. These are three related
simulated swimmers and one perturbation time. The undisturbed path
is an external reference, not a goal the animal learned to pursue.

## Overnight handoff

Proceed to #834. Keep both this failure and #832's 17 cancellations
out of 34 double openings. The reach and swimming pupils use different
orders and different coupling. No causal link between their failures
has been tested. Consider testing whether the supplied sum erases
evidence before the mantle could act on it. Keep #846 behind #835.
The receiver relocation failure still blocks anatomical transfer.

Six scheduled checks complete on local runtimes, three pending. Zero
GPT-free passes among nine assignments. Codex assisted all including
coordination. Other help and turns unknown. The check passed by
resolving the question even though robust recovery failed. Independent
verification remains open.

## Earlier L231 evidence

- [2235 the kraken through pandora its own balance](../2026-12-16/2235-the-kraken-through-pandora-its-own-balance.md)
- [0057 kraken moving arms](../2026-12-17/0057-kraken-moving-arms.md)
- [0112 kraken pulse](../2026-12-17/0112-kraken-pulse.md)
- [0122 kraken stroke](../2026-12-17/0122-kraken-stroke.md)
- [0226 kraken effort](../2026-12-17/0226-kraken-effort.md)
- [0323 kraken touch](../2026-12-17/0323-kraken-touch.md)
- [0431 kraken lateral](../2026-12-17/0431-kraken-lateral.md)
- [0534 kraken phase](../2026-12-17/0534-kraken-phase.md)
- [0629 kraken return](../2026-12-17/0629-kraken-return.md)
- [0807 kraken nudge](../2026-12-17/0807-kraken-nudge.md)
- [0816 kraken relative phase](../2026-12-17/0816-kraken-relative-phase.md)
- [0844 kraken two tips](../2026-12-17/0844-kraken-two-tips.md)
- [1116 kraken cell trace](../2026-12-17/1116-kraken-cell-trace.md)
- [1140 kraken recovery](../2026-12-17/1140-kraken-recovery.md)
- [1205 kraken forecast](../2026-12-17/1205-kraken-forecast.md)
- [1216 kraken glands](../2026-12-17/1216-kraken-glands.md)
- [1224 kraken river](../2026-12-17/1224-kraken-river.md)
- [1244 cajal swim](../2026-12-17/1244-cajal-swim.md)
- [1415 kraken reward](../2026-12-17/1415-kraken-reward.md)
- [1425 kraken satisfaction](../2026-12-17/1425-kraken-satisfaction.md)
- [1435 kraken curiosity](../2026-12-17/1435-kraken-curiosity.md)
- [1848 kraken active](../2026-12-18/1848-kraken-active.md)
- [2031 kraken material](../2026-12-18/2031-kraken-material.md)
- [2049 kraken rhythm](../2026-12-18/2049-kraken-rhythm.md)
- [2115 kraken touch memory](../2026-12-18/2115-kraken-touch-memory.md)
- [1234 cajal kraken](../2026-12-17/1234-cajal-kraken.md)
- [2125 kraken routes](../2026-12-18/2125-kraken-routes.md)
- [2148 kraken spread](../2026-12-18/2148-kraken-spread.md)
- [2202 kraken earned look](../2026-12-18/2202-kraken-earned-look.md)
- [2238 kraken moire loop](../2026-12-18/2238-kraken-moire-loop.md)
- [0141 kraken night](../2026-12-19/0141-kraken-night.md)
- [0211 kraken boundary](../2026-12-19/0211-kraken-boundary.md)
- [0242 kraken offsets](../2026-12-19/0242-kraken-offsets.md)
- [0311 kraken join](../2026-12-19/0311-kraken-join.md)
- [0340 kraken value](../2026-12-19/0340-kraken-value.md)
