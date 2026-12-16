# Can a seam learn the space for a question?

[Prediction](../log/2026-12-16/2058-aster-chart.md) · [Mendel](../mendel/aster_chart.py) · [Volume](../volumes/aster_chart.mjs) · [School](../pandora/aster_chart.py) · [Controls](../pandora/aster_chart.mjs) · [Means](results.json) · [Frozen sites](held.json)

## Starting points

The sleep study at 2ffd86c6 (frankenbolt-sleep/dreams/README.md) expanded the question span with products but did not reliably protect choices. The [voice study](../frankenbolt-voice/README.md) found that sensitivity to scale could look like geometry. The surprise study at b6d5b295 (frankenbolt-surprise/README.md) distinguished a useful exception from a valid prediction. This experiment therefore controls width, signal strength and addresses, and scores magnitude separately from signed credit.

## What moved

Each of 107 bonds starts with identical pairs of unit directions, separately adaptable for three jobs. Inputs are previous velocity and delivered roll (4), their local projections (2), prior bend, familiarity, fast and slow load, relative phase and gland levels (8), and the recalled correction and joint contribution of the returning memories (2). The vector is divided by the square root of one plus its squared length.

Project onto two learned directions. Map each projection to an angle by doubling it. Read sine and cosine at each angle, divide all four channels by the square root of two. This fixes total squared excitation at one. Both the fixed and plastic versions update a four-weight reader. In the plastic arm, the local prediction residual also deforms the projection directions through the derivative of the angular response. A fast trace relaxes toward this gradient, then bends the two directions, which are renormalized. The genome supplies the material law, the 16 inputs, initial directions and two circles. Only the directions and readout adapt. No external model supplies a decision.

The jobs are predicting a bounded velocity residual, estimating the signed benefit of keeping the returning writes, and estimating its absolute size. The latter two are updated only on returns. Only motion and signed feedback push the next deformation. There is no claim of discovering dimensionality or topology. The earlier receptors remain in parallel for a comparison. They only actuate in the legacy arm.

## Frozen predictions

Eight new worlds, 1801–1808, 18 s, three arms each. Freeze copies at nine seconds. Train the fixed-axis readout on the same first-half inputs as the plastic one. Score later inputs on the plastic sibling's trajectories. Lower mean squared error is better within each column.

| Reader | Motion | Signed benefit | Magnitude |
|---|---:|---:|---:|
| Frozen running mean | .086524 | .077286 | .048232 |
| Earlier body | .082295 | .078474 | .048528 |
| Earlier mixed | .079720 | .079732 | .047506 |
| Earlier relational | .091074 | .078028 | .048507 |
| Same four channels, directions fixed | .086539 | .079964 | .050669 |
| Plastic directions | .086398 | .079954 | .050638 |

Signed credit improved against fixed axes in seven worlds, but lost to the running mean in eight. Replacing the two axes by those developed for motion was worse in only four worlds. For motion, the mean angular displacement was 1.60° at midpoint. World 1805 bond 102 reached 21.43° averaged across both directions. Signed and absolute credit moved .72° and .84° respectively. For local checks use the per-site errors and axes in held.json. Other-site tests shift by 37 sites. Other-job tests exchange motion with signed credit or use motion axes for magnitude.

## Movement

In [free twin trials](trials.json), adaptive coordinates covered 7.125 grid squares on average, compared with 6.625 for both alternatives. Mean longest powered stalls were 1.313 s plastic, .975 s fixed and .875 s legacy. In world 1803 the plastic sibling visited one extra square but stalled for 3 s versus 1.1 s. On identical packet histories, fixing the directions changed 778/1,440 rounded commands. That control changes later deformation too. These observations do not support replacing the earlier body.

## Can a fresh reader use the learned directions?

The [post-hoc refit](refit.py) freezes axes after 90 frames, discards the original readout, fits a centered four-channel ridge reader with unit penalty on the next 45 frames and tests on the final 45. It repeats all adaptive lives and checks their recorded outcomes. Signed credit won against the initial fixed directions in only 2/8 worlds (.112545 vs .112525). Motion won 4/8 and magnitude 6/8. All three learned maps scored worse on average than the calibration mean. Seven alternative fixed initializations averaged .099221 for motion against .104245 learned. Sensitivity to initialization remains open. See [per-world results](refit.json). Different test intervals prevent direct comparison with the first table.

## Replay

~~~powershell
python -m pandora verify frankenbolt-aster-chart
python -m frankenbolt-aster-chart.refit
python -m unittest pandora.test_aster_chart pandora.test_aster_receptors
~~~

For a fresh study pass the [recorded request](request.json) to python -m pandora grow with --body Frankenbolt --test aster_chart --out fresh-chart. The main verifier includes a separate worker restart midway through the first adaptive life. No hardware run or change to the live catalogue.
