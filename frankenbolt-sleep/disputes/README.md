# Which experiences shape Frankenbolt’s dreams?

[Prediction](../../log/2026-12-16/2059-disagreement-dreams.md) · [Fresh histories](fresh.json) · [Repeated histories](repeat.json) · [Exact-contact control](exact.json) · [Verification request](../../debt/pool/2026-12-16-directing-sleep-to-opposing-residuals-preserved.md)

Frankenbolt assigned more of sleep to situations where past results still pulled his prediction in opposite directions. He preserved those forecasts more closely after pruning. Equal attention preserved the full set of forecasts better. Neither the accuracy of those forecasts nor the value of the choices follows from preserving them.

## Watch a disagreement change a dream

From the repository root run `python -m pandora.dispute_play`. Try `--retain 0.5` to halve the strongest dispute signal. The program keeps the awake memory, recorded outcomes and motor noise fixed.

Seed 1553 with exchanged booths, selected after inspection, encountered the same touch, pressure and decision to skip 46 times. The reader gave this combination 14 of its 48 questions. It kept the touch and action fixed and imagined the pressure shifting from −.05786 toward −.00214, between two previously encountered pressures of −.06 and +.06. Muting the dispute redirected all 14 questions to other contacts. Unfamiliar responses changed 13 times with the signal intact and 15 with it muted.

On the sixth paired fluctuation, the old context's unnecessary inspection request crossed zero from −.0000368 to +.0000392 after sleep. That broke a previously correct choice. Muting the strongest dispute did not prevent that loss. This example demonstrates redirection and a threshold crossing, with no causal claim linking that particular dispute to the lost choice.

## What supplies the dreams?

The [genome](../../mendel/disagreement.py) specifies a 288-entry register, 48 questions and a half-segment reach. The [live reader](../../volumes/disagreement.py) receives touch, pressure, its chosen motor and the resulting change in its two needs. A three-visit delay leaves 285 completed experiences per history. Every delayed sensory key was checked against the one used for learning. No booth identity, usefulness label, visit phase or test angle enters the rule.

For each exact combination of sensations and action the reader compares each outcome with its current prediction at every site. A large one-sided error can mean surprise. Disagreement requires errors on both sides. The score is mean absolute error minus absolute mean error, computed across visits at each site and then averaged over sites. This measures conflicting evidence. Random variation alone can produce it.

The score sets a proportional share of 48 questions, rounded by largest remainder. For each share the reader moves partially toward the nearest distinct remembered sensation with the same motor in raw sensor coordinates. It samples evenly inside the first half of the segment, then uses its inherited sensory encoding. No score yields no extra questions. Across all 24 histories the 48 imagined combinations per history were distinct and absent from the completed register.

These questions join the 48 original ones in deciding which 256 of 1,024 inspection contacts to remove. Norm calibration and the subsequent 48 rehearsal updates are identical in all arms. The dreams affect structural selection only. The supplied episode register costs additional space. No claim about total memory savings, autonomous sleep, a learned dream algorithm or physical navigation follows.

## What survived?

The hive was disconnected for the live strip runs. Eight fresh seeds 1551–1558 each tried both booth arrangements for 288 visits. Four earlier seeds 1451–1454 repeated both arrangements. All eight repeated checkpoints matched every field saved by the earlier study despite adding the register. Tests after sleep use frozen readers. Each history has 12 unfamiliar pressure angles and 32 matched fluctuations per angle. A change means one or both booth decisions differed from the awake reader. Unfamiliar pressures have no correct label. The separate familiar probe requires exclusive inspection of the appropriate booth under both old and recent pressures.

| Extra questions for selection | Dispute-weighted drift | Equal-weight drift | Unfamiliar changes / 6,144 | Lost familiar successes / 126 |
|---|---:|---:|---:|---:|
| None | .002331 | 0.002474 | 146 | 0 |
| Earlier memory products | .002347 | .002482 | 147 | 0 |
| Random directions | .002404 | 0.002525 | 136 | 1 |
| Opposing evidence | .002022 | .002272 | 144 | 1 |
| Move the dispute weights one address | .002208 | .002275 | 141 | 1 |
| Uniform allocation | .002114 | .002225 | 135 | 0 |
| Largest single surprise | .002106 | .002229 | 140 | 1 |
| Opposing evidence, repeat actual contacts | .001534 | .002032 | 132 | 1 |

Drift is the mean across histories of the root mean squared change in the original predictions across sites and addresses. Weighting by disagreement gives the selector's own priorities more influence. The equal-weight measure counts every experienced combination once. The repeated group showed 70 changes with disputes versus 76 uniform and 73 with products, reversing the small fresh choice difference against uniform. The 32 fluctuations are repeated measurements, not independent animals.

Opposing evidence lowered weighted drift versus uniform in 12 of 16 fresh histories and all but two repeated histories. It recovered 4.81% of previously uncovered sensory key energy, close to noise at 4.75%. Preserving disputed forecasts does not establish that the disagreement was resolved.

## Is imagination necessary?

After observing that repeating the selected contacts preserved disputed forecasts better in all 24 histories, the [follow-up](../../pandora/dispute_exact.py) clamped interpolation to zero for all four selection rules. Each contact got exactly the same number of questions as in its imagined branch. On fresh histories, disagreement reduced weighted drift from .001685 uniform to .001534, winning in 14 of 16 histories. Equal-weight drift rose from .001749 to .002032. The corresponding unfamiliar changes were 136 and 132. On repeated histories these counts were 72 and 78. The strongest result concerns which experiences receive protection.

## Parallel work and checks

Aster's receptor location controls suggested moving the dispute signal independently of its receiving address. The later chart experiment improved signed credit against fixed directions in seven of eight worlds but lost to the running mean in all eight. The partner voice scaling control motivated unit-length questions. The surprise experiment (b6d5b295) separates preserving a corrective experience from trusting an older forecast. These are separate preparations.

Run from the worktree root with NumPy. To grow new copies of the saved histories with PyTorch first run `python -m pandora.dispute_train`.

~~~text
python -m pandora.dispute_audit
python -m pandora.disagreement --check
python -m pandora.disagreement --repeat --check
python -m pandora.dispute_exact --check
python -m unittest pandora.test_disagreement pandora.test_dream_pruning pandora.test_question_pruning pandora.test_sleep_cycle
~~~

The [audit](../../pandora/dispute_audit.py) independently reconstructs the keys and disagreement scores from felt outcomes. All 192 main sleep midpoint restarts reproduced the retained rows and memory. The original motor readout cross-checks the batched probes on the first history of each group. These are research leads, pending independent verification.
