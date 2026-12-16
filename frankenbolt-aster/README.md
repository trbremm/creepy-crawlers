# Frankenbolt · Aster

[Prediction](../log/2026-12-16/1657-aster-consolidation.md) · [Genome](genome.json) · [Mendel](../mendel/aster.py) · [Live volume](../volumes/aster.mjs) · [Pandora](../pandora/aster.py) · [Console](../pandora/BOLT_DECK.md)

**Experimental.** The inherited want is exploration. Choose Aster in the T1 brain catalogue. It has a separate memory branch. The default stays Rings. No live hardware run was performed for this study.

## What changed inside the body?

The original two field rings, signed seams, deformable resistance, load following, effort fatigue and delayed cloud still supply Storm's first movement and full body interface. Mendel adds an oriented memory at each of its 107 bonds. Aster uses the same worker in the console and the school. The twin sends velocity, acceleration, speed, applied roll and constant light. Only the evaluator sees position. The body still has no light target.

1. Project a first-order velocity estimate onto each bond. The 210 ms motor time constant is supplied from the nominal twin. The local key contains the first two angular harmonics of the delivered roll relative to the preceding velocity. It uses no current velocity target.
2. Read the experienced face of the existing deformation to correct that estimate. After observing velocity, write the forecast and observed residual on opposite faces as their half-sum and signed half-difference. Disconnecting motor feedback or odometry breaks the pairing.
3. Filter the difference between requested and felt velocity, adjusted by prediction error, over 350 ms and 3 s. The resulting signed load deforms the same springs that feed the field. The seam's current orientation sets the sign. No branch orders a turn. Closing this connection is a designed operation.

This adapts [Horizon relative correction](../frankenbolt-horizon/DESIGN-SCHOOL.md) and [source separation](../frankenbolt-horizon/ORIENTATION.md) to velocity at body cadence. It does not import the acceleration school's scores or simulate unexecuted alternatives. Search and judging remain outside the animal. Paired planar clouds would lose body ports. Growth and delayed judgement remain experimental controls in their own schools.

## Closed-loop comparison

The [development sweep](development.json) used four starts. I selected compliance 1.6 for the lowest average stall duration. The [exam](trials.json) then used seeds 101–112, 18 seconds each, 100 ms samples, variable start, motor lag, drag and restitution in the same 30 × 23 cm enclosure. Each animal started fresh. The simulated transport rounds headings to degrees and caps rolls at 20 units. A stalled interval means powered displacement below 1 mm in 100 ms. Coverage counts distinct 4 cm squares sampled by the centre. The saved paths are thinned to one point per half second in millimetres.

| Brain or cut | Squares | Powered stall seconds | Longest stall seconds |
|---|---:|---:|---:|
| Fatigue | 5.25 | 7.29 | 2.34 |
| Soft cloud | 5.83 | 6.75 | 3.85 |
| Storm | 6.17 | 4.39 | 1.08 |
| Aster | 6.75 | 3.95 | 0.63 |
| Aster with feedback muted | 6.17 | 4.39 | 1.08 |
| Without signed moment | 6.83 | 4.43 | 0.86 |
| Without learned correction | 7.25 | 4.00 | 0.70 |
| Fast trace only | 6.17 | 4.58 | 0.89 |

Compared with Storm, Aster shortened the longest stall in 10 worlds, tied once and lost once. Coverage improved in six, tied in four and fell in two. In seed 112 the longest stall fell from 1.5 s to 0.4 s. In seed 108 it grew from 0.3 s to 0.4 s. Muting the new feedback recovered the sampled parent trajectories. The simpler uncorrected version visited the most squares. The results support short-stall recovery in this arena. They do not establish a general winner.

## Reality check and restart

The [four saved T1 sessions](replay.json) supplied 957 fixed frames. On each, a fresh worker restored the midpoint state and exactly reproduced subsequent outputs and the final state. A console reconnect instead clears the clock, the last velocity, the fast trace and packets in flight. It preserves learned faces and slow deformation. The test transport and browser checks use no device.

Forecast error is root mean squared bond projection error divided by nominal drive. On the same Aster histories the correction reduced the mean of per-world errors from 0.0670 to 0.0597 in simulation, improving 11 of 12 worlds. It **worsened all four recorded sessions**. Those samples came from another controller. They cannot establish how Aster would drive T1. Compare timing and odometry noise against a fixed forecast before promoting it.

## Reproduce from the repository root

Use Python with NumPy and Node 22.17 or compatible. Choose a fresh output directory for growth.

~~~sh
python -m pandora grow "Create a new state of the art brain for frankenbolt that consolidates all the best results from today's research" --body Frankenbolt --test aster --out aster-repeat
python -m pandora verify frankenbolt-aster
python -m unittest pandora.test_aster pandora.test_deck
~~~

The browser test additionally needs Playwright and local Chrome. [Results](results.json) and [request](request.json) bind the run to its recipe and source. No LLM is in the perception, memory or action loop.
