# What did I imagine?

[Prediction](../log/2026-12-16/0000-horizon-orientation.md) · [Mendel](../mendel/oriented.py) · [Volume](../volumes/oriented.py) · [Pandora](../pandora/oriented.py) · [Broad](oriented/results.json) · [Fine](fine/results.json) · [Exchange test](exchange.py)

## One moment, seed 11, tick 75, first fork

On the second axis the fine founder predicted −0.014 m/s² and felt −0.047. When prompted later, a fresh tissue carrying only the final rest deformation returned −0.009 and −0.035. In a separate replay we replaced the imagined acceleration with +0.051 while holding every movement and sensation fixed. Recalled imagination became +0.029. Recalled experience stayed at −0.035. [All paired replacements](fine-exchange.json)

## Mechanism

The earlier [symmetric junction](PRESENT.md) loses the direction of origin. The new tissue adds a physically oriented input from the forward tree opposite a sensory input. Both faces use the same local update. The genome specifies their placement and which face the sensors reach. No source token, example classification, event number, reward or fitted decoder enters memory. This is designed source separation. Autonomous discovery of a distinction between reality and imagination remains open.

Every half second the live predictor produces two alternative 100 ms accelerations. At the following pulse the tissue pairs each with what the body actually sensed at that horizon. The two imagined actions can differ from the delivered action. The sensation is shared evidence about the lived episode, never a training target for an unexecuted turn.

Six acceleration samples ending at launch and the imagined branch's motor vector excite 1,024 random Fourier contacts. Their normalized activity deforms the 48 founder site projections. Each contact carries even displacement and signed bending moment. For pressures p and q, the two loads are (p+q)/2 and (p−q)/2. A local residual deforms resting shape with rate .75 after .985 retention per write. The two views sample displacement plus or minus bending, then project onto the founder axes. This gives a built-in inverse for isolated loads. Superposed episodes can still interfere. Only the difference between recalled faces averaged across the current forks feeds the shared stem alongside Horizon. The contact geometry, update and readout are supplied. The actual forecasts, actions, observations and accumulated deformations develop during the run.

## Delayed cue tests

Three closed-loop simulated T1 lives per founder, 500 ticks each, no hive in the loop. Each life wrote 18 episodes. Transplant the final resting material into an empty tissue, excluding the trees, pending forecasts, fast activity and time. Replay prior cues for the first 15 episodes, leaving at least three later writes. The evaluator alone sees the targets. Both branches share one sensory outcome. These are 90 paired comparisons in 45 episodes from three familiar seeds, not independent trials. The finer founder multiplies receptive frequencies by five at equal capacity after inspecting the first run. Trajectories are allowed to diverge.

| Test | Broad | Fine |
|---|---:|---:|
| Source assignment, lower joint squared error | 81/90 | 90/90 |
| Straight join, no orientation contrast | 90 ties | 90 ties |
| One reversal | 9/90 | 0/90 |
| Side exchange plus reversal | 81/90 | 90/90 |
| Latest transient alone | 40/90 | 38/90 |
| Different episode's sensory history, motor retained | 46/90 | 48/90 |
| Oldest sensory sample replaced by zero | 81/90 | 54/90 |
| Each predicted vector closer to its own fork | 74/90 | 87/90 |
| Joint assignment of the two predicted turns | 43/45 | 43/45 |
| Same turn assignment with wrong sensory history | 42/45 | 27/45 |
| Predicted vector RMSE, m/s² | .01738 | .01219 |
| Experienced vector RMSE, m/s² | .02927 | .01728 |

Straight writes both loads with the same normal and reads their common projection at both outlets. Exchanging physical input faces kept displacement identical and negated bending exactly. The fast control reads the last contact update directly. This tests the new memory substrate, independently of other traces in the stem.

## Same movement, different imagination

The [broad](exchange.json) and [fine](fine-exchange.json) replays shift forecast content by nine episodes before writing while preserving the original cues, physical experience and total forecast energy. The two resulting recall vectors jointly matched the two versions in 69/90 and 89/90 comparisons. Requiring each vector separately to be closer to its own version gave 38/90 and 67/90. Maximum absolute vector difference in recalled experience was below 6 × 10⁻¹⁷ m/s². Cancellation in the two-face inverse explains this isolation. Sending the identical stream down just one face at a time concentrated output on that face in all cases. Tripling each write produced 77/90 and 90/90 source assignments, with more decay steps too.

Cutting the bending return affected all 54 post-initial motor probes per arm. Restoring it matched exactly. Median peak changes by life ranged from .0056 to .0079 mm/s for broad and .00084 to .00148 mm/s for fine. This small effect does not establish a useful action. Delayed recall was prompted in isolated copies. Spontaneous recollection, novel recombination and practical advantage remain untested. Next compare mixed receptive widths against either single width at equal contact count with new seeds and partial cues.

## Replay

    python -m pandora verify frankenbolt-horizon/oriented
    python -m pandora verify frankenbolt-horizon/fine
    python frankenbolt-horizon/exchange.py
    python frankenbolt-horizon/exchange.py --fine

Fresh growth uses the exact request in each request.json with Pandora grow, body Frankenbolt and tests oriented or oriented_fine. The simulator continues through a midpoint brain reload. Both arms use the existing predictor and plastic routers. No physical robot was commanded.
