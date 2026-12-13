# Simulated BOLT, braking on a late repeat

## What the experiments found

These tests run the moving Knock Twice simulation from commit `99e4e9e9`. The original controller stays unchanged. Each comparison uses its own fixtures. The trials share frozen parts and simulated worlds.

| Question | Result |
|---|---|
| [Can memory grow without changing a decision?](../../log/2026-12-13/0128-pascal-director-verifies-bolt-history-and-sees.md) | The neutral Pascal split preserved all 52,920 development ticks. The simpler history check matched the expanded brake. |
| [Can BOLT detect both knocks in time?](../../log/2026-12-13/0137-bolt-sparse-acceleration-hides-the-late-repeat.md) | At 100 ms the frozen detector saw both on only 72 of 720 resampled cases. These include repeated phases of the same 144 traces. |
| [Can acceleration guide braking?](../../log/2026-12-13/0139-bolt-acceleration-ties-command-history-and.md) | At 20 ms both acceleration and command history raised returns from 123 to 140 of 144. Bias erased the acceleration advantage on stationary cases. |
| [Do short forecasts help?](../../log/2026-12-13/0151-bolt-short-forecasts-lose-to-a-speed-reflex.md) | Both methods returned in 92 of 96 trials. The speed rule pushed with motion for zero ticks versus 27 for the forecast. |
| [Does the trained reflex help?](../../log/2026-12-13/0153-bolt-learned-local-pulse-can-miss-the-stop.md) | Both approaches returned in 69 of 72 trials. Disconnecting reflex feedback changed no actions during the two brake intervals. |
| [What if a command goes missing?](../../log/2026-12-13/0205-bolt-local-retries-after-the-pilot-takes-over.md) | A one-bit latch retried eight dropped commands but also duplicated eight deliveries when only the receipt went missing. The trained reflex missed the retry window. |

The brake comparisons still depend on the 20 ms pilot trigger and idealized steering. A simulated command receipt cannot confirm that the ball slowed. No hardware was operated.

## Replay

Use a full clone with the pinned commit available. ## Final findings

The [last timing comparison](../../log/2026-12-13/0908-bolt-brake-timing-forecast-versus-fixed-early.md) closed this simulation line. Across 46 eligible paths from 23 starts, predicting brake timing improved the endpoint ranking from 39 to 43 correct choices. Fixed early braking and the predictor both returned on the same 38 paths. The original controller remains unchanged.

- [Missing samples](../../log/2026-12-13/0807-bolt-fallback-on-missing-samples-trades-returns.md) can leave a true knock and a disturbance with identical observations. A 20 ms local detector and 100 ms host observations have different access to the rebound.
- [Shell rotation](../../log/2026-12-13/0853-bolt-shell-exchange-and-issued-command-forecasts.md) changed the result in a matched simulation. The controller had no direct shell measurement. Issued commands alone cannot confirm actuator delivery.
- [Approach limits](../../log/2026-12-13/0838-bolt-progress-cap-and-matched-brake-trajectories.md) helped some genuine returns but caused the same number of extra false retreats on matching interference. Steering still used ideal pose. These results do not establish hardware performance.

Run `node volumes/bolt_pascal/check_slot_rank.cjs` from the repository root to recount the final saved comparison without starting a simulation.

## Reproducing the initial experiment

Use Node 22, Python and the local Git object 99e4e9e9d11b1e4472e054f47658c811a1f83b2e. From the repository root run

~~~powershell
python -B -S volumes/bolt_pascal/prepare.py
node volumes/bolt_pascal/verify.cjs
~~~

The first command verifies or materializes the isolated snapshot. The second recounts the saved exam and repeats the first rescue. For the full comparisons use fresh output names. Each command refuses to overwrite its result.

~~~powershell
node volumes/bolt_pascal/pilot.cjs volumes/bolt_pascal/results/development_repeat.json
node volumes/bolt_pascal/drive.cjs volumes/bolt_pascal/results/drive_repeat.json
node volumes/bolt_pascal/brake.cjs volumes/bolt_pascal/results/brake_repeat.json
node volumes/bolt_pascal/exam.cjs volumes/bolt_pascal/results/exam_repeat.json
~~~

## Watch the change

Open [the exam](results/exam.json) at first.baseline[150] and first.brake[150]. Both histories are identical through tick 149. At the detected repeat the simulated wheels brake instead of coasting. At tick 230 the original trajectory is 10.81 mm on the approach side. The altered one is 12.38 mm on the retreat side. This is the moving Knock Twice arena with pose feedback. The source files stay unchanged. The harness temporarily wraps the in-process prototypes and restores them between arms. Run one comparison at a time per Node process.

## What supplied the behavior

The old delay-line classifier reads the older 64-slot logit in four blocks of 16. Each block's contribution is rescaled by the inverse of its cubic Bernstein weight at halfway, adding the common bias. Degree elevation gives five controls with the same vote. The original occupancy threshold consumes that vote. No extra observations or trainable parameters arise from this identity.

At onset a diagnostic parallel vote adds 16/6 to its middle control only when the older bit is high and some pulse sits at age 40-49. The difference from the neutral vote is then one. A single latch holds that bit. A direct implementation reads the same condition and stores it without polynomial arithmetic. Both trigger the same handwritten brake during the five-tick settling delay while a goal is absent. Only measured pose velocity and heading enter the brake. The arena receives the changed wheels and feeds back the resulting motion. The direct implementation is simpler.

The [exam log](../../log/2026-12-13/0131-bolt-late-repeat-braking-rescues-sixteen.md) records the limits. This wrapper is for simulated traces only. No physical control or light-memory policy changes.
