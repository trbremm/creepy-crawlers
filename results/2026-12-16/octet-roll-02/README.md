# Frankenbolt's first roll with 32 volumes

[Prediction](../../../log/2026-12-16/0000-octet-roll-prediction.md) · [Genome](genome.json) · [Live trace](live.jsonl) · [Comparisons](results.json) · [Pandora route](../../../pandora/octet_roll.py)

From rest, the simulated ball rolled 8.023 mm over 4.8 s, finishing 5.839 mm toward negative x and 5.103 mm toward negative y. Its peak speed was 3.111 mm/s. On every transition from tick 64 to 240 the requested velocity swung more than 90 degrees. The same 176 swings appeared with input blanked. A slow drift survived the alternating requests.

Mendel compiled the previous 256-piece strand. Each volume has independent live state. Every 20 ms the first volume receives measured planar velocity divided by the inherited 0.045 m/s drive. The last volume's arrow times that drive requests rolling velocity. The adapter converts to speed and heading and caps speed at 0.65 m/s. The existing rolling twin advances four 5 ms substeps. No injected first heading, clocked steering, hardware, position input, light or acceleration channel. The initial command came from the field's baseline.

With velocity zeroed the path was 6.946 mm. The first arrow difference above 1e-10 field units reached volumes 1 through 32 at ticks 3, 5, 7 through 65. Midpoint disconnection left 2.443 mm of drift. Disabling delivery left the ball stationary. Raising rolling drag from 0.24 to 2.4 reduced travel to 4.277 mm and changed intent on tick 65. Motor delivery matched the allowed command throughout the intact run.

The brain and simulator resumed at tick 110 from tissue state, pending arrows, position and velocity. All remaining rows and final tissue state matched. A fresh process replayed all five cases exactly. No attempted hive calls were recorded. Resting spring lengths stayed fixed. No learning, goal seeking or complete T1 capability established. The first launch stopped before simulation on a process guard mismatch recorded in the sibling octet-roll directory.

Replay from repository root with Python and Node 22.

    python -m pandora verify log/2026-12-16/octet-roll-02 --goal Frankenbolt

For a fresh experiment choose an unused output directory.

    python -m pandora grow "Frankenbolt" --body Frankenbolt --test octet_roll --out octet-new-run
