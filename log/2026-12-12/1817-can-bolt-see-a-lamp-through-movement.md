## 2026-12-12 18:17 — Can BOLT see a lamp through movement

Base 10a962fe. A scalar, omnidirectional lux reading at one point cannot distinguish lamps on the same circle. Roll first along one axis then a quarter turn away. Compare opposite ends of each sweep using the paired folded lamina from the pillbug. Join each signed answer to a unit vector at the sampled heading. Sum the vectors for a bearing. The pilot gets delayed noisy light and heading packets only. The lamp position, body pose and distance go to physics, rendering and scoring. Fixed pulses, turn feedback, brightness scale and stop threshold are scaffolding.

Prediction: the first bearing is typically within 30 degrees on a .6 m circle. More than half of the runs finish within .15 m on fresh directions. Compare turning in place, shuffling stored headings while leaving the turn controller intact, and direct subtraction. Also try the magnetic disturbance. Keep stalled runs. The real BOLT north reference is not a continuous compass stream. No hardware commands.

Pilot radius .60 m every 30 degrees from due right seeds 11-22. All 12 eye and subtraction runs reached within .15 m, one scrambled. A stationary sweep lacked contrast in 9/12. Allow all variants to pursue even spurious estimates under the same confidence rule. First-bearing score counts absent bearings as failures. Freeze and test 16 directions offset by .37 sectors with three heading and seed blocks. Rotate .42, .51 and .60 m radii. Assess magnetic distortion separately.

Magnetic hill median reported bearing error 39.7 degrees but 48/48 arrivals. Hypothesis: the turn feedback reads the same shifted coordinates as the memory. Add 90 degrees to every heading packet in each of 48 runs. Expect identical final positions and time despite rotated internal arrows. Scrambling only the stored headings breaks this equivalence.

## Two sweeps

Open [The moving eye](../../docs/bolt/moving-eye.html). Run node sphero/check-moving-eye.mjs --fresh --raw, node volumes/bolt-senses.cjs and python sphero/check-eye-browser.py. One steady lamp, synthetic 10 Hz light and heading, 60 and 80 ms simulated delays. The pilot waits for six recent readings per endpoint, feeds the two averages to frozen glam_s3 in both orders, and combines the signed contrasts on two measured axes. Direction control has no position input. Handwritten pulses and turning make each measurement. The score uses actual endpoint distance.

| Condition | Within 15 cm / 48 | First bearing within 30 degrees | Median miss |
| --- | --- | --- | --- |
| Folded eye | 48 | 48 | 12.2 cm |
| No translation during scans | 0 | 2 | 51.0 cm |
| Scrambled stored angles | 2 | 5 | 82.9 cm |
| Direct subtraction | 48 | 48 | 12.2 cm |
| Magnetic disturbance | 48 | 7 | 12.0 cm |

39 stationary runs produced no first bearing. A noise estimate can still trigger pursuit. Scrambling stopped 13 runs at a wall. Eye and subtraction had median first errors of 2.60 and 2.56 degrees. No advantage for the visual circuit established. The constant 90 degree shift left all final positions equal within a micrometre and all times identical. Chrome showed 327 and 57 degrees, both ending 11 cm away. Spatial magnetic distortion need not cancel like a constant rotation. A lamp close to a wall or varying in brightness may defeat the probe. No hardware commands or calibration.
