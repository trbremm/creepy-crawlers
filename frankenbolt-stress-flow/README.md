# Criticality flow and stress

[Prediction](../log/2026-12-16/1813-criticality-flow-from-stress-to-inspection.md) · [Results](result/results.json) · [Visits and rates](result/lives.json.gz) · [Audit](audit.json) · [Matched probes](forks.json) · [Pool lead](../debt/pool/2026-12-16-direct-stress-gates-learn-informative.md)

**Exploratory lead.** Removing all four dedicated reinforcement channels still allowed a preference for useful clues. Ordinary learning had the lowest cost and the largest final preference. Direct stress gating had almost the same mean learning rate as ordinary learning. Varying that rate with experience was enough to change behaviour.

Each pair counts useful / unrelated inspections out of 96 opportunities apiece in a 72-visit block across four seeds. Roles switch after the second block. The third booth always pays. Cost includes all 1,152 visits per arm, lower is better.

| Plasticity | Early | Before swap | After swap | Final | Mean rate | Cost |
|---|---|---|---|---|---|---|
| Constant | 54 / 34 | 69 / 15 | 17 / 53 | 49 / 9 | .1200 | .557535 |
| Direct | 59 / 32 | 71 / 21 | 16 / 63 | 29 / 17 | .1212 | .561257 |
| Flow ×.8 | 60 / 36 | 76 / 30 | 20 / 77 | 36 / 32 | .0747 | .564082 |
| Flow ×1 | 53 / 29 | 70 / 14 | 7 / 61 | 21 / 8 | .1123 | .560102 |
| Flow ×1.2 | 60 / 28 | 72 / 14 | 17 / 60 | 21 / 15 | .1808 | .560165 |
| Flow ×1, averaged rates | 53 / 29 | 70 / 14 | 6 / 61 | 3 / 8 | .1121 | .562296 |

Earlier interacting reinforcers ended at 51 / 26 and .557983 cost. The new constant control reproduced the archived ordinary arm exactly on every recorded visit apart from the replaced field diagnostics.

## One learner changed the comparison

Seed 906 first differed on visit 87. The local version skipped a sham clue. Its averaged twin bought it. Both continued to an empty dock. By the end 21 inspection choices differed. In the last block the local version bought 18 useful clues and the averaged one bought none. The other three seeds made identical inspection choices across the two treatments. This identifies the first behavioural difference. It does not establish that visit 87 alone caused the later split.

In fixed-history forks we asked about all three booths with the very same motor noise before each recorded choice. Direct learning ended with 85 useful and 64 unrelated inspections out of 288 possible each, constant learning with 148 and 36. We replayed every actual inspection request and local rate exactly.

## Does the signal sit at criticality?

Following the [criticality school](../criticality-school-01/README.md), perturb every site equally by ±.000001 at the start of the pulse. Compare the output difference norm after six transmissions with the input difference norm. Replay the same 1,152 constant-control pulses for each gain, including visits without net change.

| Gain | At rest | Mean under load | Amplified visits |
|---|---|---|---|
| .8 | .262 | .242 | 0 |
| 1 | 1 | .780 | 0 |
| 1.2 | 2.986 | 1.490 | 429 |

Unit gain gave the largest final useful minus sham gap among the three flow settings, by a small margin over direct learning. The driven response usually contracted at unit gain. The comparison also changes the mean learning rate and has only four histories. It cannot establish an optimal critical point.

## Try it

Run `python -B -m pandora.stress_flow_play --arm direct` and enter these lines. Repeat with `--arm ordinary`, `--arm unit` or `--arm amplify`.

~~~text
useful 24
sham 24
steady 24
~~~

On the single booth, seed 903 skipped every clue under direct and unit learning. This short game changes reliability in place. The main study uses three different locations.

## What changed inside the learner

[Pandora](../pandora/stress_flow.py) keeps the [inspection assay](../frankenbolt-reinforcers/README.md), the Mendel-validated Horizon board, the live pressure and texture readers, the self-tuning strain and boredom glands and the motor competition. The earlier study remains a comparison. The [new port](../volumes/stress_flow.py) has no satisfaction, disappointment, progress or relief fields. Its only persistent learned state is inspection memory. It keeps the existing key for the recently chosen action until recovery. The signed error in predicted bodily change determines the direction of the correction.

Each of 48 receptor sites projects charge and heat deficits onto its own axis. Local stress is the square of that projection. Subtract the stress after recovery from the stress before inspection. The direct rule uses a learning rate of .06 plus .30 times the magnitude of this difference. Both worsening and improvement can open a contact. No net change leaves a small basal rate. The old control uses .12. All use the same .999 memory retention. The time window, link gain, baseline and slope are supplied. The independent physical score never enters the learner.

For flow, pass the signed difference through the existing distance-weighted 3D connections six times, applying tanh after each transmission. Then use the same magnitude rule. At rest an infinitesimal uniform disturbance scales by the transmission gain per step because each row sums to one. The unit setting is marginal in this limited sense. The mean control replaces the unit arm's 48 rates by their current average at each visit. Each pulse ends after the write. No self-organized critical phase is assumed.

## What stayed the same

Seeds 903, 906, 913 and 916 each learn the approach and make 96 dock choices before cloning. Each clone makes 288 visits. A clue costs .025 in both needs. Without it, the familiar pressure promises a refill. With it, one booth tells the truth and the other gives an equally variable unrelated signal. A third route always pays. The first two exchange roles after 144 visits. Finishing adds .16 to both deficits and delivers .52 to the dominant one if stocked. Half the strain fades. The score is the sum of squared deficits after recovery. This is a simulated strip at one density.

## Reproduce

~~~powershell
python -B -m pandora grow "Let's try it. Remove the dedicated reinforcers and let changes in stress directly modulate plasticity. Run the same experiment again." --body Frankenbolt --test stress_flow --out stress-fresh
python -B -m pandora verify frankenbolt-stress-flow/result
python -B frankenbolt-stress-flow/audit.py
python -B frankenbolt-reinforcers/forks.py --stress-flow
~~~

The live runs used the hive disconnection guard. All 24 midpoint restarts and the full independent process replay matched exactly.
