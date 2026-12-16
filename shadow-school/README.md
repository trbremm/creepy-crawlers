# Frankenbolt · Two childhoods

[Open the portable lab](../docs/frankenbolt/shadow.html) locally. The experiment is embedded and works offline. Press **Reach for both**, try **Remove sensor noise**, then grow a new pair with 120 ms eligibility. Try keeping the shade through braking. A checkpoint stays in the page for the current visit. The chart shows mean retained shortening divided by the 6% cap. It measures occupied capacity, not accuracy.

## What was inherited?

The [trial genome](../genome/frankenbolt.json) selects a fixed rolling body, geometry, material, exploratory drive and timescales. [Mendel](../mendel/frankenbolt.py) validates a closed vocabulary against the registry, grows a T1 material recipe and compiled fly field, extracts spring neighbours and reads the recipe back. The two compiled boards differ only in eligibility. A newborn starts without retained strain. Experience stays outside the genome.

Pandora owns the original request in [request.json](request.json). This predefined school uses validated recipes. No model plans or reviews behaviour. The [listening board](../docs/frankenbolt/compiled.html) remains a separate designed comparison. No Bluetooth path is involved.

The rolling world advances every 5 ms, with 100 ms observations. Light, acceleration and velocity reach the tissue. There are no hand coordinates, trial labels or capture bits at the sensory port. The tissue uses 107 oriented bonds of the 48-site cloud. Its reduced spring model tracks axial strain on a fixed scaffold, with elastic decay and exchange between neighbouring bonds. It does not integrate the full moving XYZ spring solver. Opposite orientations respond to opposite light changes. A rising shortfall between expected and measured motion modulates shortening on recently active bonds. Repeated deformation alters transmission during later stimulation.

The design supplies a turning exploration drive, a velocity predictor, an error pulse and a scalar rule that recruits extra drive along the current heading from the overlap between elastic and retained strain. Both drives enter the live recurrent fly field. Its vector readout supplies rolling intent. The browser and evaluator use the same equations. Changing the acquired local pattern changes behaviour. The learning rule, readout and exploratory tendency were engineered. The organism has yet to discover its own action strategy, motivation or capability requests. This is a trial reference for the genome language. It does not qualify as a fully volumetric replacement under the [creature tests](../pandora/CREATURES.md).

## Frozen test and results

[Prediction before testing](../log/2026-12-15/0000-frankenbolt-prediction.md). Development used seeds 17–20. An early high-gain version with no sensory floor and sustained modulation ran continuously. At seed 17 under steady light it moved 489 mm for A and 483 mm for B in the 1.2 s test. The final material uses a 0.12 receptor floor, rising modulation and gain 800. Those are design choices, not evolved parameters.

Each lifetime consists of 16 blocks of 6.2 seconds. A experiences 500 ms of shade followed by a brake at the given delay from shade onset. B gets independently timed brakes that can coincide with the shade by chance. Both have 80 restrained ticks. Braking during development is independent of position, so it remains possible to learn even while moving. During testing the hand has a finite footprint. Each probe cold-starts only the learned lengths, freezes further plastic changes and lets the brain drive a fresh body. Success means being at least 11 cm from the original centre just before contact at 1.2 s.

Each entry counts clearances across 32 matched seeds and four new room settings. The interval resamples whole paired seeds 4,000 times.

| Eligibility | Delay | A | B | Difference in percentage points with 95% interval |
|---|---|---:|---:|---|
| 900 ms | 0.5 s | 128 | 2 | +98.4 [96.1, 100] |
| 900 ms | 1.0 s | 52 | 2 | +39.1 [32.0, 46.1] |
| 900 ms | 1.6 s | 0 | 2 | −1.6 [−3.9, 0] |
| 120 ms | 0.5 s | 9 | 0 | +7.0 [3.1, 10.9] |
| 120 ms | 1.0 or 1.6 s | 0 each | 0 each | 0 [0, 0] |

The primary comparison met the 20-point criterion. At 900 ms eligibility and one second delay, ordinary travel averaged 5.07 cm for A and 5.04 cm for B. Neither group cleared the radius under steady light or gradual dimming. A sudden lamp drop gave the same clearance counts as the hand. Cutting acquisition or modulation, or clearing memory, yielded zero escapes. The motor cut preserved first field activity and removed motion. Disconnecting drive reduced first speed from 51.4 to 0.37 mm/s, leaving a small field bias.

### What the extra controls changed

[Follow-up counts](controls.json) reuse the same seeds. Reversing the order of the stored bond values eliminated all clearances. So did removing sensor noise. With a sudden increase in brightness, A cleared 128 times and B six times. When training shade lasted 1.6 s instead of 0.5 s, neither group cleared the radius in any follow-up condition. This changes both illumination duration and the time of relighting. It cannot isolate which caused the difference. A useful next test independently varies onset and release relative to the brake. The present evidence supports history-dependent sensitivity to changes in light. Selective escape from an approaching hand remains unresolved.

## Physical recordings

[Separate replay](replay.json) covers T1 sessions 7–18, with 520 observations and 508 within-session intervals. Each session starts fresh. Median packet intervals were about 105 ms. Recorded light spanned 47.52–65.46 sensor units. Session 7 stayed near 64–65.5. Sessions 12–18 with forward intent had peak reported travel of about 20–53 mm, versus 0.6–1.3 mm for waits. These are local odometry readings. The simulated sharp drops extend well outside these recordings. Replayed actions were never sent and could not alter the next recorded sample. There are no labelled grabs or physical escape results.

## Reproduce

From the repository root with Python, NumPy and Node 22.17 or newer, use a fresh output directory.

```sh
python genome/check.py --frankenbolt
python -m pandora.shadow_page
python -m pandora grow "Running away from a sudden shadow (as I try to grab it from above)" --body Frankenbolt --test shadow --out my-shadow-run
python -m pandora verify my-shadow-run
node pandora/shadow_controls.mjs
python -m unittest pandora.test_shadow volumes.test_robot_live
node sphero/check_clock_alignment.mjs
python -m pandora.shadow_browser
```

The last check uses Playwright with installed Chrome. The full legacy checker requires missing design and vernier sources. Here the compatible baseline is available via `python genome/check.py --legacy-root spawn/local/pandora-pipeline-01`. It checks legacy registry identity and old fixtures separately from the new dialect. The trial words still need independent animals and witnesses.

[Evidence](evidence.json) includes individual outcomes, costs, cuts, genome and anatomy hashes, four live checkpoints, trace replay and a fresh-process continuation digest. [Compiled boards](boards.json) can be compared to the cards. The audit runs without model calls, blocks outbound socket and fetch attempts and limits Node file access. Saved traces are compared to available original sessions locally. Verification is deterministic for this source snapshot and runtime. It checks repeatability and cannot independently certify the physical origin of copied files.

Adaptive insulation, topological growth, changing compliance, resonance and moiré organisation remain comparison experiments. Before adding any, test whether clearing or retuning existing tissue restores the missing distinction under the same observations and energy budget.
