# Can pressure tissue learn to tune other pressure tissue?

Offline Embryogenesis II on synthetic Yin and Yang. Parent dfb165ae3. No live state or hardware path. This extends the [arrival territory study](1250-embryogenesis.md).

## Prediction and reuse

The quieter a connection becomes, the less a learning rule based on coactivity alone can discover. I expected interleaving to improve communication if local oscillators stayed active. Compare an aligned stack with the same number of sites and contacts. Check whether removing the phase term from deformation changes function. For a regional center, look for a concentrated interior patch whose loss impairs transmission more than a matched cut elsewhere. A second possibility is delayed tuning. A regulatory center might affect adaptation while leaving the very next command alone.

Lookup L218 led to [resting deformation](../2026-12-16/2128-dent-memory-in-plastic-seams-what-the-math.md). The [plastic tree](../2026-12-16/0000-plastic-tree.md) retained its bend but lost some routes. [Kraken](../2026-12-17/1216-kraken-glands.md) justified checking which location receives a learning rate. L237 and [the zeta failure](../2026-12-17/0002-zeta-factorization-does-not-see-one-way.md) warn that loop statistics miss one-way transfer. The [finite depth probe](../2026-12-12/1955-relay-depth-similarity-and-finite-zeta-weights.md) and [overlap experiment](../2026-12-16/2325-overlapping-harmonics-do-not-hold-a-volume-at.md) do not justify assuming a power law or beneficial harmonic control. Test transfers directly.

## Development

The genome is an explicit Mendel extension using the Pandora floor harness and Kraken signed pressure step. No automatic intake supplier was available for this material. All choices use the live fields. The host supplies simulated bodies, transport, rate conversion, measurements and interventions. The two bodies have separate floors, independent clocks and delayed light feedback.

The 32 sensory and action sockets and 32 founder addresses on the skin start with local phases. Every four frames, four empty neighbors win tissue by local pressure mismatch and interference at every clock. Growth stops at 384 addresses. No midline, paired placements, prescribed central region, winner for motion or fixed territorial seam. Each live address contains one or three oscillating pressure cells. All 1152 cells in the full version use the same material law with different time constants. There is no claim of infinite self-similarity.

Both directions of a contact have their own lagged quadrature pressure and deformable orientation. A cross product of incident and local pressure supplies a signed phase torque. Strain relaxes toward a rest orientation. Excess strain gradually changes that rest. The bend rotates the transmitted wave. Aperture adapts to lagged prediction advantage, alignment, bend and local load. Pressure error adjusts sensitivity and oscillator timing. Effective distances follow the material. This is a deforming transport geometry on a fixed cubic neighborhood. The crossed paths join adjacent volumes and each bond has internal state. The individual bond is not an entire separate three-dimensional brain.

The first woven pilot on seed 11 moved on only 24 and 19 of 360 frames. Receptor gain alone left most of the interior quiet. Local regulation adds a slow signed response to persistent underactivity or overactivity, changing the pressure decay itself. The target amplitude of 0.34 and the constitutive law are supplied. No desired direction, measured score, wall position or limb labels guide growth.

## Reproduction

Run these commands from the repository root with Python, NetworkX and Node installed. The JSON lines are synthetic.

```powershell
foreach ($seed in 1213,1327,1451) {
    python -m pandora.embryogenesis_ii $seed --passive
    python -m pandora.embryogenesis_ii $seed
    python -m pandora.embryogenesis_ii $seed pooled
}
python -m pandora.embryo_meta 1601 1699 1783
python -m unittest pandora.test_embryogenesis_ii pandora.test_embryogenesis
python -m pandora.embryo_balance
python -m pandora.braid_report
```

The passive files are braid-SEED.jsonl. The local regulation runs carry the -active suffix. Each has 380 frames per life. All controls share founder positions, phases and traction schedules. Feedback changes their later experience. The aligned stack joins corresponding levels without crossing spatial bonds. Parallel removes those interlevel joins as well. Single uses one third the cells. NoPhase removes only phase torque from deformation, retaining other phase-sensitive mechanisms. Elastic prevents plastic rest changes. Frozen fixes apertures, rest, oscillator frequency and local gain while pressure, elastic deflection and the growth competition continue. It therefore disables local pressure regulation too.

Use the original spatial measurement on mean conductance collapsed across layers plus an independent Louvain pass on the uncollapsed contact graph. A balanced pair requires exactly two spatial modules with each covering at least 35% on all three partition runs. Ordinary resolution can miss different scales or functional laterality. The traffic hub is the busiest non-port patch on weighted sensor-to-output paths. Its sham matches size and approximately matches degree, depth and age. Starting at frame 360, replay 20 packets in another process, compare intact against deaf motor pressure and measure fractional sensitivity lost when removing each patch. Restore exactly. Negative loss means the response grew. A command difference alone cannot establish better control.

## Pressure and movement

The pooled control was added after the pilot. At every substep it replaces site-specific decay adjustments with their current mean within each layer. It keeps time-varying feedback. In the table, moving counts frames above 0.035 m/s, excluding the first frame. Tiles count distinct 5 cm floor cells. RMS measures the motor pressure difference between ordinary and deaf replays. Values average six lives each.

| Material | Moving of 380 | Tiles | Sensory influence RMS |
|---|---:|---:|---:|
| Woven without local pressure regulation | 15.8 | 4.8 | 0.00196 |
| Woven with regulation | 329.7 | 13.0 | 0.00608 |
| Pooled by layer | 352.2 | 24.3 | 0.00153 |
| Aligned | 345.5 | 16.5 | 0.00769 |
| Parallel | 350.5 | 16.3 | 0.00570 |
| Single | 377.0 | 16.8 | 0.00915 |
| Without phase torque | 321.3 | 13.7 | 0.00871 |
| Elastic only | 323.0 | 11.7 | 0.00731 |
| Frozen | 15.3 | 4.7 | 0.00402 |

Regulation restored activity in all six woven pairings. Interleaving did not beat simpler stacks on coverage. In the single layer, even passive pressure already gave 372.5 moving frames. Pooling covered more floor with much less immediate sensory influence. Neither metric alone establishes stability.

Removing phase torque reduced mean absolute resting bend from 0.0733 to 0.0232. Removing torque only during the 20-frame replay changed motor pressure by 0.00444 RMS on average. Straightening transport changed it by 0.01288. Plastic deformation matters to behavior, without evidence for better navigation. The regulated weave gave 8–12 spatial groups and 9–11 groups in the full graph. No stable balanced pair emerged. Average relative loss from cutting the busiest patch was −0.045%. The sham mean of −5.92% was dominated by Yin 1327, where the response increased by 35%. Neither metric establishes centralized control.

## The regulatory question

Three further seeds grow broad overlapping channels from birth. The first and second relative phase harmonics from neighboring time scales feed pressure averages at one, two, four and eight hops. Diffusion uses directed conductances and bend-dependent distances on the growing graph. Traces come back over reversed paths and change learning rates for deformation, aperture, frequency and load. They have no direct motor contact. The finite zeta weighting is normalized 1/k over four scale indices. Compare uniform weights, a flat transport metric, the fundamental alone, upward only and scrambled return addresses. These overlapping channels are supplied as a distributed mechanism. The location of any concentration is open.

Before frame 360, find the highest mean absolute broad trace in local non-port patches with at least four sites. Match a disjoint patch by size, depth and average age. Separately locate the traffic hub and its sham. At frame 360 lower traction from 1 to 0.4. Clone the floor with unchanged traction, holding noise, issued commands, lights and clocks fixed. For each cut replay both 40-frame streams from the same checkpoint. Silence only the selected tuning emissions, preserving ordinary pressure transport. Check exact first intent and exact restoration. These replays measure internal adjustment under matched exposures. Alternate motor decisions do not drive alternate floor trajectories.

In meta-1601.jsonl each metrics row records early and late eight-frame mean gaps in pressure regulation, the full gap, motor RMS response to the traction change, motor RMS difference from the intact branch and mean absolute deviation from target in the changed world. Gap is the absolute difference between the two worlds' mean absolute pressure deviations. Less gap can mean insensitivity. Check motor responsiveness alongside it. The perturbation is sustained and the window short, so a return to baseline cannot be presumed.

All six matched replays preserved the first motor pressure exactly and reproduced the uncut stream after intervention. Muting all regulatory returns changed later motor pressure in all six, with mean RMS 0.003915. The locations with the strongest broad trace lay at depths 0, 1, 1, 0, 0 and 2, counting inwards from the skin. Muting these patches changed the motor pressure more than their matched controls in only two of six cases. Their mean change was 0.000087 versus 0.000918 at matched sites. The busiest traffic patch had mean change 0.000104 versus 0.000033 at its sham. This last contrast was heterogeneous. No compelling common control center emerged.

| Return condition | Mean deviation from target | Late gap | Motor response RMS |
|---|---:|---:|---:|
| Intact | 0.096142 | 0.0000620 | 0.000288 |
| Upward only | 0.095197 | 0.0000603 | 0.000293 |
| Scrambled | 0.095438 | 0.0000572 | 0.000297 |
| Equal scale weights | 0.095918 | 0.0000617 | 0.000289 |
| Flat metric | 0.096077 | 0.0000626 | 0.000288 |
| Fundamental only | 0.095962 | 0.0000637 | 0.000288 |

The intact gap increased from 0.0000259 early. There is no evidence for quicker recovery here. Disabling return slightly lowered the target deviation on all six lives. So did shuffling recipients. Returning information matters to later actions, but the specified harmonic and finite zeta weighting did not earn a performance claim. The tiny grip response also limits the test. A stronger probe should separate compensation for a local sensor gain change from suppressing all sensation. Check that outgoing activity stays sensitive to independent perturbations.

## Stability while rolling

[Cook's bicycle study](https://gwern.net/doc/reinforcement-learning/model-free/2004-cook.pdf#page=6) suggested testing the rate at which a local state changes. No bicycle model or prescribed balance trajectory enters the embryo. On fresh seeds 1871, 1949 and 2011, run broad tuning from birth. At tick 360 clone the same floor and brain for each fork. Reduce grip to 40% for all forks. Compare the next 64 samples with and without a single inward impulse distributed over the first ten integration substeps (nominal velocity increment 0.24 m/s). Movement changes subsequent sensation in both branches. Reuse the same timing, light reports and noise. A passive fork repeats the undisturbed commands after the impulse. That isolates mechanical damping and wall interactions.

Plain retains existing pressure control. Slope also subtracts 0.55 times the latest change in pressure magnitude from the local decay adjustment on the next step. Reverse flips the sign. Local retains slope and cuts the broad tuning return. This supplied derivative uses per-sample differences on jittered clocks. These are acute interventions after identical development. The first restart attempt reconstructed time steps by subtracting timestamps and failed exact replay. The revised test saves actual simulator intervals. The unperturbed plain branch must reproduce all original packets and every unperturbed branch must have the same first action.

In stability-ii.jsonl use eight successive blocks of eight samples. The gaps compare vector velocity, passive vector velocity and signed motor readout between pushed and unpushed copies. Lower velocity separation may come from passive drag. Pressure near a fixed amplitude can also coexist with weak sensor sensitivity. No preferred path is supplied, so separation alone cannot tell whether the new trajectory was useful.

Across six lives mean pressure deviation fell from 0.09327 to 0.09050 with slope, in the same direction in every pair. Reverse increased the mean to 0.09959. Slope with the broad return off gave 0.08958. The pushed copies were moving on 30.3, 28.2, 32.5 and 28.3 of 63 eligible frames respectively. None hit a wall. With plain control, velocity separation fell from 5.84 cm/s over the first eight samples to 0.0051 cm/s over the last eight. Repeating unperturbed commands already gave the same early decay and a negligible final gap. The other three final gaps were 0.0168, 0.0128 and 0.0086 cm/s. Lower internal deviation did not establish better physical stabilization. A trajectory can shift even if velocity recovers.

### A delayed second swing

![Matched Yang trace](../../pandora/results/yang-2011.svg)

Run python -m pandora.balance_trace for the selected 2011 fork. It verifies all eight saved summaries before emitting the 64 frames in pandora/results/yang-2011.jsonl. Run python -m pandora.balance_plot to render them. The slope intervention in Yang 2011 was selected after inspecting the largest late separation, so this is a mechanism probe on one case.

The first encoded difference at sample 4 was speed 44 versus 43 with the same heading. At sample 39 both requested speed code 7 but headings 294 and 286 degrees. At 40 they requested 109 and 111 degrees. The shortest signed changes were +175 and -175 degrees. With simulated delay and finite yaw rate, yaw separation reached 155 degrees at sample 43. At sample 44 (4.29 s after the first measurement) velocity separation was 9.468 cm/s, with no collision. The final position difference was 8.6 cm even though velocity separation had fallen to 0.138 cm/s.

Replay every pushed motor packet except number 39. Substitute only its undisturbed counterpart. At sample 44 separation fell to 0.0187 cm/s. This isolates a body-level amplification under recorded commands. It does not show what a brain receiving the changed feedback would have chosen, or how the physical firmware resolves a half-turn. Test that transition against real telemetry before generalizing.

All additions here are simulation-only. Eight tests passed. No density sweep, real-floor qualification or independent verification. The results are exploratory leads.
