# Robot parts shelf

## Grow the listening Frankenbolt

[Edit the genome](listening.json) · [Compiled board](listening.compiled.json) · [Evidence and limits](../../log/2026-12-14/0232-growing-listening-frankenbolt-from-robot-genes.md)

**Can it change its mind while parked?** From the repository root try these two runs. Watch the carrier at tick 49 and the first push after the word *here*.

~~~powershell
node sphero/play_robot.mjs
node sphero/play_robot.mjs 24 12 39 57 1
~~~

The arguments set the first flash of the new rhythm, its period (8, 12 or 16), the stop and here ticks, and the offset of the **earlier** flashes (0–7). The default offset is zero. Both runs receive identical flashes from tick 24. Both hear incomplete four-knock words at 39 and 57. The first carries a positive pulse on B through the fold. The second carries it on A and moves the detector to D. Both push at 60, 72 and 84. Try offset 5 for a negative pulse on A.

In the [compiled twin](../../docs/frankenbolt/compiled.html), choose **Restart one tick late**. The first three flashes move to 1, 9 and 17. Watch the top left cell at tick 49. The preceding cell takes over detection when the old detector is occupied, so the carrier is one step into its new lap. The forecast already issued on the edit tick stands. Run `node sphero/check_clock_alignment.mjs` to check the next four intervals across all eight offsets, three periods and both parking conditions. [Timing investigation](../../log/2026-12-14/1220-repairing-frankenbolt-phase-at-the-clock-join.md)

~~~powershell
python -m volumes robot volumes/robots/listening.json --out my-listener.json
python -m volumes verify my-listener.json
node sphero/play_robot.mjs 24 16 39 61 0 my-listener.json
'{"x_m":1,"beat":true,"knocks":[0,250,500,1700]}','null','{"x_m":1,"beat":true}' | python -m volumes run my-listener.json
python -m unittest volumes.test_robot_live
~~~

The [linker](../robot_live.py) orders the following parts by their wires, then feeds their flags into the scalar compiler. Each gene gets a fresh instance. The [runtime](../robot_live.mjs) pins local source and weight files by digest, so keep the repository with this board. It requires Node. The comparison shares the underlying organs with the original toy. It checks wiring and state continuity.

| Gene | What grows or runs | Reusable port |
| --- | --- | --- |
| `adaptive_clock` | [Brain and Ring](../../docs/frankenbolt/live.js) with the signed seed checked against a fresh compiler fold. The position mode preserves a carrier during rewiring. The live mode uses splice and hold. Fixed disables edits. | Binary beat → predicted tick. Forecast precedes sensing. A confirmed change can edit the following tick. |
| `tap_ear` | [Frozen hard field](../../docs/bolt/tapear-weights.js), seed 11, through [TapEar](../../docs/bolt/tapear.js) | Optional stationary recording → times, scores and detected peaks |
| `knock_ear` | [Listener](../../docs/frankenbolt/listening.js) assembles a unique five-knock shape from incomplete lessons for each word and grows delay contacts at startup. | Isolated phrase in ms → word or null. A separate stationary result uses the field peaks to probe a weak missing knock. Bind sensor to null to omit that branch. |
| `word_is` | One label comparison per copy | Recognized word → match flag |

Two word readers set and clear a copy of the memory part. Its output, named `reverse` by the original port, now means parked. A second memory holds travel direction. The inhibitor gates movement while the clock keeps advancing. The genome routes *stop* and *here* to the latch. *Again*, *me*, unknown phrases and stationary readings leave it alone. Try copying the pulse gene with a fresh id and setting its beat input to false, then wire the stroke to that copy. Update replay expectations only after predicting the changed pushes.

One input frame is 200 ms. Supply numeric arena `x_m`, Boolean `beat`, and optionally `knocks` as a completed isolated phrase in increasing milliseconds or `recording` as an array of stationary samples with increasing `t` in seconds and `x,y,z` in g, including a quiet calibration second. A null line resets the board. The phrase is presented on the frame when it is available. These are batch ear readings. Continuous segmentation and hearing through self-motion remain open. The live body emits signed twin speed only. The compiler references the existing growth, surprise and routing rules, which are designed scaffolding.

## Fixed clock and direct motor examples

**When does a pause change the route?** Try taking away two ticks, then just one.
Run from the repository root with Node and Python. Both experiments stay offline.

~~~powershell
node sphero/check_robot.mjs volumes/robots/frankenbolt.compiled.json 7 9
node sphero/check_robot.mjs volumes/robots/frankenbolt.compiled.json 8
~~~

Each command runs a baseline and then parks on the numbered ticks. The first turn comes at 136 either way when you skip 7 and 9. Skip 8 alone and it comes at 144. The pulse is brief. Parking blocks that push while the pulse continues around the ring. Try your own tick numbers from 0 to 399.

The [comparison](../../sphero/check_robot.mjs) runs a separate rolling twin for each controller, matching drive, x and velocity against [Frankenbolt in fixed mode](../../docs/frankenbolt/live.js) every tick. Its changing rhythm, ear and growth rules remain in the original toy. Both twins use the same planar physics.

## Build and inspect

~~~powershell
python -m volumes robot
python -m volumes robot volumes/robots/frankenbolt.json --out my-bolt.json
python -m volumes verify my-bolt.json
'{"x_m":1,"park":false}', 'null', '{"x_m":3,"park":false}' | python -m volumes run my-bolt.json
python -m unittest volumes.test_robot
~~~

Choose a fresh output filename for each build. The stream takes one observation per line. A null restarts all state. The exact runner uses integers or quoted fractions and returns signed metres per second here. The example prints 18/25 and -18/25.

| Genome | Compiled board | Observation and command |
| --- | --- | --- |
| [Fixed Frankenbolt](frankenbolt.json) | [Twin](frankenbolt.compiled.json) | Arena x in metres, park flag → signed speed. Each tick spans 40 × 5 ms. |
| [BOLT direct](bolt_direct.json) | [Worker](bolt_direct.compiled.json) | Locator x in metres from the start → left and right signed motor units. One tick per observation, nominally 100 ms. |

The two examples share a nominal 1.6 second beat. The direct example uses a 16-tick ring, relative bounds of ±0.25 m and a test amplitude of 12. These are synthetic test choices. A motor unit has no measured conversion to twin speed here.

## Make another genome

Give each gene an id, a part name, named inputs and any parameters. Order is free. Connect a body input with `@x_m`, another gene with `edge.high`, a flag with true or false, or a neutral normalized drive with 0. Bind every body output. Include a case with expected values for each output. The [front end](../robot.py) checks units before lowering the graph into [scalar compiler](../engine.py) modules. The artifact records the genome digest, body contract, executable schedule and replay.

| Part | Inputs and parameters | Output and state |
| --- | --- | --- |
| clock | period 8, 12 or 16 | tick flag starting at 0, from the [folded signed ring](../genome.py) |
| limits | x, low and high in metres | low and high flags, strict outside only |
| memory | set and clear flags | reverse flag, initially false, clear wins |
| stroke | tick and reverse flags | normalized drive of +1 or −1 on tick, otherwise zero |
| inhibit | stop flag and normalized drive | zero while stopped, otherwise the incoming drive |
| speed | normalized drive and positive mps scale | signed speed in m/s |
| differential | normalized drive and turn, integer limit 1–255 | left uses drive minus turn, right uses drive plus turn. Clip each to ±1 then scale by limit. |

Try changing the heading gene's set input to false in a copy of the twin genome. The existing tick 16 check should now fail. Predict the new sign before changing the expectation. To make the direct example turn on the spot, put 0 on drive and connect push.drive to turn, then adjust the expected left signs. The [tests](../test_robot.py) exercise both changes.

## Physical handoff

The [worker adapter](../../sphero/robot-controller.mjs) reads the path in `BOLT_ROBOT_ARTIFACT` and exports the existing direct controller callback. The [streaming backend](../robot.mjs) checks the compiled payload digest, body and ports and replays its cases at creation and reset. It reads position[0] and a consecutive frame number. The direct board has no park signal. Try a single synthetic frame through the worker in PowerShell.

~~~powershell
$env:BOLT_ROBOT_ARTIFACT = "volumes/robots/bolt_direct.compiled.json"
'{"sample":{"position":[0,0]},"frame":0}' | node sphero/controller-worker.mjs sphero/robot-controller.mjs deploy
Remove-Item Env:BOLT_ROBOT_ARTIFACT
~~~

This worker alone has no Bluetooth connection. The [hardware host](../../sphero/README.md#bolt-deployment) owns arming, sample age checks, rounding, independent motor caps and shutdown. The example requests motion on its first frame. Physical qualification remains open for locator direction and drift with stabilization off, sensor timing, motor response, balance and stopping. A dropped or delayed sample changes the physical beat duration.

Only the clock develops from a fold. The remaining operations and both genomes are designed scaffolding. A learned replacement must inherit the same observed inputs and output units, pass independent replay and reset checks, then demonstrate its behavior on a measured body. [Research record](../../log/2026-12-14/0221-compiling-a-robot-parts-shelf-from-a-genome.md)
