# Spatial soles distinguish loaded slope and edge impact

[Prediction](0623-prediction-spatial-terrain-contact-and-clearance.md) · [Results and all starts](../../biped/results/human_terrain_cues_directional_20261212.json)

The 29-joint human could feel a support slope through loaded soles if it had a gravity reference for their orientation. Before a raised edge touches either sole, the same signals can arrive on flat ground even though the next 40 mm of translation calls for different clearance. At impact a directional load distinguishes the need to clear the toe from the need to bear weight.

## Isolated fixtures

`SpatialBody(morphology='human', terrain=TerrainFixture(kind))` compiles the original human with optional static collision geometry. Course travel is along world +X for ascent and −X for descent. The ramp is a 3° wedge with level approaches on either end of the incline. The single step is 45 mm high. The stair flight has 45 mm rises and 320 mm intermediate treads. All surfaces are 2 m wide. The original ground plane remains below the raised pieces.

Flat compiled through the fixture path exactly matched the unmodified model at every sample of 50 free physics steps on each of three starts, including foot contacts and sensor outputs. Both feet had loaded contacts on the proper geom in every prescribed flat, ramp and single-step stance. Ramp pitch error was below 4e-9 degrees in all 12 foot readings, counting both directions. All 18 prescribed stair poses contacted the intended tread with both feet. This checks contact geometry and sign in both directions. Pitch used an ideal attitude reference and the pose was prescribed.

On the edge comparison, each matched pair started with 600 mm/s forward speed and both soles 20 mm above the floor. The flat controls contacted the floor at 62 ms. The raised edge gave the following first contacts. Loads sum the two feet.

| Seed | Clear flat / step after geometric +40 mm shift | Precontact samples with identical sensed values | Edge impact | Front normal load | Sole-up support load |
|---|---:|---:|---:|---:|---:|
| 123 | +20 / −25 mm | 16 | 32 ms | 364 N | 0 N |
| 527 | +20 / −25 mm | 17 | 34 ms | 360 N | 0 N |
| 941 | +20 / −25 mm | 19 | 38 ms | 372 N | 0 N |

These are short passive releases in free-body physics, with no controller, root support, or post-release pose edits. Before impact the largest matched difference was exactly zero in sole touch, ankle angles/rates, head angular velocity and specific force. At its first contact the flat twin had positive sole-up load and zero front normal load in each trial. Summed scalar normal load alone counts a riser collision in the same channel as a load-bearing contact. This demonstrates a load-direction distinction at the patch port. It does not show that the scalar first-lift policy would launch from these specific impacts.

## Fixed-input replay and next link

The existing planar hand effort reference consumed the saved forward speed and zero slope before contact. In all three pairs its precontact output difference was zero across all 25 alignments of its 50 ms tick. Rephasing uses identical, nominal-speed history on both arms so the conclusion does not depend on the filter's first tick straddling impact. This is a fixed-input replay using simulator root speed as a diagnostic reference for sensed forward speed. The earlier probe passed for all three seeds at the normal tick phase. The committed result adds all tick phases and the directional load split on the same starts.

For the core's support-to-lift port, the evidence favors gravity-aligned support load as the candidate input to a support decision, with a separate front-strike input for a reactive lift. Replacing the ideal attitude and solver load needs local pressure/shear and gravity-referenced foot orientation that pass the isolated tests at the same tolerance and latency. Anticipatory clearance would require another reachable cue, such as a prior touch or an independently tested lookahead sense. The analytic terrain height here only places the prescribed fixtures and scores clearance. The core terrain observation stays unavailable. No live gait transfer was run because the flat core first-lift diagnostic had not established a supported lift. Speed tracking, landing after a real swing, stair completion and fall rate remain unmeasured.
