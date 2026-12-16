# When one memory needs two answers

[Prediction and follow-up](../../log/2026-12-16/2111-sleep-split.md) · [Initial comparison](results.json) · [Channel contest](contest.json) · [Verification request](../../debt/pool/2026-12-16-sleep-selected-a-pressure-distinction-that.md)

Frankenbolt learned to distinguish two pressure patterns that followed the same inspection. On fresh histories the sleeping reader reduced later forecast error by 28.5% compared with giving the same answer every time. The distinction arrived after the first choice to inspect. It cannot explain that choice.

## Two visits to the same booth

Run from the worktree root with NumPy. Change `--mix` from zero to one to replace only the current pressure trace with another previously felt there. The score always uses the original recorded outcome.

~~~text
python -m pandora.split_play --visit 0
python -m pandora.split_play --visit 5 --mix 1
~~~

Seed 1771, first assignment, zero-based visits after sleep. Both encounters had touch (0, .12), background (−.06, 0), and a decision to inspect. Forty-four completed experiences shared this combination during sleep. The second need changed in opposite directions. Positive numbers mean relief.

| Later visit | Actual relief | One answer | Sleep-selected answer | With pressure exchanged |
|---|---:|---:|---:|---:|
| 0 | −.025 | .205 | −.005 | .3982 |
| 5 | .415 | .205 | .3982 | −.005 |

The program also prints mean squared error over all 48 sites. The table translates site predictions back into bodily need coordinates by least squares for inspection only.

## What competed?

[The existing body](../../volumes/pain.py) feels ordered pressure pulses after inspection and encodes them into twelve values before interrupting or continuing. The [simulator](../../pandora/reinforcers.py) supplies two pulse sequences. At the informative booth the sequence is tied to availability. At another booth it is independent of availability but can still alter the body's response. Skipping gives a constant sequence. The world swaps the informative booth after 144 visits. Both assignments are tried for every seed.

[The recorder](../../volumes/sleep_split.py) binds the current pressure trace to the same three-visit delay as the outcome. It also retains 19 earlier values from the previous sensation, action, pressure trace and last available relief. It confirms the original sensory key as feedback arrives. After visit 288 the register contains 285 completed experiences. Three pending encounters are excluded. Test visits 289–432 bring new permutations of familiar situations, 72 per background. Three extra visits deliver the final feedback.

Sleep is an externally scheduled operation on the checkpoint. Each exact touch, background and chosen motor has a single pooled prediction at each of 48 tissue sites. For a candidate split, experiences above and below the site's original awake prediction pull two context averages apart. Their difference defines a direction and their midpoint gives a threshold. The two sides estimate relief, each with two pooled pseudo-observations. At least three experiences must support each opposing residual and each resulting side. Otherwise that site keeps its pooled answer. An unseen combination falls back to the original awake forecast. The [recipe](../../mendel/sleep_split.py) specifies these operations. The learned directions, thresholds, selected input and two answers come from experience.

Live strip histories were collected with the hive disconnected. All new readers were fitted only to the first checkpoint and evaluated on the later recorded inputs. The earlier learner continued to control the body. The new predictions did not change actions or collect new evidence. The test measures prediction on later visits under the same world rules, without a claim about navigation, autonomous sleep or efficiency.

## First comparison

The eight new seeds 1651–58 produced 16 histories and 2,304 later visits. Four repeated seeds 1551–54 produced eight histories and matched every field of the prior checkpoint. Errors are mean squared differences between predicted and experienced relief on the tissue axes. Lower is better.

| Reader | New histories | Repeated histories |
|---|---:|---:|
| Original awake forecast | .022122 | .025020 |
| One average per combination | .020660 | .023197 |
| Split on earlier history | .021351 | .023698 |
| Split on all 31 signals together | .021030 | .023642 |
| Split on current pressure alone | .014059 | .020546 |

The proposed combined reader fit its sleeping records better than pooling but lost on later visits. Pressure alone won in all 16 new histories and five of eight repeats. We chose the pressure group in that comparison. The next test asked whether the reader could choose for itself.

## Follow-up with six untouched seeds

For seeds 1771–76, the [contest](../../pandora/split_contest.py) offered all 31 individual channels equally. Each combination of touch, background and action could keep one average or choose a single channel for the sites to use. Each channel competed on three interleaved folds of sleeping records. Compare summed squared errors over sites. Require at least 10% improvement over pooling and wins on two folds. Refit the winning channel on those sleeping records and freeze it. The original awake prediction used to form opposing groups had seen all the sleeping history. The final 144 later visits were excluded from all fitting and selection.

| Rule | Error across 1,728 later visits |
|---|---:|
| Single pooled answer | .021440 |
| Earlier channels only | .021737 |
| Sleep-selected channel | .015327 |
| Shuffle context associations during sleep | .022320 |
| Exchange the two learned answers | .038123 |
| Exchange pressure at test time | .037689 |
| Explicitly group by the exact pressure trace | .015061 |

The selected reader beat pooling in 11 of 12 histories and tied in the other. The 12 histories share six seeds. At 102 of 131 observed combinations the contest retained the pooled answer. Pressure won 26 times and earlier channels won three times. Seventeen of 24 informative inspected combinations and nine of 24 other variable inspected combinations selected pressure. All 12 pressure channels encode the same two patterns. The first equivalent winner is arbitrary. Reversing channel order preserved every forecast to numerical tolerance.

The direct pressure average had a slight edge. An evaluator that already knows which sensor to group by can do this job simply. The discovery here is where a pre-existing signal distinguishes outcomes. This test does not show that competition is necessary, that the reader invented the cue, or that all disagreements have a discoverable cause.

## Parallel work

The evening synthesis separated retaining evidence, trusting it and acting on it. The exception study showed that a schedule can determine which later evidence becomes available. Aster's chart and atlas studies showed that specialized readers can still lose to a simple mean. These motivated the separate prediction port, matched later inputs and pooled comparison. The stationary Spark and Yang voice replay was separate from this simulation.

## Reproduce

~~~text
python -m pandora.sleep_split --check
python -m pandora.split_contest --check
python -m pandora.split_audit
python -m unittest pandora.test_sleep_split
~~~

The [audit](../../pandora/split_audit.py) independently reconstructs the pressure patterns from packets for all follow-up records, checks time alignment, reverses channel order and reloads the learned maps. Tests also restore the initial readers and check that later pressure cannot change earlier forecasts. To regenerate the paired checkpoints first run `python -m pandora.split_train` and `python -m pandora.split_held` with PyTorch installed. The second command uses the same fixed recorder as the first. The additional validation rule is applied only during sleep.
