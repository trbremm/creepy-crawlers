# Lumen after a successful push

When a roll starts working again, should Lumen keep resisting that direction? The [new ring](../volumes/lumen_release.mjs) changes only the retention of previous pressure. The [Mendel card](genome.json) retains Lumen's map, curiosity signal, strength, brake and effort response. No sleep, device, model service or private checkpoint is needed.

## Try a blocked roll

~~~powershell
python -m pandora.test_lumen_release
~~~

From the same saved brain after seven blocked pushes, change only the next velocity. The second fork disconnects the new decay. To try another velocity, edit the five pairs in the [probe](../pandora/test_lumen_release.py). Velocities are metres per second.

| Velocity after pushing east | Trace remaining relative to Lumen | New heading | Original heading |
|---|---:|---:|---:|
| Still | 100% | 170° | 170° |
| North at 1.2 cm/s | 100% | 166° | 166° |
| West at 1.2 cm/s | 100% | 171° | 171° |
| East at 1.2 cm/s | 55% | 163° | 166° |
| East at 2.4 cm/s | 31.4% | 160° | 166° |

A successful return means positive velocity along the delivered roll. Divide that speed by half the inherited drive and raise the result to the fourth power to get x. Each of the twelve directions sheds 0.9 × x/(1+x) of its retained pressure, discounted by the inherited external impulse estimate. A large apparent shove can therefore release less than a slower roll. This supplied rule uses neither a collision label nor a world position. It changes neither the new pressure write nor the longer-lived place memory. The old module stays intact so its archived source audit can still replay.

## Compare movement

Use the lab Python and Node 22.17 in the repository root. Growth needs a fresh output directory.

~~~powershell
python -m pandora grow "Let's do that. Let Lumen forget resistance faster once he starts moving again and see if we can get his curiosity back without losing his ability to escape." --body Frankenbolt --test lumen_release --out fresh-release
python -m pandora verify frankenbolt-lumen-release
python -m unittest pandora.test_lumen_release pandora.test_lumen
python -m pandora.lumen_release_report
~~~

[Earlier corners](earlier.json) rerun the new brain on 3701–3708 against archived controls. [Fresh corners](corner.json) run all five arms on 3801–3808. [Open starts](open.json) use 3801–3804 in the larger room. All use the [original twin](../pandora/lumen.mjs). Each 25.6 second run counts occupied 16 mm cells, powered steps shorter than 0.4 mm, and whether the centre ever moved more than 45 mm from the start. Coverage measures exploration. It cannot tell us what the ball wants.

The parent label denotes Spark II.1 with the recoil read muted. Matched gives original Lumen the new brain's motor magnitudes while keeping its own steering and brake. This is an external control. The curiosity cut silences the inherited curiosity signal inside the new brain. The first earlier corner also checks the remaining 128 outputs and final state after a fresh offline process reloads the midpoint. The hive stays disconnected.

## What changed in the twin?

| Eight fresh corners | Cells visited | Powered stall ticks | Longest stall in ticks | Escapes |
|---|---:|---:|---:|---:|
| Original Lumen | 26.375 | 3.375 | 1.250 | 8/8 |
| Faster release | 26.375 | 4.625 | 2.375 | 8/8 |
| Faster release without curiosity | 18.750 | 3.000 | 1.125 | 8/8 |
| Original steering with replayed magnitudes | 30.000 | 4.375 | 1.500 | 8/8 |
| Spark II.1 | 25.125 | 7.625 | 3.250 | 8/8 |

One tick is 0.1 seconds. Seed 3804 gained nine cells and 3802 lost ten. The paired changes sum to zero. The curiosity cut reduced coverage on every fresh start. Original steering with all 2,048 magnitudes matched reached more places on average, making the coordination of effort and steering worth testing. That replay borrows another trajectory's commands. It cannot demonstrate a deployable improvement.

On the earlier starts, mean coverage rose from 26.875 to 28.125 but the gain reverses without 3703. Stalled ticks rose from four to six. In four fresh open starts, coverage fell from 44.25 to 41.5. Keep original Lumen as the default. These trials test one supplied decay law in simulation. They do not measure an internal desire to explore or physical transfer.
