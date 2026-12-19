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
}
python -m pandora.embryo_meta 1601 1699 1783
python -m unittest pandora.test_embryogenesis_ii pandora.test_embryogenesis
python -m pandora.braid_report
```

The passive files are braid-SEED.jsonl. The local regulation runs carry the -active suffix. Each has 380 frames per life. All controls share founder positions, phases and traction schedules. Feedback changes their later experience. The aligned stack joins corresponding levels without crossing spatial bonds. Parallel removes those interlevel joins as well. Single uses one third the cells. NoPhase removes only phase torque from deformation, retaining other phase-sensitive mechanisms. Elastic prevents plastic rest changes. Frozen fixes apertures, rest, oscillator frequency and local gain while pressure, elastic deflection and the growth competition continue. It therefore disables local pressure regulation too.

Use the original spatial measurement on mean conductance collapsed across layers plus an independent Louvain pass on the uncollapsed contact graph. A balanced pair requires exactly two spatial modules with each covering at least 35% on all three partition runs. Ordinary resolution can miss different scales or functional laterality. The traffic hub is the busiest non-port patch on weighted sensor-to-output paths. Its sham matches size and approximately matches degree, depth and age. Starting at frame 360, replay 20 packets in another process, compare intact against deaf motor pressure and measure fractional sensitivity lost when removing each patch. Restore exactly. Negative loss means the response grew. A command difference alone cannot establish better control.

## The regulatory question

Three further seeds grow broad overlapping channels from birth. The first and second relative phase harmonics from neighboring time scales feed pressure averages at one, two, four and eight hops. Diffusion uses directed conductances and bend-dependent distances on the growing graph. Traces come back over reversed paths and change learning rates for deformation, aperture, frequency and load. They have no direct motor contact. The finite zeta weighting is normalized 1/k over four scale indices. Compare uniform weights, a flat transport metric, the fundamental alone, upward only and scrambled return addresses. These overlapping channels are supplied as a distributed mechanism. The location of any concentration is open.

Before frame 360, find the highest mean absolute broad trace in local non-port patches with at least four sites. Match a disjoint patch by size, depth and average age. Separately locate the traffic hub and its sham. At frame 360 lower traction from 1 to 0.4. Clone the floor with unchanged traction, holding noise, issued commands, lights and clocks fixed. For each cut replay both 40-frame streams from the same checkpoint. Silence only the selected tuning emissions, preserving ordinary pressure transport. Check exact first intent and exact restoration. These replays measure internal adjustment under matched exposures. Alternate motor decisions do not drive alternate floor trajectories.

In meta-1601.jsonl each metrics row records early and late eight-frame mean gaps in pressure regulation, the full gap, motor RMS response to the traction change, motor RMS difference from the intact branch and mean absolute deviation from target in the changed world. Gap is the absolute difference between the two worlds' mean absolute pressure deviations. Less gap can mean insensitivity. Check motor responsiveness alongside it. The perturbation is sustained and the window short, so a return to baseline cannot be presumed.
