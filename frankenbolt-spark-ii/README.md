# Spark II · what brings Yin back to a new place?

Simulation lead. Mendel grows 41 × 41 × 12 local direction sites on the
existing 65,536 coincidence sites, with sparse allocation. The older ear,
Atlas, archive, lifetime rest, effort gain and brake are inherited. A site
receives a local address from integrated velocity in 16 mm cells. Address
reuse overwrites old sites. A physical reconnect starts a new map because
the body can be picked up. Previous maps remain in the session checkpoints.

The supplied material law learns how little motion came back along each
delivered direction. That pressure spreads to neighbouring directions.
A second input favours less sampled neighbours and sites with unresolved
light or vertical acceleration changes. Local sums and counts estimate
the two signals. A running input magnitude reduces each signal's influence
on prediction error. This calibration acts on exploration only. The original
thump ear is unchanged. The recurrent direction layer projects to a heading.
The parent supplies speed, motor suppression and the initial direction.
The curiosity drive and update equations were designed into the genome
and runtime. No automatic stopping policy or autonomous sleep was learned.

## Repeat the simulation

Use Node 22 and the lab Python from the repository root.

~~~powershell
python -m pandora grow "Let's do that. Give Yin Spark II and try it in simulation first" --body Frankenbolt --test spark_ii --out fresh-spark-ii
python -m pandora verify frankenbolt-spark-ii/paired
python -m unittest pandora.test_spark_ii pandora.test_spark_live
~~~

Each 19.2 s trial has 192 observations and 20 physics steps per observation.
The same initial velocity, sensor noise seed, surface schedule and motor
response are paired across arms. Applied commands are rounded. The floor
has a deterministic light and vibration texture. A drag interval starts at
tick 64 plus seed modulo 9 for 54 ticks. No position, stall label, seed or
surface schedule reaches the brain. The network is disabled in the worker.
A fresh worker replays a lifetime dream and eight observations at tick 128.

The lower corner used seeds 2911, 2927 and 2942. Transfer used 2953, 2969,
2982 in the opposite corner, a side corner and a larger open arena.
See paired/trials.json and paired/transfer.json. The spark arm silently
records a map for grading while bypassing the new steering. The noCuriosity
arm retains pressure and directional persistence. All modes train from birth.

| Nine corner starts | Spark | Spark II | Curiosity muted |
|---|---:|---:|---:|
| Moved over 45 mm from start | 6 | 9 | 9 |
| Mean powered steps below 0.4 mm | 76.67 | 4.78 | 4.33 |
| Mean occupied 16 mm cells | 9.11 | 19.44 | 14.11 |
| Mean travel in cm | 19.53 | 37.64 | 38.71 |
| Mean motor command | 48.87 | 32.23 | 31.32 |
| Mean final map error | .19293 | .14838 | .16965 |

The evaluator queries 64 common relative positions and scores squared error
on normalized light and vertical acceleration. Unvisited locations predict
zero change. This measures coverage and recall together. It is an in-room
map test with access to exact probe addresses, not a future forecasting or
navigation test. Side-corner error rose from .17032 without curiosity to
.17635 with it. Open-floor mean absolute speed error under drag was .00729
m/s versus .00770 for Spark. Motor budgets were measured, not matched.

## Crossing a place boundary · simulation lead

Spark II wrote resistance in one cell and read another on 344 of 2,291
powered returns. All 344 ended with forward velocity along the roll.
Reading the old cell changed 218 rounded headings. Across 36 fresh corner
pairs at matched effort it reduced total stalls but increased repeat visits.
Keep the arrival read. See the [experiment and controls](../log/2026-12-17/1140-spark-boundary.md)
and [saved observations](boundary.json). Run python -m pandora.spark_boundary_report.

## Private Yin lineage

With the existing episodic fork and its exact adaptive parent, the local
operator can stage once with python -m pandora.spark_ii_live PATH_TO_FORK.
The private seed remains separate. Before any physical run, python -m
pandora.spark_ii_yin replays simulated copies from the seed. The optional
dashboard environment value PANDORA_YIN_CORE=spark_ii loads that lineage.
No service is started by these experiments.
