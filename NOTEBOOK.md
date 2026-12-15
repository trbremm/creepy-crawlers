# Bench notes

## 1 · Before the first sweep

Eight equally phased transparent sheets. Advance the ring mismatch phase and read the spatial mean across the stack. I expect rings moving the grid to leave a DC imprint through correlation. Grid moving rings and plain overlay should cancel in opposite pairs. A mean smaller than 0.0001 in the first case or larger than that in either control would challenge this at the chosen scale.

My hunch is that steep warping will make the stack visibly breathe even with eight sheets (peak to peak above 1% of its absolute mean). Compare three twists with the same offset and stroke. Double spatial and temporal resolution separately. A reversal of the strongest twist or a change above 5% in a resolved signal would worry me. Compare the fine product separately to the ideal difference channels. I expect fast terms to mostly wash out spatially (mean error below .005).

## 2 · After the null

DC below 3e-16 at all twists for ideal RG. The relative breathing test has no denominator. At 9 degrees the ripple changed by a third with finer pixels. Fine RG at 5 degrees crossed my .005 error bound at 128. Keep all of it.

Prediction before follow-up. At fixed position uniform phase erases the ring origin. The remaining shift-weighted grid should be odd under central inversion since the grid is even. Split left/right at 9 degrees. Expect opposite means above 1e-4 in magnitude and a spatially uniform oscillator replacing rings to reproduce the DC map within 1e-8 RMS. Failure of either would weaken that explanation. Eight sheets select multiples of eight, so a single probe should retain an eighth harmonic above 1e-6 for RG and below 1e-12 for GR. Repeat the troublesome 5 degree fine mean at 256 and 512. I suspect drift below .0005 between those two.

## 3 · Feedback prediction

Drive the next phase at .2 cycles per second plus the local reading at (.13,-.09), starting at zero. I expect one sheet to trap phase (less than .01 cycle motion in last five seconds) while eight keep turning (over .5 cycle). Compare identical initial conditions and constant speed, then halve Euler step. A switch of regime would undermine the result.

## 4 · Why backward?

The half-window result and piston test passed. The one-sheet phase stopped and eight ran backward, violating my positive travel prediction. The fine mean moved .000637, failing convergence. Before attributing reversal to dynamics, replace the eight-sheet signal with its cycle mean on the same initial drive. Predict final position within .001 cycle of the full loop at 30 s. Subtract that mean from the live signal and expect forward travel within .001 of six turns. Larger discrepancies would suggest ripple matters. For the fine case double phase samples twice at 256. Expect the second change to be smaller than the first, otherwise leave temporal convergence open.

## Readout

Reproduce in order with node sweep.js, node probe.js, node test.js and node browser-test.js. All values below refer to difference waves except the fine checks.

At 128² and 32 phases, the left and right means were +0.004801 and −0.004801. The 64² estimate was ±0.004822. Replacing the radial wave with a single common cosine changed the averaged image by just 1.02e−16 RMS. At each pixel a full cycle samples the same distribution of R regardless of radius. Under (x,y) → (−x,−y), substitute −R for R. The even grid restores the same displaced sample while the multiplier changes sign. A symmetric window hides that signed image. This argument concerns uniform phase sampling. A trapped loop does not sample uniformly.

Eight equal offsets cancel every Fourier order except multiples of eight by the geometric sum. At the probe the normalized complex coefficient magnitude at eight was 0.00006385 for RG and below 5e−18 for GR. GR is linear in the time sinusoid. RG samples a sinusoid at a sinusoidally shifted position. The eighth harmonic is a consequence of sampling and nonlinearity. It takes no collective oscillation to produce it.

| Drive | Turns after 30 seconds at 120 Hz |
| --- | ---: |
| One sheet | −0.143976 |
| Eight sheets | −3.580482 |
| Constant cycle mean | −3.580468 |
| Eight with mean removed | +5.999999 |

At 60 Hz the eight-sheet result changed by less than 0.000001 turn and one sheet reached the same stop. Open loop at 60 Hz gave six turns. The signed cycle mean of −0.319349 overwhelms the +0.2 drive. The constant control explains nearly all the reversal. Moving the probe changes the bias. No general stability claim follows from this one initial condition.

Fine RG at 5° gave −0.005822 and −0.005185 at 256² and 512² with 24 phases. At 256² raising the phase count to 48 and 96 gave −0.005529 and −0.005495. Temporal changes shrank but spatial convergence remains open. Sampling 24 phases for eight sheets only gives three distinct stack offsets per stack period. The original ripple rankings are unreliable. Next try a continuously rotatable split aperture and see whether the signed response follows the shear or the nearest grid axis.
