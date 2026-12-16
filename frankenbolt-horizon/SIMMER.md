# Ten patterns in the same medium

[Prediction](../log/2026-12-16/0000-simultaneous-thought.md) · [Recipe](../mendel/simmer_grids.py) · [Material](../volumes/simmer_grids.py) · [School](../pandora/simmer_grids.py) · [First run](simmer/results.json) · [Lateral propagation](simmer-spread/results.json) · [Shape audit](simmer_audit.py)

## One return in silence

Movement replay 153, sheet 8. After the initial displacement the pool received no new input. The sheet fell to 12.31% and then 1.96% of its initial RMS displacement at ticks 8 and 9. At tick 18 it reached 35.97%. Its signed cosine similarity to the original grid was .988. Replay from tick 9 with only sheet 9's outgoing contribution muted and the highest amplitude over those same 12 ticks was 18.17%. Elastic motion and momentum were preserved. Clearing resting deformation did not prevent this return. The example was selected after scoring.

## What we built

Each of the ten pairs of starter designs emits a full grid from the previous crossing operation. A source includes its own address and the outgoing neighbourhood. Initial grids are peak-normalized. The initial displacement is the only external excitation in the delayed run. Each sheet has a fixed support, local momentum, elastic displacement and a yielding rest position. Three restoring rates repeat across the ten sheets. At an overlapping address each cell is pulled toward the sheet mean. Strain over .30 shifts the local rest by .04 of the excess, capped at ±.35. Linear damping removes momentum. These are designed mechanics, with no scheduled replay of a pattern.

Every eight ticks the strongest unused address in the squared sum of signed fields proposes one trial. Eight additional distinct proposals follow five shared starts. An exhausted field falls back to the common random tie order (11 of 3,072 movement and 15 of 768 memory reads in the delayed lateral run). No feedback from these trials enters delayed dynamics. The fixed equal judge is applied afterwards. Immediate feedback injects a signed impulse based on each proposal's grade relative to the starting mean. This tests early evaluative feedback. Merely moving a final comparison in time would have no effect without a return path.

In the first run, motion was confined to a single address across sheets. A graded address was already ineligible. Immediate and delayed choices therefore matched. Preserve that negative control. The follow-up adds lateral springs of strength .025 along shared rows and columns on each sheet. Feedback now changed 362 of 384 movement sequences and 72 of 96 memory sequences. The follow-up uses the same archived starts.

## What counts as reactivation?

Measure the first qualifying return per sheet. Require prior relative RMS above .30, two ticks below .15 and a peak above .35 in the following 12 ticks. Replay the quiet checkpoint with identical displacement, momentum and plastic rest. First cut coupling. Then silence one outgoing sheet at a time while preserving the original spring coefficients. Multiple senders can matter. The counts below are sheet events in overlapping replays, not independent samples.

| Lateral run | Movement | Source memory |
|---|---:|---:|
| Sheets | 3840 | 960 |
| Returned | 369 | 130 |
| Return lost after cutting coupling | 277 | 102 |
| Also lost after muting at least one individual sender | 247 | 79 |
| Of those, signed cosine ≥ .80 at the return peak | 176 | 58 |
| Of those 247 and 79, required existing plastic rest with new writes disabled | 15 | 5 |
| Of those 15 and 5, signed cosine ≤ −.80 | 14 | 4 |

The signed comparison was added after the amplitude test. All 20 rest-dependent returns had negative cosine. None reached .80 with the original sign. Reversing the sign of one field leaves its isolated power unchanged and reverses its interference terms with the others. This is a property of the simulated response. It does not show semantic reversal, spontaneous thought or conscious recall. [All audited shapes](simmer-spread/shape.json)

## Does waiting help?

Mean held-out error in mm/s². Same first four draws per fold, 8 explorer lines, 12 movement worlds and three familiar memory lives. Frozen graph during simmering. The earlier recursive reference updates its graph and uniform samples unused addresses. Comparing timing within the lateral pool is the closer control.

| Method | Movement | Source memory |
|---|---:|---:|
| Starting five | 10.375 | 20.608 |
| Delayed, lateral | 9.707 | 20.276 |
| Immediate, lateral | 9.676 | 20.324 |
| Delayed, no plastic writes | 9.729 | 20.290 |
| Delayed, no coupling between sheets | 9.734 | 20.248 |
| Delayed, sum of powers | 9.758 | 20.245 |
| Earlier recursion | 9.651 | 20.321 |
| Uniform | 9.814 | 20.267 |

Neither domain passed the declared gate of beating immediate feedback and uniform together. Plastic writes slightly lowered both mean errors against elastic alone. A useful next test is to reverse a returning sheet while holding its power fixed and measure the next selected address. No physical deployment.

    python -m pandora verify frankenbolt-horizon/simmer
    python -m pandora verify frankenbolt-horizon/simmer-spread
    python frankenbolt-horizon/simmer_audit.py
