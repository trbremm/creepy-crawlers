# Where does Aster grow receptors?

[Prediction](../log/2026-12-16/2039-aster-receptors.md) · [Genome](genome.json) · [Mendel](../mendel/aster_receptors.py) · [Volume](../volumes/aster_receptors.mjs) · [Pandora](../pandora/aster_receptors.py) · [Results](results.json) · [Frozen tests](held.json)

## Follow a receptor

In world 1706, site 83, the memory reader expressed an internal receptor at nine seconds. Its strongest weights were on the cosine of the phase difference and the seam's bend. Over the next nine seconds the error was .07468 against .07541 without the response. Only two pure internal receptors were active at the midpoint across eight worlds. The other did worse. Look for an index of 2 in the organ record of the sixth world's second job in held.json. In [world 1701](life1701.json), events give bond, job, previous and new receptor index (−1 means unoccupied) and the new axis.

## What develops

A direct experimental branch of Aster Survival. Each of 107 bonds has two receptive surfaces. On each, five provisional sensitivities start at zero. One estimates the bounded local velocity residual against the nominal motor response. The other estimates whether the combined returning traces improve this bond's forecast, through signed normalized error reduction. The second updates only on returns. The first uses each connected observation. The targets are deliberately different, so compare errors within each job.

Mendel fixes five possible spaces. Body uses the previous velocity and delivered roll. Local projects those onto the bond. Inside uses prior bend, familiarity, fast and slow load, relative gland phase as sine and cosine, and two local fluid levels. Mixed combines body and inside. Relation uses the projected roll minus velocity and contrasts between forecast correction and the surviving trace. This last space includes internal memory. Body-only controls restrict expression at this new layer. They retain Aster's inherited internal mechanisms.

For each space, the current signal times the prediction error deforms a fast sensitivity vector. The accumulated change becomes a slower one. Before the update, compare squared loss to a running local mean. A discounted advantage normalized by the square root of discounted squared advantages controls expression. After ten examples, a score above 1.5 can grow a receptor in an empty slot. The receptor inherits the slow direction and follows it plastically. Scores below .25 release it. These are engineering choices, not statistical significance thresholds. A response bends that same bond after the current command. The new layer has no heading, location label, elapsed-time input or external evaluator score. The inherited solver still advances in fixed steps.

We supplied the sites, inputs, learning rule and two jobs. The tissue selected which slots to occupy and learned the sensitivity axes. Growth allocates a persistent receptor at an existing site. It does not create physical sensors. The 1,831 expression events include 303 direct replacements. Another 655 events emptied a slot. 873 receptors remained active at the end.

## Frozen copies and location

The [school](../pandora/aster_receptors.mjs) freezes a copy of every receptor halfway through each 18 s life and asks it to predict later outcomes from the same ongoing history. The live copy keeps learning. Scores are mean squared error averaged within each world then across eight fresh worlds 1701–1708. Each forced space below uses the provisional slow sensitivity. Expressed uses the actual receptor or baseline where absent.

| Space | Motion | Memory credit |
|---|---:|---:|
| Running mean frozen at midpoint | .06892 | .07959 |
| Body | .05227 | .08193 |
| Local | .05261 | .08039 |
| Inside | .06345 | .08137 |
| Mixed | .05394 | .08176 |
| Relation | .05475 | .07982 |
| Expressed | .05242 | .07976 |
| Expressed, shifted by 37 sites | .06513 | .07969 |

The shift moves receptor type and axis together, retaining the receiving inputs and baseline. Local expression beat relocated expression in all eight worlds for motion. Both internal-only and body-only provisional sensitivities improved over baseline in all eight worlds for motion. Memory credit remains unresolved. Candidate dimensionality and conditioning differ. This is a comparison under one shared learning law.

## Does a mixed receptor use the internal state of this moment?

The [alignment probe](alignment.py) replayed all eight histories and isolated the 155 mixed motion receptors active at midpoint. They occurred in four worlds (9, 60, 43 and 43). Hold the normalized body components and the frozen receptor fixed. Circularly shift only the eight normalized internal components together by 1, 7, 23, 45, 67, 83 and 89 frames. Average the seven losses. The correct pairing won at 130 of 155 sites and in each represented world. Mean error per site was .05331 paired, .05441 shifted, .05849 zeroed. The zero control here retains the original body scaling. The main noInner control renormalizes body inputs after removal. See [per-site results](alignment.json). This post-hoc intervention concerns a selected subset sharing four histories. It cannot establish that the mixed layer improves movement.

## What happened to the whole animal?

| Twin | Mean longest powered stall | Total stalled | 4 cm squares |
|---|---:|---:|---:|
| Full | .663 s | 4.188 s | 6.25 |
| New output muted | 1.013 s | 4.538 s | 7.00 |
| Body or local expression only | .488 s | 3.700 s | 7.00 |

Muting changed 1,326 of 1,440 rounded commands on identical input histories. The full model's original velocity forecast error was almost unchanged on matched packets. Body-only expression performed best on stalls. No overall control advantage for the richer design. These were offline twins with the hive disconnected.

## Reproduce from the root

~~~powershell
python -m pandora verify frankenbolt-aster-receptors
python -m frankenbolt-aster-receptors.alignment
python -m unittest pandora.test_aster_receptors pandora.test_aster_survival
~~~

For a fresh study use the [original request](request.json) with python -m pandora grow, --body Frankenbolt --test aster_receptors --out fresh-receptors. The verifier includes a separate worker restart midway through world 1701. The alignment replay is a separate follow-up.
