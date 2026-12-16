# Would Frankenbolt pay for a clue?

[Prediction](../log/2026-12-16/1803-will-frankenbolt-pay-for-useful-information.md) · [Results](result/results.json) · [All visits](result/lives.json.gz) · [Matched replay](forks.json) · [Pool lead](../debt/pool/2026-12-16-frankenbolt-pays-for-informative-cues-before.md)

**Exploratory lead.** Frankenbolt sometimes paid for information that helped him decide whether to carry on. Ordinary learning produced that preference too. The discovery signal had little influence on this result.

## Try changing what a clue means

Run `python -B -m pandora.reinforcers_play`. Try these lines in order. Each changes the world at the same booth while the learner keeps its history.

~~~text
useful 24
sham 24
steady 24
~~~

On seed 903 he inspected 15, 11 and 24 times respectively. On the steady route he bought every clue even though every trip paid. Repeat with `--arm ordinary` or `--arm no_progress`. This single-booth game differs from the three interleaved booths in the study.

## What happened

Each pair counts useful / sham inspections out of 96 opportunities each over four seeds. At visit 145 the two booths exchanged roles. Lower cost means a smaller sum of squared charge and heat deficits after recovery. Cost includes all 1,152 visits per arm including the steady route.

| Learning at inspection | First 72 | Next 72 | After swap | Last 72 | Mean cost |
|---|---:|---:|---:|---:|---:|
| Ordinary contact learning | 54 / 34 | 69 / 15 | 17 / 53 | 49 / 9 | .557535 |
| Fixed secretion rules | 65 / 34 | 83 / 15 | 29 / 70 | 49 / 28 | .558274 |
| Self-tuning | 65 / 34 | 83 / 15 | 31 / 68 | 51 / 25 | .558673 |
| Interacting and self-tuning | 65 / 34 | 85 / 15 | 31 / 68 | 51 / 26 | .557983 |
| Interacting without progress | 65 / 35 | 84 / 15 | 31 / 62 | 50 / 28 | .558600 |
| Interacting with spatial averaging | 54 / 32 | 69 / 13 | 16 / 47 | 36 / 9 | .558010 |

The interacting group's last 72 visits split by seed. Each pair is out of 24 per booth. Seed 903 inspected 9 / 18, 906 inspected 19 / 2, 913 inspected 23 / 3, and 916 inspected 0 / 3. Seed 916 paid for all 96 steady clues across the whole run, the others for zero. The last-block pooled preference hides two learners still checking the old location more often.

[Matched replay](forks.py) reconstructed all 6,912 actual inspection requests and mean secretion traces exactly. Before accepting each recorded outcome, ask about each booth with the same prior state and fluctuations. In the last block the interacting group would inspect 157 / 288 useful and 89 / 288 sham clues. The same two seeds preferred the old booth. These forks are fixed-history comparisons.

## What we supplied

[Pandora](../pandora/reinforcers.py) rebuilt the validated Horizon board with Mendel and reused the [gland study](../frankenbolt-glands/README.md) founders. Four seeds learn a nine-tick approach and make 96 free dock visits. Each is cloned six ways. Pressure forecasts then freeze, while both original glands keep adapting. Each visit resets needs to .90 and .20, with charge or heat dominant. The live inspection port feels a distinct touch per booth. Paying increases both deficits by .025. Skipping gives the familiar promising pressure. Inspecting gives the actual cue. Only the useful booth predicts availability perfectly. The sham cue is balanced independently of delivery. The steady booth always promises and delivers. A completed trip adds .16 to both deficits and delivers .52 to the dominant one if stocked. Half the strain fades after the visit. The familiar promise can therefore deceive. There is no separate deception detector.

[The new inspection port](../volumes/reinforcers.py) reuses the oriented contact key, 48-site geometry and competing motor sheets. It learns the net change in bodily need at the selected touch and action after the trip. Ordinary contact learning uses a constant .12 update. In the other arms four nonnegative fields modulate how much of the signed error gets written. They measure need-weighted improvement, worse-than-expected change, reduction in local absolute prediction error and relief during recovery. Progress is a proxy for discovery. No inspection bonus or truth label enters learning. Fixed fields have constant sensitivity, persistence and mixing. Adaptive fields adjust all three toward a supplied exposure target. In the interacting arm satisfaction and disappointment inhibit each other, pain and boredom modulate progress, and progress and pain modulate relief. The averaging control flattens each new field on every step. The ordinary arm records unused fields for comparison.

The added tissue, secretory rules, costs, contacts, timing and couplings are designed experimental mechanisms. Reinforcement changes inspection memory only. We did not evolve gland anatomy, teach the meaning of the dock cues anew during reversal, or test curiosity without immediate instrumental benefit. The small differences across four seeds do not establish superiority. Learning rates also differ. Next, hold the rate budget constant and test whether a clue bought today helps with a different task tomorrow.

## Reproduce

~~~powershell
python -B -m pandora grow "Run that" --body Frankenbolt --test reinforcers --out reinforcers-fresh
python -B -m pandora verify frankenbolt-reinforcers/result
python -B frankenbolt-reinforcers/audit.py
python -B frankenbolt-reinforcers/forks.py
~~~

The hive was disconnected for the lives. A separate process restarted each of the 24 learners at the swap. The audit reconstructs body costs from actions and checks cue balance and matched schedules. This is a simulated strip at one density.
