# How long can a write matter?

[Prediction](../log/2026-12-16/1857-aster-resonance.md) · [Genome](genome.json) · [Live mechanism](../volumes/aster_resonance.mjs) · [Independent replay](../pandora/aster_resonance.mjs) · [Results](results.json) · [Trial records](trials.json)

In [world 701](life701.json) search for the wake at 8.8 s born at 3.1 s. The harmonic similarity was .986. With all subsequent input and write gains fixed, omitting that write raised projected mean squared error from .002826 to .006100. A trace from 1.0 s returned at 8.9 s and slightly increased error. A longer delay can bring back a misleading memory too.

## What was designed and what changed

[Mendel](../mendel/aster_resonance.py) extends the validated two-gland timing genome. [Pandora](../pandora/aster_resonance.py) runs 16 fresh 24 s shoebox worlds, seeds 701–716. The volume still makes the first move. Only the credit trace sleeps. The ordinary oriented memory continues supplying forecasts throughout.

Each write leaves a phase eligibility tag, its 107 signed amplitudes and a five-component direction. Similarity is the normalized dot product of the original and current angular harmonic keys for delivered roll relative to previous velocity. A trace must first fall below .35 similarity, then reach .85. It wakes once. These thresholds and features are supplied. No elapsed delay is required. Each intervening write contracts the old direction by its actual rank-one update. At return, project the surviving difference onto the new key and subtract it to measure the error without that write. Independent replay checked all 3,553 omissions to 1e-10. This comparison fixes later sensory history, read gains and write schedules. It cannot say where an unaltered sibling would have travelled.

The signed error improvement divided by summed errors plus a floor trains the original write window via the dormant tag. Each life also learns a curve relating log age to absolute normalized effect using nearby returns, smoothed toward the running mean. The local estimate divided by the mean, capped at two, weights the phase update. Events arriving together use the same prior history. The supplied 512 slots never filled. 271 of 3,824 traces had no return before their lives ended. No physical deployment.

## Tests

Median return age 1.1 s, maximum 17.1 s. Only 21 returns reached 8 s. Freeze a copy of the curve at 12 s and predict the magnitude of later effects. Mean squared error averaged across worlds was .03060 versus .02996 for the pooled prediction. Age won 5/16. This did not establish a useful learned time horizon.

| Feedback | Forecast RMSE on resonant packets | Mean longest powered stall in own twin |
|---|---:|---:|
| Resonance with age weighting | .072671 | 1.263 s |
| Resonance with equal weight | .072685 | 1.244 s |
| Seven ticks regardless of content | .072865 | 1.225 s |
| Previous immediate learner | .074304 | .994 s |

The time-only control uses one fixed delay and does not match the return distribution. On the final 12 s, replaying only the experienced memory face with evenly distributed equal total gain beat the resonant schedule in 12/16 lives. Keep that control. Across all 16 the resonant schedule scored .09036 versus .08919 even and .09060 averaged over seven rotations.

## Follow-up observation

The [survival probe](survival.py) replayed the same 16 lives. Replace age with the RMS difference the surviving write makes to the present forecast, available before seeing the velocity outcome. Use the same log kernel, smoothing and midpoint split. [Scores](survival.json) averaged .02281, beating age in 15/16 and the pooled estimate in 15/16. This is post hoc and mechanically related to the loss difference. It predicts magnitude, without telling Aster whether a memory helps. It has no behavioural vote. Test that distinction on fresh worlds before promoting it.

## Reproduce from the root

~~~powershell
python -m pandora verify frankenbolt-aster-resonance
python -m frankenbolt-aster-resonance.survival
python -m unittest pandora.test_aster_resonance pandora.test_aster_timing pandora.test_aster_glands pandora.test_aster
~~~

For a fresh run pass the exact [request](request.json) to python -m pandora grow with --body Frankenbolt --test aster_resonance --out fresh-resonance. The main verifier includes a separate worker restart midway through world 701. The optional update hook in the previous timing core leaves its original one-step rule available. Its source receipt was refreshed after checking the pre-hook source hash.
