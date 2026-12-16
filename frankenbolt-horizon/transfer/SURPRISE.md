# When an explorer learns from its own surprise

On the seventh archived motion trial the explorer expected a first
harmonic correction to leave 7.390 mm/s² of error on limited traction.
It measured 11.432. Twelve trials later, in world 46107, the frozen
explorer still preferred the first harmonic by .090. The adaptive one
preferred the second by .222. The second scored **8.324 versus 8.914**
on the separate exam world 46119, averaging both surfaces.

The [pressure replay](surprise-credit-motion.json) assigns .236 of the
shift toward the second harmonic to that one earlier write. Removing
it restores the frozen choice when all later pressures stay fixed.
This isolates a contribution to the resting shape. A different history
could also have changed subsequent decisions.

One memory surprise cut both ways. On archived life 35204 a three-sample
window on frequency two gave 7.094 more incomplete-cue error than
forecast. Removing this one write restored the earlier preference for
three samples on both 46204 and 46210. The switch to four samples helped
on exam 46216 (17.854 versus 20.918) and hurt on 46222 (18.625 versus
18.285). [Memory replay](surprise-credit-memory.json)

[Predeclared comparison](SURPRISE-PREDICTION.md) · [Results and paired scores](surprise-results.json) · [Starting experiment](IMAGINE.md)

## Two different outcomes

The update helped predict source memory. It failed the general forecast
test because motion error increased. Both final child means improved
against frozen, with very few changed outcomes. Lower is better, in mm/s².

| Forecast RMSE before feedback | Motion, all options | Memory, all options | Motion, chosen | Memory, chosen |
|---|---:|---:|---:|---:|
| Original frozen | 3.809 | 2.374 | 2.986 | 2.096 |
| Stop after archived trials | 3.844 | 2.059 | 3.292 | 1.895 |
| Continue adapting | 3.848 | 2.022 | 3.272 | 1.916 |
| Send each update to the next edit | 3.827 | 2.128 | 3.128 | 2.037 |
| Historical cell means | 3.907 | 2.928 | 2.948 | 3.036 |

Chosen means everyone forecasts the same trial the adaptive explorer
selected. Ten of twelve in each school repeated an earlier material
winner, edit and face. On these, motion RMSE rose from 2.252 to 2.723,
memory fell from 1.442 to 1.265. Across all options, adapting improved
four motion worlds and nine memory lives versus frozen. The rotated
control also improved memory versus frozen. Addressing explains part
of the gain. Continued updates after the archived trials had little
additional effect.

| Final child mean exam error | Motion | Source memory |
|---|---:|---:|
| First five trials alone | 14.692 | 22.074 |
| Original frozen | 9.088 | 20.044 |
| Stop after archived trials | 8.988 | 19.817 |
| Continue adapting | 8.901 | 19.817 |
| Rotated feedback | 9.088 | 19.937 |
| Historical cell means | 9.135 | 20.209 |
| Fixed preference | 8.892 | 20.428 |
| Uniform remaining edit and recipient | 12.377 | 21.139 |
| Uniform five alternatives plus founder | 11.379 | 19.428 |

The adaptive explorer changed two motion proposals and three memory
proposals versus frozen. Exam wins/ties/losses were 2/10/0 and 1/10/1.
One changed memory trial left the same final child. Motion ordinary and
limited errors averaged 5.564 and 12.238. Complete and incomplete memory
errors averaged 15.029 and 24.604. Fixed motion slightly beat adaptation,
and uniform grid search had the lowest mean on memory. There is one
ordered stream per school. Shared history makes later trials dependent.

## How a trial writes back

[Mendel's existing recipe](../../mendel/horizon_imagine.py) supplies the
two-faced tissue and .35 yield rate. [The explorer](../../volumes/horizon_surprise.py)
predicts both error components for each proposed operation and recipient.
[Pandora](../../pandora/horizon_surprise.py) selects the lowest predicted
mean, measures that sixth trial and computes measured minus predicted.
That signed vector projects onto the same local axes at the same cue.
The displacement and signed bending updates add on the observed face
and cancel on the unobserved one. No guessed outcome is written on the
other face. Rest persists and fast activity clears. The evaluator picks
the lowest measured mean among all six. Learning occurs even if the
sixth candidate loses.

Immediate reread RMSE across the 24 writes fell from 2.664 to 1.733 for
motion and 2.195 to 1.428 for memory. Maximum opposite-face change was
below 1.1 × 10⁻¹⁴. That checks the write, not generalization. The rotated
control receives the same signed pressure one edit around the circle,
including wraparound. It is a matched replay of the adaptive experience.

Each school starts from its frozen imagination checkpoint and replays
the previous 12 design worlds in order with one chosen trial per world.
The new [motion](surprise-worlds-motion.json) and [memory](surprise-worlds-memory.json)
sets each contain 12 fresh design worlds and 12 independent exam partners.
Four materials include the original. The best receives one structural
edit. The explorer chooses both the next edit and its recipient from
the remaining combinations. Fixed preference uses surface first harmonic
then second on the winner, or window two then three on the founder.
The simulation and cue splits follow the starting experiment. Motion
tests isolated predictions. Memory uses matched fine-body histories and
prompted recall. This is learning by an offline explorer, with no change
to the animal's live controller.

Each fresh stream was sealed before completing the grids and exams.
The [motion stream](surprise-stream-motion.json) and [memory stream](surprise-stream-memory.json)
retain all proposed forecasts and exactly six measurements per world.
Independent restricted replay reproduced the decisions and every resting
shape digest. The [audit](../../pandora/horizon_surprise_check.py) uses the
[motion grid](surprise-scores-motion.json) and [memory grid](surprise-scores-memory.json)
only after the stream. Its comparisons and the archived grids cost
additional trials. The learner never sees those additional outcomes.

## Replay

From the repository root, leave assertions enabled.

    $env:OPENBLAS_NUM_THREADS=1
    python -m pandora.horizon_surprise motion --replay
    python -m pandora.horizon_surprise memory --replay
    python -m pandora.horizon_surprise_credit motion memory --verify
    python -m pandora.horizon_surprise_check --verify

For full regeneration, including the offline twin, run the following
before the audit. The warm and final checkpoints are checked on replay.

    python -m pandora.horizon_surprise_worlds motion --verify
    python -m pandora.horizon_surprise_worlds memory --verify
    python -m pandora.horizon_surprise motion --verify
    python -m pandora.horizon_surprise memory --verify

Next question. Does the explorer need to distinguish a repeatable
property of the edit from a surprise peculiar to one world? Test whether
a second confirming observation improves transfer before changing yield.
