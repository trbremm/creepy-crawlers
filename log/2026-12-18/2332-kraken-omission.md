# Does a missing meal leave a trace?

Prediction before simulation. [Cajal's last exception](2316-kraken-abandon.md) included a missed grip with no credit. Reuse its v8 histories and paired weight cuts (L231). Lookup and the Pandora growth brief supplied no complete omission learner. Give each lobe a local line of delay cells after visual reveal, a learned association to positive taste and a signed prediction error at every active site. Each contact starts at zero. Carry the visual gate and the existing phase eligibility along the line. An error can change the existing retention contacts. No deadline, omission flag, side, expected time, trial index or motor command. The finite line is supplied, so test whether the actual learning times follow experience.

Learn timing silently through the original 32, 40, 32 offers. Refill once, then withhold taste and calories for three offers. Keep both particles physically present and visible through the usual contact window. Predict a negative update before removal, zero with prediction transmission cut, and a 20-tick later error profile when the same sensory training rewards arrive 20 ticks later in isolated replay. Require the first offer to match physically through the update. Expect a changed gate on at least one of the next three offers, and check the grip on the fourth, paid offer. A control that changes only the forecast cannot count as action. Fork the paid offer with both nutritional assignments to test the cost of a false alarm.

Follow-up after seeing C's OONO versus OOOO and the first two A and B comparisons. The fourth gate appears unchanged. Keep the primary failure, then run seven silent offers and pay the eighth at the original gain. Compare live and cut at every grip. Predict C will favour the new side again, but forecast loss with repeated omissions may prevent complete reversal. Also run the preplanned opposite fourth assignment for both.

Targeted follow-up. C's second silent offer had touch at tick 2 but no sustained grip. Its temporal credit was concentrated at lobe 1. Predict that restoring only that lobe's retention weights to the preceding values before the third pressure train will remove the upper preference. Restore all others instead and expect preservation. Test both nutritional assignments for the actual third grip. This case was chosen after inspection and the gate need not predict grip side.

Correction and next prediction. Removing the second update moved retention but did not change C's third gate sign or grip. Isolate visual omissions with all pellet collisions suppressed for seven offers. Restore normal contacts on the eighth. Predict at least one changed valve before any pellet touch with learning, none with the error cut, and no consistent benefit on the eighth. Measure position divergence as well. This is exploratory after inspecting the physical grips.

## What absence changed

[Timing and side chart](../../kraken/results/omission-v1/absence.png). The 50 Hz swimmer received one refill to 1 after the original v8 sensory and nutritional histories replayed exactly. With learning from omissions enabled, the animals sometimes changed the next reach. They did not reliably recover food.

| First silent offer | Strongest absent taste | Same sensory training delayed by 20 ticks | Lobe, zero based |
|---|---:|---:|---:|
| A | 1.42 s | 1.82 s | 6 |
| B | 1.24 s | 1.64 s | 1 |
| C | 1.30 s | 1.70 s | 5 |

Every nonzero first-offer error moved exactly 20 ticks, including its lobe and signed contribution. The peak negative error was -.25 in each. All normal peaks preceded removal at 2.10 s. Shifting the whole profile did not change the first four side signs. Earlier instrumentation ended at the offer boundary, truncating a tiny delayed B term at tick 119. The final recorder follows the wave through the next reveal and rechecks every weight. With the forecast blanked, no error appeared. With its transmission blocked, the forecast remained but retention weights did not change. Both controls reproduced identical physical timelines.

### Mechanics

Mendel v11 supplies eight lines of 256 addressable synapses. At visual reveal each lobe launches one pulse carrying its current valve opening, phase and long versus short eligibility. Each tick reads the next synapse. A local delta rule updates its value from positive taste minus prediction with learning rate .25. The signed difference can also update the lobe's 32 gland contacts at gain .15. The existing taste route remains for real outcomes. The 256 sites bound the memory. The next reveal relaunches the pulse after 241 ticks here. Neither end emits any penalty. This is a supplied temporal representation and error rule. The timing weights start empty and learn in the volume. The 20-tick manipulation reconstructs just those learned weights offline from gate and taste histories, then installs them in a live fork. Replaying with no delay exactly reproduces the learned weights. The test demonstrates sensitivity to timing, without establishing calibrated likelihoods or a self-invented clock.

Cajal is a passive recorder and an external intervention harness with supplied addresses. No automated probe discovery or decision by Cajal. The side measure compares the two light gates in lobes 6 and 1 before movement. O follows the previously rewarded relationship and N favours its opposite. These are relative preferences, not absolute positions. Arms can grip on the other side.

### What the body did

Three offers withheld all taste and calories even on sustained contact. Both free particles stayed in the tank until routine removal. The normal fourth offer gave two bitter grips and one miss with both live and cut. Reversing the fourth nutritional assignment instead gave two meals and one miss in each. No fourth-offer advantage.

| Seven silent offers | Contact possible | Same with error cut | No contact possible | No contact and error cut |
|---|---|---|---|---|
| A | OOOOOON | OOOOOOO | OOOOOON | OOOOOOO |
| B | OOOOONO | OOOOOOO | OOONONO | OOOOOOO |
| C | OONOOON | OOOOOOO | OONONON | OOOOOON |

The extended contact test changed actual grip side on A's seventh and B's sixth. C's third switched the gate upward yet gripped below where the cut missed. Both live and cut earned zero meals when the eighth was paid. On the focused C restoration, rolling back lobe 1 alone after the second omission increased third retention from .98234 to .98985, identical to rolling back all lobes. Rolling back all other lobes preserved .98234. All variants still gripped below, gaining only if that side paid. This particular missed grip altered memory without determining the next action by itself.

With collisions disabled for both pellets for seven offers, all three arms-only swimmers changed their joint configurations relative to their cut twins before contact was possible. The first changed preferences appeared at offers 7, 4 and 3. C's cut also flipped at 7. Other neural and physical dynamics remain active. When collisions resumed, only live B ate (one meal versus none across three). Suppressing collisions also changes particle motion and placement. Compare within each pair. The visual-only follow-up is exploratory and the sample is too small to infer a nutritional advantage.

### Boundary and replay

We supplied the pressure school, regular offers, full reserve, delay capacity, error wiring and credit gain. Nothing in the animal receives a timeout or target switch. The result is a change across attempts. No evidence that it terminates an ongoing reach, knows a meal is impossible, or infers which alternative is profitable from silence alone. Next vary the interval to the next offer independently from the timing of expected food. Check whether a late authentic meal cancels the effect before a new reach.

From the introducing revision at repository root run

~~~sh
python -m pandora.kraken_omission NEW
python cajal/omission.py NEW
python cajal/omission_chart.py NEW
~~~

Compare parsed JSON to kraken/results/omission-v1. Plotting uses Pillow and Windows Segoe UI. For a restart from the archived pre-test body run node kraken/routes.mjs NEW omission 2 on a copy with genome.json and start2.json. The additional jobs are silentLong, missingGrip (2 only) and ghost. The saved bodies were used for separate Node runs after the original offline prefix. No external model drives the animal. GPT assisted design and analysis. This is a lead on three selected histories, with repeated forks and no independent verification.
