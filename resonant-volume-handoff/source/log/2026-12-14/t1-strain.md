# T1 · prediction before the material test

Use one contraction law along each physical bond. A lateral mirror should
reverse lateral displacement and lateral readout, preserving axial movement,
bond lengths, concentration and the magnitude of the probe change. Two
mirrors should restore the original response. Exchange physical sides with
the sensor and readout frames as a separate test.

I expect a delayed pulse during residual strain to alter a subsequent fixed
probe after clearing all state except rest lengths. Require a change above
1e-6 in arrow norm and ten times the late and no-pulse controls on at least
four of five saved rolls per seed. A frozen coupling must erase it. If the
effect survives a shape reset or follows trial labels, reject the mechanism.
A wait is a noise control. A changed output alone says nothing about whether
a forecast improved. No device connection or behavioural promotion.

## Result · a short window for changing the resting shape

The [material kernel](../../volumes/material.py) uses 16 interior points,
32 fixed port points, overdamped bonds and a weak return force toward the
original cloud. Only the local sensory activity releases transmitter.
It diffuses on the mechanical graph and temporarily contracts bonds.
An external pulse changes rest lengths in proportion to excess signed
strain near one fixed site. Recompute the original radial and axial
couplings from displaced points, keeping the readout basis fixed.
At rest, the largest reconstructed weight error was below 0.000001.

Replay the first 12 locator increments from command onset or wait start,
with host sample intervals, on each of three independent shelf seeds.
After the pulse, transfer only bond rest lengths to a fresh matching
volume, equilibrate six simulated seconds, and apply the same arrow for
eight steps. Measure Euclidean change in the final response against
an untouched volume. These are arrow units with no distance calibration.

| Delay after session 12 input | Seed 1 | Seed 2 | Seed 3 |
|---|---:|---:|---:|
| 150 ms | 0.00010982 | 0.00017632 | 0.00005520 |
| 500 ms | 0.00001062 | 0.00001160 | 0.00000501 |
| 1 second | 0 | 0 | 0 |
| 5 seconds | 0 | 0 | 0 |

Five rolls passed per seed, both waits showed zero effect. These are
repeated measurements on seven recordings. Freezing the coupling erased
the change. Transfer and natural washout differed by at most 4.7e-13.
In session 12, suppressing secretion abolished the effect. Moving the
pulse across the cloud reduced it below 0.000001. A full material restart
from serialized state before the pulse reproduced subsequent updates.

The straight, reflected and twice reflected seed 1 lateral responses were
0.190205, −0.190205 and 0.190205. Forward response stayed 0.273329.
We reflected the cloud, sensor and readout bases, site and stimulus.
Reversing interior point indices as well left the mirror result intact.
This tests local coordinate symmetry within one volume. Physical motor
asymmetry and propagation across separate volumes remain open.

Receipt cd77ec6295774a97d171cc1dacfb5fa4e51eb8a3f4741edafd5c11d731accd3b.
The [experiment](../../pandora/strain_lab.py) uses an experimental
[Mendel recipe](../../mendel/material.py) with fixed parameters and a
local validator. No general genome admission or behavioural promotion.
The evaluator raised Need 13 for a field-generated discrepancy pulse.
