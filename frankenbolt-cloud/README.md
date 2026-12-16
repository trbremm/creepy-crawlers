# Frankenbolt's first hypervolume cloud

[Prediction](../log/2026-12-16/0000-t1-cloud.md) · [Mendel grammar](../mendel/hypercloud.py) · [Volume](../volumes/hypercloud.mjs) · [Pandora](../pandora/hypercloud.py) · [Comparisons](../pandora/cloud_lab.py)

## A wall and two histories

The [December bug experiments](../log/2026-12-03.md) used the same sensory transformation in two mirrored halves. The paired cloud reflects the lateral component of planar sensation and motor output. Each half develops independent state under the same genome. Each has 107 sites, its own memory rings and the existing signed seam tissue. The paired fixture accepts planar signals only. The single cloud retains the full T1 ports.

In the [wall test](wall.json), one second of synthetic lateral velocity was followed by four identical seconds of quiet. Reconnect clears packets in flight. A point body begins in the middle of the right wall with zero velocity. No position or wall label enters the brain. With the full history, reversing that first second mirrored all 60 positions laterally. The difference between the lobes must come from somewhere. Perfectly matched histories gave zero lateral motion. Two microscopic bend seeds also failed to create substantial lateral drive in [61 seconds](seed.json).

| What differed between lobes at restart | 0.5 s | 1 s | 2 s | 6 s |
|---|---:|---:|---:|---:|
| Nothing | 0 | 0 | 0 | 0 |
| Full history | −3.08 | −7 | −7 | −6.75 |
| Bend only | −0.02 | 0.01 | 0.09 | 1.17 |
| Seam polarity only | −3.09 | −7 | −7 | −6.31 |
| Cloud stretch only | 0.07 | −0.35 | 1.50 | −6.06 |
| Stretch affecting time only | 0.08 | −0.35 | 1.25 | −1.33 |
| Stretch affecting space only | 0 | 0 | 0.03 | 2.94 |
| Stretch disconnected | 0 | 0 | 0 | 0 |

Signed lateral position in centimetres, limited to ±7. Partial transfers use a shared neutral history for every other variable. The two cuts constrain the whole continuation. Stretch controls both delay and width on the time axis. Opposite endpoints in this example do not establish fixed roles. In quiet with cloud feedback and ring readout muted and seam updates frozen, bend alone faded to zero lateral command by 10 seconds. Signs alone retained a lateral command of about −0.025. The locked wall condition freezes seam and stretch updates while ordinary sensory dynamics continue.

## Material

At each seam midpoint, filtered local load deforms a scalar stretch toward tanh(abs(load)/threshold) over 2.4 s. This changes radius from 0.18 to 0.30 geometry units, peak delay from 0.32 to 0.84 seconds, and temporal half-width from 0.22 to 0.33 seconds. This first version couples all three properties. Past emissions keep their original shape. A past source and current receiver interact only within the support

    (distance / combined radius)^2 + ((age − peak delay) / half-width)^2 < 1

The squared positive margin weights a bounded past bend signal. Delayed restoring feedback changes the next tissue deformation before the existing volumetric motor field reads it. No external oscillator, turn target, timed reversal or model service participates. The supplied material law and inherited orientation bias matter. Growth of new sites, moving centres and independent control of each dimension remain open.

[Transplant](transplant.json) after T1 recording 1 increased potential spatial pairs from 267 at rest to 474 with the acquired stretch. Permuting which site owned which stretch while retaining all other memory changed 40 of 50 commands with time alone, 21 with space alone and zero with both disconnected. [Four fixed T1 recordings](replay.json) gave 309 of 957 paired headings over 45° apart when time adaptation was removed. These are replay differences, without alternative physical trajectories.

## Motion and limits

![Simulated trajectories](paths.png)

[Box](box.json) uses a point mass with damped speed and sliding boundaries. The previous effort brain travelled 25.6 cm, soft cloud 84.6 cm, strong cloud 73.8 cm and paired cloud 66.5 cm in one 25 s simulation each. Every paired position remained on the centreline. Distance alone misses that. The actuator conversion is illustrative and uncalibrated. No physical deployment.

[Quiet](quiet.json) follows one second of lateral input with 60 seconds of silence. In the last 20 seconds the soft material (restoring gain 1.6) and previous brain each had zero rounded heading change. Strong feedback (2.4) retained varying directions. Fixed reach almost eliminated variation. Isolated sites still varied. Circular dispersion was 0.223 with the strong cloud at 100 ms and 0.738 at 50 ms. The dynamics depend heavily on the step size. No claim of converged physical waves, a stable rhythm, criticality or better navigation. [Paired histories](pair.json) retained lateral bias even with the cloud disconnected. The earlier plastic seams already support preference.

## Repeat offline from the repository root

    python -m pandora verify frankenbolt-cloud
    python -m pandora.cloud_lab frankenbolt-cloud --test wall
    python -m pandora.cloud_lab frankenbolt-cloud

Omit the test flag for all comparisons, or choose quiet, pair, replay, box, seed, transplant or wall. Run plot.ps1 in PowerShell to redraw paths from box.json. For a fresh packet use

    python -m pandora grow "Build it" --body Frankenbolt --test hypercloud --out another-cloud

The verifier checks restart, a causal prefix, the old brain with the new coupling disconnected, motor cut and stretch lock. The first checkpoint preserves in-flight waves across an uninterrupted clock. The lab needs the local frankenbolt-effort recordings. Source and experimental cards are bound in request.json. No changes to the website, ordinary memory or robot firmware.
