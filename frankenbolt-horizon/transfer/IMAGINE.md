# Horizon imagines an edit to Horizon

In memory life **35202**, a frequency-two parent beat the frequency-five
founder on both full and incomplete cues. The explorer then imagined two
ways to shorten their six-sample windows. It changed its mind about which
parent to develop when only the proposed window changed.

| Next edit | Predicted frequency 2 / founder | Measured frequency 2 / founder | Better recipient |
|---|---:|---:|---|
| Two samples | 19.603 / 17.603 | 22.716 / 17.308 | Founder |
| Four samples | 19.305 / 22.613 | 20.369 / 22.066 | Frequency 2 |

Lower mean error wins, in mm/s². Both orderings held on the design life.
In the four-sample fork the chosen recipe then averaged 20.288 on the
paired exam life. Returning to the founder would have left the fifth
recipe in place, scoring 20.075. Even a correct forecast of the immediate
trial can miss what transfers.

[Prediction](IMAGINE-PREDICTION.md) · [Frozen recipe and digests](imagine-frozen.json) · [Results and all counterfactuals](imagine-results.json)

## Did the explorer anticipate the interaction?

Yes under the declared comparison. Forecast the founder's two edited
errors minus the contender's, then take RMSE against the measured gap
over both components, edits and design worlds. Smaller is better.

| Interaction RMSE, mm/s² | Motion | Source memory |
|---|---:|---:|
| Assume the same change on both parents | 2.386 | 10.413 |
| Average the tissue's forecasts over all edits | 2.248 | 5.346 |
| Cycle only the proposed edit cue | 2.780 | 8.326 |
| Replace current capabilities with historical averages | 1.501 | 4.541 |
| Historical mean change per material and edit | 1.463 | 4.410 |
| Two-faced explorer | 1.417 | 4.691 |

Compared with removing edit identity, forecasting reduced interaction
error on 10/12 motion worlds and 9/12 memory lives. Switching the proposed
edit alone switched recipients in two motion worlds and four memory
lives. The explorer ordered recipients correctly 55/60 and 17/24 times.
Those are repeated probes within 12 design worlds per job. Continuing
with the material winner already got 53 and 9 right. The simple historical
mean got 56 and 18. The explorer's absolute component forecast RMSE was
1.767 ordinary and 5.176 limited, 3.383 complete and 3.533 incomplete.
The effect of current capabilities is mixed. The evidence supports edit
sensitivity and falls short of a general advantage over cell averages.

## Did that help the search?

Average final child error in mm/s² over the independent exam partners.
The primary experiment fixes the proposed edit and lets the explorer
choose its recipient. Each world contributes the mean over its forks.

| Sixth trial policy | Motion | Source memory |
|---|---:|---:|
| Stop at five | 16.142 | 22.637 |
| Continue with material winner | 13.464 | 22.324 |
| Return to founder | 14.034 | 21.313 |
| Earlier three-bit trace | 13.464 | 21.311 |
| Historical mean change | 13.585 | 21.048 |
| Two-faced explorer | 13.543 | 21.048 |
| Uniform five alternatives plus founder | 12.079 | 19.946 |

The explorer returned to the founder 4/60 and 12/24 times. Relative to
always continuing, it won/tied/lost 0/10/2 motion pairs and 7/5/0 memory
pairs. The child scores fail the declared search test. Even choosing the
better recipient with both actual design outcomes visible in hindsight
gave 13.533 and 21.142. This hindsight comparison cannot see the exam.

## Exploratory replay after scoring

What if the explorer also chooses the operation? [Replay](imagine_menu.py)
the same saved forecasts and spend slot six on the lowest predicted
mean among all remaining edit and recipient combinations. No retraining.
The first five remain eligible. The [paired results](imagine-menu.json)
compare with drawing one combination uniformly from that same menu.

| Choice from the remaining menu | Motion | Source memory |
|---|---:|---:|
| Uniform pair | 13.749 | 21.819 |
| Cycle the edit cue | 13.902 | 22.637 |
| Historical mean change | 10.594 | 20.018 |
| Explorer | 10.621 | 19.715 |

The explorer beat the uniform menu on nine of twelve pairs in each
school. It chose a surface-relative harmonic every time on motion.
Historical averages tied it on nine motion and ten memory exam scores.
This second question came after the primary result. Test it on fresh
worlds against a fixed preference for those operations before crediting
the improvement to context-sensitive imagination.

## The recursion

The explorer uses the [same two-faced tissue](../../volumes/oriented.py)
that some of its proposed brains use to remember an imagined acceleration
and a sensation. Here each face learns a two-component **change in error**,
one for the material winner and one for the original founder. The two
components mean ordinary and limited traction for motion, or complete
and incomplete cues for memory. Adding the corresponding measured
baseline gives each forecast. The explorer sends the next trial to the
parent with the lower predicted average. The final judge uses measured
errors only. It can keep any of the first five candidates.

[Mendel](../../mendel/horizon_imagine.py) supplies the recipe for a
1,024-contact, 48-axis explorer. Its [volume](../../volumes/horizon_imagine.py)
uses six material coordinates, four measured component errors and two
signed differences. A proposed operation excites a point on a circle in
the motor input. The order follows the [designer grids](../../pandora/designer.py).
These coordinates, the two roles, scaling, and the decision rule are
by design. The resting shape learns how the joint cues change the two
faces. The fifth measurement stays available to the judge and earlier
trace control. The new forecaster uses the two unedited profiles and
the identity of the next edit. No creature receives the explorer's scores.

[Training](../../pandora/horizon_imagine.py) used complete historical
grids, including both recipients and all proposal types. Motion used
12 archived designer and 16 trace worlds. Memory used three archived
designer lives and the four oldest-omission trace design lives. Four
shuffled passes made 3,360 and 336 writes respectively. No new life
updated either checkpoint. The two [motion](imagine-motion.npz) and
[memory](imagine-memory.npz) checkpoints carry resting deformation alone.
Reload reproduced every training forecast. These are familiar edits on
new worlds. We did not test inventions outside the grid.

## Trial boundary

[New experiences](imagine-worlds.json) came from the offline twin.
For each job 12 design worlds each have a separate exam partner.
Motion uses the rotated-angle challenge. Memory writes 18 episodes per
fine-founder life, prompts 15 from resting tissue, masks the oldest sample
for design and averages the five other single omissions for exams.
The rolling twin checked reload at tick 250 and recorded zero network
attempts. Candidate scores concern isolated prediction and recall ports.

The [runner](../../pandora/horizon_imagine_run.py) measures four materials
including the founder, then one structural edit on their best member.
It saves all forecasts before running the selected sixth trials, then
completes the remaining grid for controls. Each fork spends six measured
trials. Forks sharing a prefix are dependent. The full audit and prior
training cost more than six trials. [Motion plans](imagine-plan-motion.json)
and [memory plans](imagine-plan-memory.json) use zero-based grid positions.
Actions 0 and 1 choose the material winner and founder respectively.
[Motion measurements](imagine-scores-motion.json) and
[memory measurements](imagine-scores-memory.json) are in mm/s².

The independent [prefix replay](imagine_audit.py) reproduced all forecasts
using only the 60 visible measurements per school. Reversing the seam
exchanged the predicted changes exactly. Cleared transient activity alone
returned zeros. The volumetric mechanism is in the offline explorer.
Its forecast does not drive the robot.

## Reproduce from the repository root

    $env:OPENBLAS_NUM_THREADS=1
    python -m pandora.horizon_imagine --verify
    python frankenbolt-horizon/transfer/imagine_audit.py
    python -m pandora.horizon_imagine_check --verify
    python frankenbolt-horizon/transfer/imagine_menu.py --verify

To regenerate the underlying trials as well, run these before the scoring commands.

    python -m pandora.horizon_imagine_worlds --verify
    python -m pandora.horizon_imagine_run motion --verify
    python -m pandora.horizon_imagine_run memory --verify
