# Knock twice

[Play locally](../docs/bolt/echo.html) in a browser. Click the wood to choose a direction. Start with no meal, 35°, grippy floor and two knocks 720 ms apart. Drag the time control to +0.10 s and +0.82 s. Save trace exports the full trial including the two seconds before the first knock.

The first choice is +69. At the second knock BOLT has moved 49 mm toward the sound. Its next choice is −93. Momentum carries it forward even as the wheels reverse. At 1.6 s after that second knock it is 92 mm behind the start, measured along the knock direction. Try 1,180 ms between knocks. Timing, effort and the distance already covered can all change the outcome in play.

## What the brain knows

The [pilot](../docs/bolt/echo-pilot.js) consumes one packet per 20 ms starting at tick 0. It receives horizontal, gravity-corrected body acceleration in g, pose (pos and velocity in metres and m/s, th and yawRate in radians and rad/s), meal fraction and optionally work fraction. It never receives a tap time, source position, floor identity or trial label. Output wheels are signed simulated motor units. Create a new Pilot per creature. A missing, out-of-order, repeated or invalid packet checked by step latches zero output. Silence without a call cannot trigger this check. There is no Bluetooth binding or physical watchdog.

The [arena](../docs/bolt/echo-arena.js) adds a three-sample disturbance to the accelerometer. It imparts no impulse to the mass. The next acceleration includes the result of the last motor command. Heading and pose are ideal. The angular sign assumes the first excursion points toward the source. A source on the other side with inverted transmission gives exactly the same wheel history in the paired control. A second measurement with known displacement or a commissioned polarity is needed to disambiguate it.

| Port | What runs |
|---|---|
| Tap | A frozen logistic unit on the magnitude of the change between consecutive leveled samples. Rotate into a common frame before differencing. A rising edge and a six-tick refractory interval emit one pulse. Direction uses the larger horizontal excursion of the last two samples relative to their preceding baseline. |
| Time | Two frozen linear classifiers read one 64-slot delay line at zero logit. They detect occupancy at ages 0–11 and 12–49. A designed join samples previous recent or current older occupancy at each onset. It holds that context through the decision. |
| Sensitivity | A fitted two-parameter readout on prior occupancy scales the current evidence. Single and repeated strengths were taught around .35 and .90. Turning off history removes that input. There is no learned reward, cross-reflex mood or online weight change. |
| Need | [Meadow counters](../docs/decide/brain.js) integrate synthetic meal, time and effort spikes. The rate conversion is designed. A fed trial supplies a meal every 30 ticks. A tired trial supplies full prior work for 100 ticks. Otherwise motor RMS supplies work. All conditions use the same gates. |
| Choice | [Frozen meadow gates](../docs/bolt/echo-weights.js) gate_flee_es_v2_s1–3 receive hunger, fatigue and danger. gate_rest_es_v2_s1–3 receive fatigue alone. Held input is zero. The strength is (1 − rest) × (1 − 2 flee). A designed five-tick delay requires continuing evidence and resets on new input. The first nonzero request sets a goal 2.5 mm per signed unit along the measured direction. |
| Movement | ShelfController uses bearing_s3 and steer_s1 in every run. The nearer driving end chooses the frame. Reversing and exchanging the two motors negates translation and preserves yaw. Alignment scales common drive with gain .65. Rest at admission scales both wheels. A new tap cancels the goal. Otherwise it expires after 70 ticks. Zero motor power still allows coasting. |

## What held

- [Fixed inputs](echo-final.txt). All three memory starts matched both occupancy targets on the same 20,000 stream ticks. All three meadow pairs split fed and hungry commands by 100 ms. The original [one-tick failure](README.md) remains reproducible. Seed 2 sometimes gives zero tired drive after release, so the original strict positive drive test is false for that lane. All motor pulses released.
- [Boundary sweep](echo-boundary-v2.jsonl). For one hungry fixture per brain, every integer gap 6–60 produced the expected second sign throughout +5 to +11. The [first join](echo-boundary.jsonl) changed its mind mid-pulse when the first memory expired. On noisy moving rolls at .10 g only 13–16 of 80 knocks per model were detected. All 80 at .14 and .17 g had correct signs. [Moving results](echo-moving.txt)
- [Axial closed loop](echo-live-v2.json). Per brain, 12 fresh noise worlds × two directions × two floors. Both choices and velocities at +17 ticks correct in all 48 fed and all 48 hungry trials. All tired first displacements under half of hungry. Letting hunger enter the rest gate lost that reduction in every pair. Immediate actuation gave the wrong first fed command in every case.
- [Planar development](echo-planar.json). Holding the goal helped transverse movement. Full common drive gave 64/72 returns past the starting line after two knocks. [Sampling rest](echo-commit.json) gave 65. [Reducing common drive](echo-gain.json) gave 70 with continuous rest and 72 with sampled rest. These cases selected the join.
- [Fresh planar exam](echo-fresh.json). Three frozen sets × 12 new angle/noise pairs × two floors per arm. All share the same steering pair. At 1.6 s after the last knock, 72/72 hungry approaches and 72/72 fed withdrawals had the expected signed projection. After a second knock 720 ms later, 72/72 hungry runs finished on the retreat side. Removing the older signal left 72/72 on the approach side. Continuous rest gave 71/72 returns. Tired projections rounded to 0–1 mm. Quiet and disconnected runs stayed still. No wall contacts or unexpired commands. These are matched simulations with repeated conditions, not 72 independent brains.

## Reproduce

From the checkout root with Node 22 and Python with NumPy and PyTorch. The browser test also needs Playwright and Chrome. The schools create new files exclusively. No teacher or reference detector runs inside the deployed pilot.

    $out = Join-Path $env:TEMP ("echo-" + [guid]::NewGuid())
    New-Item -ItemType Directory $out
    python -B cns/school_echo.py "$out/echo-weights.js"
    python -B cns/school_knock.py "$out/knock-weights.js"
    Get-FileHash "$out/*","docs/bolt/echo-weights.js","docs/bolt/knock-weights.js"
    node cns/check-echo.cjs
    node cns/roll-exam.cjs
    node cns/limits.cjs
    node cns/live-echo.cjs
    node cns/planar.cjs
    node cns/verify-echo.cjs --moving --full
    python -B cns/check_echo_browser.py

All attempted scalar and temporal starts were 31, 53 and 79, paired in order with existing gates 1, 2 and 3 at 1×. Fixed time samples and scalar ports have no spatial density parameter. No new shelf qualification. The existing gates were exported at their trained placement. The old stationary field ear was tested as a control on rolling inputs. Its new streaming API agrees with Python within 4.76e−7 in 36 recordings. The planar pilot uses the new detector.

## Remaining boundary

Physical recordings with a marked source side, quiet roll, attitude, pose, packet timing and both floor types are the first missing evidence. Check sign and arrival before enabling any action. The simulated direct drive, 50 Hz assumption, artificial needs and taught response to repetition are research choices. No physical movement has been authorized or attempted here.
