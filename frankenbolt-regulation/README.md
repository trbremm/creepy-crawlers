# Similar sensitivities, different habits

[Prediction](../log/2026-12-16/1822-can-local-feedback-regulate-criticality-during.md) · [Results](result/results.json) · [All visits](result/lives.json.gz) · [Audit](audit.json) · [Matched replay](forks.json) · [Phase intervention](phase.json) · [Pool lead](../debt/pool/2026-12-16-local-feedback-narrows-starting-gain.md)

**Exploratory lead.** Three initial transmission gains converged to similar group averages. The tissue still amplified a uniform disturbance on average under load. The feedback law explicitly supplies a reference and an extra drive from stress and surprise. This does not establish self-organized criticality.

## Try changing his starting point

Run `python -B -m pandora.regulation_play --arm low` and enter these lines. Repeat with `--arm local` or `--arm high`.

~~~text
useful 24
sham 24
steady 24
~~~

On the single booth, seed 903 started at .8. The next mean gains were 1.082, 1.122 and 1.209. The main experiment interleaves three booths and swaps two of them in place.

## Same choices and costs as the earlier assay

Each pair counts useful / unrelated clues bought out of 96 opportunities each per block. The third route always pays. Each cost averages the sum of squared deficits after recovery over 1,152 visits. Lower is better.

| Rule | Before swap, visits 73–144 | After swap, 145–216 | Final, 217–288 | Cost |
|---|---|---|---|---|
| Constant plasticity | 69 / 15 | 17 / 53 | 49 / 9 | .557535 |
| Fixed transmission 1 | 70 / 14 | 7 / 61 | 21 / 8 | .560102 |
| Local from .8 | 72 / 8 | 25 / 58 | 43 / 9 | .556980 |
| Local from 1 | 72 / 25 | 17 / 60 | 29 / 8 | .562455 |
| Local from 1.2 | 71 / 12 | 25 / 51 | 42 / 17 | .559031 |
| Uniform feedback from 1 | 71 / 21 | 17 / 62 | 23 / 8 | .561219 |

Both earlier controls reproduced every recorded visit apart from the new diagnostic fields. At the same initial gain, local feedback improved the final inspection gap over fixed transmission, at slightly higher bodily cost. The low start narrowly beat constant plasticity on cost. Only seeds 903 and 906 preferred useful clues at the end in all three local groups. Four seeds give little basis for picking a winner.

## How close did they get?

Freeze gains before and after each history and replay the same 288 ordinary-control stress pulses for that seed. Apply a uniform perturbation of ±.000001 to each input. Sensitivity is the ratio of output to input difference norms after six steps. These probes are independent of the feedback computation. The audit also checks the derivative against finite differences on every actual visit.

| Initial gain | Final mean gain | Initial sensitivity | Final sensitivity |
|---|---|---|---|
| .8 | 1.132 | .242 | 1.232 |
| 1 | 1.132 | .780 | 1.231 |
| 1.2 | 1.140 | 1.490 | 1.259 |

Fewer than .1% of individual site updates reached the upper gain limit in each group. Individual sensitivities varied. In the middle group, only 437/1,152 live visits amplified the perturbation, yet their overall mean sensitivity was 1.256. Strong amplification on some visits outweighed damping on others. This is one disturbance direction over a short window.

## Harmonics and moiré

Squaring a projection onto a direction at angle θ gives a constant plus terms in cos(2θ) and sin(2θ). Thus stress already repeats twice around the body. The second harmonic of sensitivity settings accounted for 93.8–94.4% of spatial gain variation across groups, averaging each seed's fraction of centred sums of squares over time. That is a response to structure already in the input. No independent pair of slightly mismatched periodic patterns was demonstrated.

Following the [overlap experiment](../frankenbolt-harmonics/README.md), fit the centred second harmonic on the actual site angles and reverse its sign. This turns the component a quarter turn while preserving gain mean and variance. On recorded inputs the mean absolute change in local plasticity rate was about .018. In [one-write forks](phase.py), replace only the resulting memory correction and repeat the very next inspection with identical noise. Only one of 3,444 decisions flipped. Seed 906 from 1.2 bought a useful clue at visit 249 and avoided an empty dock. Turning the pattern for visit 248 made it skip that next clue. The fork ends at inspection. Accumulated effects of a sustained rotation are open.

## What the cells do

[Pandora](../pandora/regulation.py) uses the validated Horizon board via Mendel and the [same strip](../frankenbolt-stress-flow/README.md). Four seeds, 96 dock lessons, 288 free visits per clone. A paid clue adds .025 to both deficits. Two booths swap reliability halfway through. The third always pays. The hive is disconnected during learning. No dedicated reinforcement fields return.

The [new feedback](../volumes/regulation.py) runs on the 48 existing receptor sites. Six rounds of local mixing, gain and tanh carry a change in squared projected deficit. As before, its magnitude gates how strongly the last inspection contact remembers the signed prediction error. A second signal starts at one at every site and travels over the same links, multiplied by the local slope of tanh and gain. This is the derivative with respect to a common tiny input change. It is an internal sensitivity signal, with no external evaluator.

After each write the site adjusts log gain by −.04 times log sensitivity plus .02 times the sum of residual stress, negative stress reduction and a moving average of absolute prediction error. The average retains 80% of its old value. Gains stay in [.65, 1.45]. Signals affect the next visit. The feedback law, reference of one and all coefficients are designed. Only the resulting state develops. The uniform control averages the updated gains across sites. The constant-rate control ignores the pulse when writing.

## Replay

~~~powershell
python -B -m pandora grow "Let's try it. Let Frankenbolt self-regulate his criticality and run the same experiment again. Why do I keep thinking of harmonics and moire" --body Frankenbolt --test regulation --out regulation-fresh
python -B -m pandora verify frankenbolt-regulation/result
python -B frankenbolt-regulation/audit.py
python -B frankenbolt-reinforcers/forks.py --regulation
python -B frankenbolt-regulation/phase.py
~~~

All 24 midpoint restarts and the full fresh process replay matched the recorded run.
