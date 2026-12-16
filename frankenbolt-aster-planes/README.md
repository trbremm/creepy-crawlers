# Where does a question belong?

[Prediction](../log/2026-12-16/2023-aster-planes.md) · [Genome](genome.json) · [Live volume](../volumes/aster_planes.mjs) · [School](../pandora/aster_planes.py) · [Results](results.json) · [Lifetime 1601](life1601.json)

In [world 1603](locations.json), use the root question of bond 34. There, predicting local signed credit with its two branches reduced later squared error from .05138 to .04695. On neighbouring bond 39 that exact question raised it from .01442 to .02909, even with both answers calibrated on 39's own earlier returns. This example was selected after inspection. It illustrates how a useful distinction can fail elsewhere.

## Development

The [Mendel extension](../mendel/aster_planes.py) specifies the material, minimum evidence and depth. Aster's inherited memory still encodes angular harmonics. The new readers receive no band identifiers, prescribed grouping or elapsed age. All bonds see the same six coordinates at a return. These are previous planar velocity and delivered roll divided by drive, plus the surviving forecast change projected from the bonds back into the body plane using least squares and divided by its norm plus .01. Each bond scores the benefit of the memory for its own projection. Sign divides helpful and harmful examples. Magnitude weights the centres.

After at least three examples and .8 combined weight on each side, centres at least .20 apart induce their perpendicular bisector. The question is which centre the present context lies closer to. Each child inherits the parent's four fast and four slow displacements and starts its own evidence record. Subsequent traffic deforms each independently. The same rule can split each child once more. One site reads the whole benefit, two read its positive and negative parts, and the fourth receives only diffused signals. Its slow response weights a returning contribution to future bending. Every simultaneous return is read before the current consequences train the tissue. No live language model or externally chosen turn.

## Twin and interventions

Four 18 s worlds, seeds 1601–1604. All 428 roots and 726 of 856 children split. Random directions used the same evidence thresholds and depth budget, growing 746 second-level splits. The earlier harmonic comparison differs in material input and growth rule as well as coordinates. Counts below compare encoded commands on the learned brain's own saved sensory sequence. Stall and coverage are separate live twin measurements.

| Variant | Changed commands / 720 | Longest stall, mean s | Mean 4 cm squares |
|---|---:|---:|---:|
| Learned planes | 0 | 1.250 | 7 |
| Growth blocked | 72 | .925 | 7 |
| Random planes | 93 | .775 | 6.5 |
| Earlier harmonic reader | 74 | .850 | 7 |

67 of 72 changes against blocked growth came from world 1604. Matched projection RMSE ranged from .06365862 to .06366251. No navigation advantage established. All roots dividing raises a selectivity concern.

## Location controls

The [evaluator](../pandora/aster_planes.mjs) freezes a copy after nine seconds. Fitting the readers again with an orthogonal rotation mixing feature groups preserved the split structure, rotated axes and all later branch answers for the frozen questions. This checks the coordinate system of the learned classifier only.

For each eligible receiver, hold its outcome history fixed. Exchange only the root dividing plane and refit two conditional means to the receiver's first half, with one pooled pseudo-observation per side. Test on its second half. Of 419 eligible receivers, 138 did better with their own split than with their pooled mean. World-averaged MSE was .04209 own, .04205 mean neighbour, .04218 remote, .04210 random and .04093 pooled. The probes share the same four worlds. These are diagnostic readers outside the action path.

An additional [where probe](where.py) chose among a pooled answer, the seam's own question and neighbouring questions on seconds 9–13.5. On the final 4.5 s it scored .06430 against .06186 pooled, winning on 129/419 receivers. It chose a neighbour 369 times, itself 37 and the pooled answer 13. More candidates favour apparent winners on a short selection window. Results are in [where.json](where.json). A next test could require evidence for keeping a split on later returns before committing more tissue.

## Reproduce from the root

~~~powershell
python -m pandora verify frankenbolt-aster-planes
python -m frankenbolt-aster-planes.where
python -m unittest pandora.test_aster_planes pandora.test_aster_turtles
~~~

For a fresh study use the [recorded request](request.json) with python -m pandora grow, --body Frankenbolt --test aster_planes --out fresh-planes. The main verifier includes a separate worker restart midway through world 1601. No physical deployment.
