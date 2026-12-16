# When does one write reach a motor?

Try [tick 7](windows.json) of [life 301](life301.json). Clone Aster 0.7 seconds after birth. Suppress only the extra gland influence on one memory write. Restore the connection immediately. Feed both the original sensations. At 1.3 seconds the twin would receive speed 20 and heading 219° from the original, 218° from the sibling. At 9 seconds the same cut alters the next forecast but never reaches a different rounded command before the end. [One-step details](probe.json).

## From material to action

[Prediction](../log/2026-12-16/1808-aster-glands.md) · [Mendel](../mendel/aster_glands.py) · [Glands](../volumes/aster_glands.mjs) · [Aster](../volumes/aster.mjs) · [School](../pandora/aster_glands.py) · [Trials](trials.json) · [Means](results.json)

Adapted from the gland experiment on local branch research/frankenbolt-glands at 9f63328d. The dock's recovery deficits have no direct counterpart in this body. Here the two caps predict persistence of fast seam load magnitude and local movement familiarity. These are proxies for strain and repetition. Each cap occupies 12 connected sites at one pole. Each site adjusts sensitivity with a bounded normalized delta rule against the next measurement. Two independent fluids diffuse over all 48 sites with distance weights, retaining 80% per step. Divide by the local steady response to unit secretion, then average the two ends of each bond.

Each cap drives a designed oscillator at 1 Hz plus up to 0.33 Hz from mean secretion. Their phase difference sets a shared window (1 + cos Δφ)/2. With m equal to 0.8 times that window, x local strain fluid and y local familiarity fluid, Aster multiplies seam pressure by 1 + mx, oriented memory write rate by 1 + m(x+y)/2 and recalled velocity correction by 1 − my. The two original memory rings stay unchanged. Prior fluids set the gains before new evidence arrives. There is no supplied turn, world coordinate or evaluation signal. The beat is a designed analogy to temporal moiré. Its timing depends on experience.

## Paired shoeboxes

24 fresh seeds, 301–324, 18 seconds each. Mean seconds of powered motion below 1 mm per 100 ms interval and longest consecutive such spell. Coverage counts 4 cm squares. Error is mean normalized projection RMSE on the same unmodulated Aster packets per seed. Lower is better for both stall measures and error.

| Variant | Longest | Total stalled | Coverage | Matched error |
|---|---:|---:|---:|---:|
| Aster | .875 | 4.396 | 6.25 | .055580 |
| Beat | .896 | 4.392 | 6.42 | .055115 |
| Constant half window | .725 | 4.167 | 6.46 | .055112 |
| Inverted | .813 | 4.213 | 6.58 | .055227 |
| Spatial means | .896 | 4.413 | 6.42 | .055114 |
| Fixed secretion sensitivity | .925 | 4.350 | 6.50 | .055121 |
| No deformation modulation | .900 | 5.958 | 3.88 | .055165 |
| No forecast modulation | .771 | 4.221 | 6.79 | .055635 |
| No write modulation | .833 | 4.442 | 6.42 | .055113 |

The predicted stall advantage failed. Beat shortened 9 longest spells, tied 8 and lengthened 7 against Aster. Constant half shortened 8, tied 10 and lengthened 6. No clear universal winner. Beat improved matched forecasting in 22/24. Removing recall modulation left 8/24 improvements. Spatial detail and adaptive secretion added little here. Cutting deformation modulation produced deceptively low error on its own trajectories (.032299) alongside reduced exploration. Common inputs remove most of that apparent advantage.

The follow-up [sweep](windows.py) removes one write gain at each tick 1–169 and looks for the first changed rounded command within the next second on identical packets. There were 1/46 changes below .25 window opening, 4/50 from .25 to below .75 and 17/73 at .75 or above. These overlapping probes share a lifetime. Larger windows explicitly amplify writes. This demonstrates transmission through the motor interface, without establishing useful timing. Constant half does not equalize total exposure. Next compare the same gain sequence shifted in time on identical inputs.

## Replay from the repository root

~~~powershell
$goal = python -c "from pandora.aster_glands import GOAL; print(GOAL)"
python -m pandora grow "$goal" --body Frankenbolt --test aster_glands --out fresh-aster-glands
python -m pandora verify frankenbolt-aster-glands
python -m unittest pandora.test_aster_glands pandora.test_aster
python -m frankenbolt-aster-glands.probe
python -m frankenbolt-aster-glands.windows
~~~

The main verifier covers the genome, trials, life 301 and a fresh worker restart halfway through that life. Run the two follow-ups separately. Muted glands reproduced the parent trial outputs. The original Aster source fingerprint was refreshed for the optional coupling and its prior evidence replayed unchanged. This branch is twin-only. No hive, Bluetooth or console change was needed for the lives.
