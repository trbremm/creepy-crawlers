# Does familiar success leave room for another stroke?

> Yes, do it

Accepted proposal. Add a gland that gradually makes familiar success less rewarding and investigate with Cajal. Prediction at 285237ae. Lookup kraken habituation returned L231. Reuse the [reward bench](1415-kraken-reward.md), whole-body displacement, and [Cajal's scrambled probes](1244-cajal-swim.md). Treat familiarity as recent exposure to the global swimming reward. No action templates, noise or directional preferences. The new slow concentration divides the effective dose. Predict fewer offsets at the bound, more distinct later arm postures and increased mass travel from 8 to 16 seconds. A replay of the parent's dose scaled to the same total is an offline control for giving less reward. Compare six old rotations plus three fresh ones. On the original layout let Cajal choose from 256 cells on recorded windows with no condition labels. Expect more changing windows late. These measurements cannot establish intention.

Follow-up prediction after identical choices and 116 of 120 qualifying windows for both conditions. L231 suggests testing the readout. Hypothesis that thresholding signal ranges at .25 hides continuous changes. Compare paired ranges and threshold crossings on the same recorded probes, plus the prevalence over the entire brain. No retuning.

## What changed

[Pandora](../../pandora/kraken_satisfaction.py) reuses the bounded [Mendel extension](../../mendel/kraken_satisfaction.cjs) of the V2 swimming reward genome. The new concentration starts at zero and takes 2% of the difference from the raw reward every 20 ms. Divide raw reward by one plus six times the previous concentration. A fixed unit input produces an effective dose below .15 after 200 updates. After 300 silent updates a new unit input delivers over .98. This recognizes repeated success regardless of how it was earned. It supplies neither an action memory nor a direct exploration drive.

In the arm-only toy choose Reward with satisfaction (the new default). Bypass satisfaction while watching the two levels and next dose. The gland keeps tracking under bypass. Rebirth clears it. Select Swim reward for the parent. Browser checks at 390 px confirmed that bypass restored the full level while paused and blocking stopped new changes. The old jet produced zero reward.

## Where the prediction failed

[Measurements](../../kraken/results/satisfaction-v1/results.json) on the same founder in nine 16-second swims with food. Final count at either offset limit out of 448 delayed inputs. Net distance is whole-body displacement, late distance is from second 8 to 16. For each of 40 postures in the last half, find the smallest RMS joint angle difference across all 64 hinges to any of the first 40 postures sampled every .2 s. Mean of those minima is a proxy for new postures, not an exploration score.

| Condition | At limit | Net cm | Late cm | Posture difference rad | Sum of doses |
|---|---:|---:|---:|---:|---:|
| Original reward | 212.3 | 14.13 | .81 | .0301 | 157.11 |
| Satisfaction | 162.7 | 14.13 | .75 | .0205 | 46.48 |
| Scaled parent replay | 159.4 | 15.26 | 1.11 | .0181 | 46.48 |

All nine ended with fewer connections at the limit. Only one produced more distinct late postures and three increased late travel. The scaled control plays back the paired parent's reward sequence scaled to the new total, so it uses future information. Reduced exposure alone is a plausible explanation. On three new rotations (.296, -.745, .533), mean late distances were .72, .65 and 1.64 cm respectively. These are exploratory repetitions on one brain. No evidence that this gland improves sustained travel.

## Cajal missed a change

[Three independent observers](../../kraken/results/satisfaction-v1/observations.json) with seeds 11, 29 and 47 each restarted from the same initial conditions across the two swims at angle zero. On [recorded cell ranges](../../kraken/results/satisfaction-v1/windows.json) they chose one scrambled address before reading each window. First 40 windows reward a range over .25, last 40 are ungraded. No cue about the gland. Each observer made the same sequence of choices across conditions. Both scored 116/120 late, frozen copies 80 and 74, uniform 88 and 88. The whole-brain proportion qualifying changed from 68.04% to 65.63%.

On those 120 paired probes, 62 changed range by more than .01 and none switched sides of the .25 threshold. Mean absolute difference .0141. Cajal found plenty of changing cells, but the simple success signal missed those differences. A useful next test would ask whether a sampled cell predicts a later stroke beyond its own recent rhythm. The current observer has no such objective.

## Rerun

Run from the root with Node 22 and Python 3.13. Compare parsed records in the fresh folder to kraken/results/satisfaction-v1. The report audits the committed records. Network calls are blocked during the swims and observer replay. The live restart check requires an exact match for the final 40 updates. The parent matches previous net, late and work readings on all six original layouts. At zero rotation bypass reproduces the parent dose sequence and sampled positions.

~~~sh
python -m pandora.kraken_satisfaction out/new-satisfaction
python kraken/satisfaction_report.py
python -m unittest cajal.test_swim cajal.test_river cajal.test_probe
~~~
