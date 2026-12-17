# Lumen · a brief memory of a blocked roll

A rolling Frankenbolt can mistake pushing hard for making progress. Lumen gives each of twelve directions a short memory of how much movement failed to come back. When the ball barely moves, the next roll bends away from those directions. A neighbouring direction inherits a little of the memory. The trace fades even if the ball changes map cells.

## Try one sensation

Use Python with NumPy and Node 22.17 from the repository root. These commands start a fresh offline worker. No robot, account, model or private recording is needed.

~~~powershell
python -m pandora.lumen_probe
python -m pandora.lumen_probe --returned 1
python -m pandora.lumen_probe --angle 90 --steps 8
~~~

Each command forks identical saved tissue just before the last reading. The second fork silences only the new connection to heading. With a simulated push along zero degrees and no movement, the two headings are 170° and 160°. With the full movement returned they agree at 84°. Rotate the blocked push to 90° and they give 281° and 292°. This is a fixed sensory replay. The full comparison below lets movement change the next sensation.

## What grows

[Mendel](../mendel/lumen.py) validates two frozen cards. [Lumen](genome.json) inherits the Spark II.1 map, adaptive exposure, aligned contacts, curiosity, effort, delay tissue, archive, ear, voice and brake. [Wide](wide.json) increases attraction to unvisited places and directional persistence and reads the new trace more weakly. Neither changes the active dashboard. The archive is available for requested rest. The moving trials contain no sleep or communication task.

The [new ring](../volumes/lumen.mjs) predicts each projected velocity from the previous velocity and the delivered roll using the inherited 210 ms lag. A positive deficit in the driven half of the ring excites that fibre. Motion relative to the inherited drive and the inherited impulse estimate attenuate the write. At each 100 ms sample, each fibre retains .72 of its previous value including .14 contributed by the average of its neighbours in place of its own value. The remaining .28 comes from the current input. The first angular harmonic opposes the inherited heading vector before angle readout. Speed and brake stay with Spark. These equations and gains are supplied. Experience supplies the twelve changing values and the inherited learned state. The trace is short-term memory with no explicit collision label, wall coordinate or turn instruction.

## Reproduce the comparison

~~~powershell
python -m pandora grow "Let's make the best frankenbolt brain ever with all the findings today" --body Frankenbolt --test lumen --out fresh-lumen
python -m pandora verify frankenbolt-lumen
python -m unittest pandora.test_lumen pandora.test_spark_ii1 pandora.test_spark_ii
python -m pandora.lumen_report
python -m pandora.lumen_report --pilot
~~~

Use a new output directory for growth. The report reads the committed [lives](lives.json) and checks the [means](results.json). The optional pilot reconstructs the exploratory board overrides from [the notebook](../log/2026-12-17/1544-lumen.md). Only the two validated cards enter the final comparison.

Seeds 3701–3708 each start in a corner of a 23.4 × 19.2 cm box and in the middle of a 1 m square. Each life runs 256 ticks with drag, pushes, changing light, sensor bias and motor lag. A stall is a powered step shorter than 0.4 mm. Coverage counts 16 mm cells visited by the true centre. The evaluator alone sees the true path. The earlier Aster stall test used a different threshold, room and motor cap.

The parent mutes the trace read. The Spark II comparison additionally cuts exposure, anchoring and impulse rejection. Matched replays Lumen's motor magnitudes into the parent subject to its own brake, retaining its own steering. This external diagnostic cannot qualify as a brain. Fixed disables adaptive effort in Lumen. NoCuriosity disconnects local curiosity. The first seed saves commands for both rooms and every arm. Its corner restart passes the saved midpoint and identical remaining packets to a new offline process and compares all outputs and final state by hash. The hive stays disconnected.
## Fresh rolling twins · experimental lead

Means over eight starts per room. Travel is in metres. The longest stall is measured in ticks per life.

| Corner start | Powered stall ticks | Longest | Cells | Travel | Mean command |
|---|---:|---:|---:|---:|---:|
| Spark II controls | 9.125 | 2.875 | 26.75 | .518 | 31.34 |
| Spark II.1 parent | 8.125 | 3.500 | 28.625 | .523 | 31.30 |
| Parent with matched commands | 7.125 | 3.375 | 28.25 | .533 | 31.15 |
| Lumen | 4.000 | 1.500 | 26.875 | .519 | 31.15 |
| Lumen without curiosity | 2.625 | 1.375 | 17.875 | .531 | 30.88 |
| Lumen with fixed effort | 10.750 | 3.250 | 22.25 | .430 | 24.05 |
| Wide | 10.875 | 4.750 | 29.00 | .513 | 31.07 |

All eight Lumen lives reached 4.5 cm from the start. Removing curiosity reduced stalls further but one life missed that distance and coverage fell by nine cells on average. Lumen beat the parent and the effort replay on stall count in seven pairs each and tied the remaining pair in each comparison. All 2,048 motor magnitudes matched in each room. Lumen lost 1.75 cells against the parent in the box. Both the stall gain and the coverage loss survive omitting any one seed.

In the open room Lumen and the parent tied on stalled ticks in every pair, averaging 0.5. Lumen visited 42.75 cells versus 44.25. Travel was .572 m in both after rounding. Under drag in the box, mean absolute speed error rose from .00898 to .00967 m/s. Keeping adaptive effort helped relative to fixed effort at higher motor output. No power measurement was made.

Use Lumen for this simulated corner problem. Keep the parent as the coverage reference. The predicted joint improvement failed. Try shortening only the trace after velocity returns, holding its initial peak fixed. Repeat on new rooms, including rotated walls and more sensor noise. These results establish neither physical transfer nor superiority across Frankenbolt tasks. Independent replication is pending.
## Dreamscape

Start from original Lumen. Fetch origin/codex/dreamscape-1217 if the Dreamscape commit is absent. The runner checks the source blob at 4136911f and loads only its unchanged rolling lane, without the other guests. Use a fresh directory per visit.

~~~powershell
python -m pandora.lumen_dreamscape spawn/local/level --level
python -m pandora.lumen_dreamscape spawn/local/planar
python -m pandora.lumen_dreamscape_report spawn/local/planar spawn/local/level
python -m unittest pandora.test_lumen_dreamscape
python -m pandora.lumen_dreamscape spawn/local/next --level --resume spawn/local/level/sleep-6.json
~~~

One visit covers six rooms, 18 simulated seconds each. Every room ends with externally scheduled lifetime replay. The next room starts in a fresh offline worker with the same animal's pose, velocity, last roll, clock and brain. The final sleep checkpoint stays untouched while copies try the next room. Local snapshots stay outside Git.

The [saved report](dreamscape.json) compares Dreamscape's usual planar packet with a model of an upright accelerometer. The latter converts the two planar readings to g and supplies a constant vertical 1 g. It cannot represent vertical shocks, spin or tilt. Both runs replayed 48 distinct episodes. The planar light map stayed blank. The modelled sensor enabled 1,080 light samples and six map rests. See the [limitations and controls](../log/2026-12-17/1614-lumen-dreamscape.md).
