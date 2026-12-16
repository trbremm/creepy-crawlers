# How much does a memory matter, and for which question?

[Prediction](../log/2026-12-16/1932-aster-survival.md) · [Mendel](../mendel/aster_survival.py) · [Volume](../volumes/aster_survival.mjs) · [Pandora](../pandora/aster_survival.py) · [Independent omission audit](../pandora/aster_survival.mjs) · [Trials](trials.json) · [Means](results.json)

**In world 914, one memory corrected one answer and spoiled another.** At frame 226 remove just the write from frame 204. Hold all intervening sensations, gates and later writes' learning rates fixed. For each of two seams ask whether projected velocity exceeds the uncorrected motor forecast.

| Seam | Omit the write | Keep it | Observation |
|---|---|---|---|
| 95 | Yes | No | No |
| 82 | Yes | No | Yes |

The whole-field credit was positive (.148) and the multiplier reached its cap of 2. A single scalar cannot express those opposing effects. The [follow-up](questions.py) selects the seams most closely aligned with the two planar axes by absolute projection, before reading outcomes. The two questions are about signed changes relative to the motor baseline. We ignore signs within 1e-10 of zero. On 14 of 3,599 returns in seven worlds both binary answers flipped in opposing correctness directions. More broadly, on 1,539 returns one squared error improved while the other worsened (each change above 1e-10). [Examples by world](questions.json). These are correlated replay observations, selected after the main study. The questions have no behavioural vote.

## What reached the volume

No timestamp or age counter enters the return weighting. Its traces contain the phase tag, original key, surviving direction, amplitude and departure flag. The twin sends an event sequence. The adapter ignores packet timestamps and advances the inherited body solver on a fixed 100 ms grid. The underlying body still has oscillations, delays and temporal dynamics. The clock removal applies to assigning memory influence. Scrambling timestamps on fresh-worker restart reproduced the original tail and state. No robot or hive participated.

On return, each seam reads the difference the surviving write makes to its forecast before knowing the outcome. The RMS of these differences is the strength. The same kernel as in the age study now learns absolute normalized consequence against strength. Divide its local prediction by the pooled prediction with a floor and cap at two. This multiplier scales signed feedback to the moiré write receptor. Memory content is unchanged by the multiplier at that instant. The next phase update can affect later writes. The twin study has capacity for 512 traces. The longest run used 239.

## 16 fresh 24 s worlds, seeds 901–916

Every return passed an independent omission replay for both strength and error. The evaluator fit on the first half of each life and tested 1,965 later returns. Mean squared errors predicting absolute credit were .02186 for strength, .02969 for age and .02917 for the pooled mean. Strength beat each in 13/16 lives. Strength shares a mathematical component with absolute credit and cannot indicate its sign on its own.

| Return weighting | Forecast RMSE on equal-weight packets | Mean longest powered stall in own twin |
|---|---:|---:|
| Surviving strength | .073193 | 1.369 s |
| Equal | .073163 | 1.144 s |
| Reversed | .073098 | 1.350 s |
| Age | .073176 | 1.263 s |
| Immediate feedback | .072867 | 1.225 s |
| Steady writing | .071584 | 1.200 s |

Against equal weighting the new rule improved matched forecasts in 5/16. In the second half of its own histories it scored .08957, versus .08923 spreading the same gain evenly and .09002 averaging seven rotations. No overall control advantage. Keep as an experimental measure of influence. A fresh test could separate feedback by the question being answered, holding total influence constant.

## Reproduce from the root

~~~powershell
python -m pandora verify frankenbolt-aster-survival
python -m frankenbolt-aster-survival.questions
python -m unittest pandora.test_aster_survival pandora.test_aster_resonance pandora.test_aster_timing pandora.test_aster_glands pandora.test_aster
~~~

For a fresh study use the exact [request](request.json) with python -m pandora grow and --body Frankenbolt --test aster_survival --out fresh-survival. The question replay is separate from the main verifier.
