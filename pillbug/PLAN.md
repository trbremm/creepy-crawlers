# Pillbug

A fourteen-legged walker that curls up to roll. Open the [toy](../docs/pillbug/index.html) and move the shelter. The terrain selector includes a stony garden, uneven gravel and the earlier level courses. The ground sensing selector compares forward pickups with the underbody-contact control. The sliders set its starting cover need and reserve. During a run, exposure raises that need and cover brings it down.

The toy works when opened directly as a local file and in a Pages preview. To serve the source modules, run this from the repository root.

```powershell
python -c "import mimetypes,runpy; mimetypes.init(); mimetypes.add_type('text/javascript','.mjs'); runpy.run_module('http.server',run_name='__main__')" 8769 --bind 127.0.0.1 --directory docs
```

Open http://127.0.0.1:8769/pillbug/.

## The live creature

- **Senses.** Four mounted scent samples supply foreÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“aft and lateral differences. A central pickup supplies scent intensity and cover contact. Two fixed forward pickups and an underbody pickup feel local texture. The rolling twin supplies self-speed and the shell supplies its own closure. Four mounted whiskers return local stone pressure. The simulated world owns the shelter position, terrain and obstacles.
- **Needs.** Exposure builds the need for cover. Locomotion spends reserve, and cover restores it. These are body reservoirs with fixed exchange rates.
- **Desires.** One frozen cell reads scent, contact and exposure and emits the desire to seek cover. A separate cell reads scent, need, reserve and texture and emits the desire to roll.
- **Reflexes.** One frozen cell takes the roll desire, closure and self-speed and drives the shell. A separate field supplies rolling drive from both desires. A shared frozen leg cell takes clock phase and body-local steering and supplies two muscle targets to every leg. A separate frozen cell turns the animal away from whisker pressure.
- **Body and joins.** The scent differences define a direction in body coordinates. The leg mount reflects its lateral angle while preserving stride and lift axes. A rotating circle supplies phase. Opposite sides get a half turn and successive leg pairs attach at successive offsets. Mechanical shell stops determine when the feet or rolling surface can touch down. The Crawler solver owns foot support and the BOLT twin owns rolling dynamics.

The underbody and forward texture values are instantaneous samples at fixed mounting points. The two forward channels enter the roll desire as their mean, so swapping those sides preserves the desire. Scent direction stays available to the motors. A mirrored start and half-turned clock swap the physical sides without changing the route under reflection. The body uses an analytic scent field, a planar armature, simplified substrate resistance and mechanical end stops. Arrival and distance are observations for the test and UI.

## Frozen ports

The school uses two angular sheets per cell and a fixed first-harmonic output. The browser samples those same fitted fields. Links are averaged over sampled sites. Training varies density and jitters hidden-site positions. The field coefficients and runtime are specific to this board. [School](school.py) Ãƒâ€šÃ‚Â· [Frozen coefficients](../docs/pillbug/checkpoints.mjs) Ãƒâ€šÃ‚Â· [Isolated scores](school-results.json)

| Part | Input at 50 Hz | Output |
|---|---|---|
| Seek cover | Scent intensity, cover need, cover contact | Seek drive in [0, 1] |
| Desire to roll | Intensity, cover need, depleted reserve, mean tip texture, underbody texture | Roll drive in [0, 1] |
| Shell reflex | Roll drive, shell closure, speed as a fraction of the body's rated speed | Signed shell velocity |
| Rolling reflex | Roll drive, seek drive | Motor speed as a fraction of the body's rated speed |
| Leg reflex | Clock cosine and sine, reflected local angle in half turns | ForeÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“aft swing target and lift target |
| Turn-away reflex | Left and right whisker pressure, previous signed turn, clock sine | Signed change in the steering bias |

```powershell
python pillbug/school.py
node pillbug/probe.mjs
node pillbug/probe.mjs --original-holdout
node pillbug/terrain-probe.mjs
node pillbug/gap-probe.mjs
node pillbug/energy-probe.mjs
node --test sphero/check.mjs
```

Run `python pillbug/build.py --offline` after changing the toy, its checkpoints or the shared walker. This regenerates the local-file bundle using npm. The reference targets run during schooling. For the live ablation, the test supplies a quiet rolling desire at the same port.

## Evidence and next experiment

All three checkpoints passed on two sets of three course variants. On the second holdout, all nine mixed runs took 11.48ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“11.76 seconds with forward pickups and recorded zero rolling on gravel. Their contact-only matches rolled 0.101ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“0.112 m on gravel. Near and all-gravel trips stayed on foot. Far smooth trips rolled more than a metre. The fastest tested shell opening was 0.096 m/s. All checkpoints settled again after the shelter moved. [Live results](results-local-20261212.json) Ãƒâ€šÃ‚Â· [Result log](../log/2026-12-12/1250-local-pillbug-board-passes-its-live-handoffs.md)

## Uneven ground and stones

The garden has an oblique, irregular gravel seam, separate patches, shallow ripples under the feet and three solid stones. Foot height and texture change grip. The rolling body feels local drag. The walker resolves stone contact by sliding along the surface, and the rolling twin resolves it by impulse. The armature remains planar.

A paired whisker join swaps left and right pressure, reverses both signed state inputs and reverses the steering bias. It preserves the biases' magnitudes under the physical side swap. The two sides cancel their response at zero pressure and share a passive decay. The learned field supplies the change in steering bias. The join twists the local scent direction by that bias, so stage comparisons can hold only the turn-away output quiet. This port supplies no route around the rocks, and the body resolves contact using the same stones in both arms.

On three fresh course variants, every checkpoint reached cover with and without stones. On uneven gravel, forward pickups limited roughness-weighted rolling to 0ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“0.6 cm. Contact-only matches recorded 7.4ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“8.3 cm. The nine stony runs all reduced contact. Seven had no contact and the remaining two had 2 and 12 contact resolutions. The quiet reflex arm had 31ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“242 per trip. The detours took 16.00ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“28.10 s. The fastest tested shell opening with the forward pickups was 0.099 m/s. [Terrain results](results-terrain-20261212.json) Ãƒâ€šÃ‚Â· [Terrain result log](../log/2026-12-12/1307-pillbug-whisker-reflex-around-stones.md)

## Hillside and narrowing gap

The toy opens in **Hillside garden**. Turn the 3D view with **Camera angle**, or use **Overhead** to read the approach geometry. In **Narrowing gap**, the width is the free space in body diameters and each approach matches a checkpoint and start in the sweep.

The rolling body follows a heightfield. Its local normal changes downhill acceleration, vertical motion and shell spin. Weighted feet give the walker its 3D support pose. Upright stones keep an exact horizontal aperture and the twin resolves the normals together when the sphere is pinched. The locomotion models are constrained to the ground. Airborne motion, tipping, detailed shell slip and climbing over rocks are outside this model.

| Free width | Through | Withdrew and went around | Stalled |
|---|---:|---:|---:|
| 0.85 diameters | 0 | 3 | 0 |
| 0.98 diameters | 0 | 2 | 1 |
| 1.05 diameters | 3 | 0 | 0 |
| 1.30 diameters | 2 | 1 | 0 |
| 1.80 diameters | 3 | 0 | 0 |
| 2.40 diameters | 3 | 0 | 0 |

This table records the original sweep before the energy budget changed. It used three checkpoint and start pairs at each width, with mirrored copies. All six closed-gap quiet-turn controls stalled. Active withdrawals came from turning away. No run backed out tail-first. The archived stall was width **0.98**, **Approach C**. With the new budget, that approach turns away and reaches cover. [Original sweep and rolling telemetry](results-gap-20261212.json)

### Rolling budget

A full curl spends 4.5% of a full reserve before rolling begins. Partial curls spend in proportion to shell closure. Walking costs 19% per metre. Rolling costs 9.5% per metre on smooth ground and up to 17% per metre on the roughest ground. At these rates, a smooth roll recovers its startup cost after about 47 cm. The same reserve feeds the frozen roll desire, limits motor power near empty and fills back up in cover. The toy reports cumulative spending on curling, walking and rolling.

Across three matched motor-port comparisons on smooth ground, 25 cm used 4.7–4.8% on foot and 6.9% rolling. At 1.5 m it used 28.5% on foot and 18.8% rolling. In the updated live gap sweep, all six sub-diameter runs turned away and reached cover, and two of three went through at 1.05 diameters. [Energy probe results](results-energy-20261212.json)

### BOLT handoff

The rolling bench uses the host adapter contract from the [BOLT project](../sphero/README.md). It feeds sampled position, velocity, velocity-derived acceleration, time and the previous command to the existing bumper controller. It logs collision truth separately. Terrain, whiskers, scent, legs and the simulated shell pose supply no input to that run. Existing host units, heading conversion and command limits still apply.

In the closed gaps, the existing simulated bumper fired at 20 ms. At the host's 100 ms cadence, the measured peaks were 5.44Ã¢â‚¬â€œ5.56 m/sÃ‚Â², below its 8 m/sÃ‚Â² trigger. A 0.5 s observer window found commanded speed minus forward velocity of 0.62 m/s when blocked, compared with about Ã¢Ë†â€™0.04 m/s through the open gaps on this crown. A scheduled reverse pulse in the same simulated body withdrew it by 0.355Ã¢â‚¬â€œ0.374 m. The window and pulse are diagnostic controls.

Before using progress shortfall in a reflex on a real BOLT, measure it at the host cadence during free rolls, ramp climbs and against a compliant stop. Fit the command-to-speed scale with free rolls and compare the stalled and moving distributions. The first hardware question is whether lost progress stays distinguishable from ordinary load at the safe motor cap. [Spatial result log](../log/2026-12-12/1334-spatial-pillbug-gap-and-bolt-observation.md)

The [prototype scores](results-20261212.json) cover the earlier world-aware reference.

## BOLT transplant, December 13

The toy opens with BOLT's frozen decision circuit. Choose Original pillbug to recover the previous controller. Try Twice at 720 ms, then switch to BOLT with memory off. Compare the second turn. At 1.3 seconds try the four-second version. Back and forth repeats a pursuit until the animal exhausts. Place shelter over the animal to revive it.

[Wiring, controls and evidence](../log/2026-12-13/0151-bolt-pillbug-extends-scent-history-to-four.md) / [Live probe](implant-probe.mjs) / [Browser checks](check-implant.py). The new input is a jump in scent. Neither version has a learned sense of futile effort. Run python pillbug/export-echo.py only to regenerate the packaged donor from its pinned Git revision.
