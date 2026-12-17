# What makes the kraken pulse?

Starting point 1e80852f. Owner question: "Let's find out where the pulsating comes from!"

Prediction before measuring. I suspect delayed recurrence. If it sets the pace, the jet command and arm torques should keep their frequencies under a constant sensory sample. If closing the body loop is essential, they should fade or shift. If elasticity alone sustains the beat, it should survive cutting power in mid-swim. Check for aliasing at the movie's 25 frames/s against 50 simulation samples/s.

Lookup and reuse. The rhythm fly tests an external rhythm. Here the drive is unknown. Reuse free-test.mjs, the original archived birth and the live Sea and Cortex. L231 suggests testing return paths separately.

## The beat in the movie

Run `python kraken/pulse.py` from the root with NumPy and Node 22. [Probe](../../kraken/pulse.mjs), [analysis](../../kraken/pulse.py), [all measurements](../../kraken/results/pulse.json), [movie](../../kraken/results/free-swim.mp4). Same seed 11, MuJoCo, 50 Hz brain and no hive. No changes to the creature. The camera centres the mantle and the drawing keeps its size constant. The jet wash and dark suckers show commands. Arm positions and body speed come from physics.

After some irregular starts the jet crosses half power upwards at 2.36, 2.90, 3.44 and 3.98 seconds. In the last eight seconds its strongest nonconstant Fourier bin is 1.875 Hz, also seen sampling every other tick as in the movie. The period shortens a little toward the end. Mean signed arm torque and mean suction have the same peak. Mean tip reach has slower drift plus a 4.20 mm component at that frequency. Body speed has a 0.034 m/s component there.

## One change after four identical seconds

Each row starts from birth. The probe checks identical measured traces up to tick 200. Analyse ticks 401 to 800, with frequency spacing 0.125 Hz and no detrending beyond removing the mean. Amplitudes are twice the absolute Fourier coefficient divided by sample count. A slow peak can just be a drift.

| Change | Jet peak, Hz | Jet amplitude at 1.875 Hz |
|---|---:|---:|
| Unchanged | 1.875 | .37589 |
| Zero angular velocity reading | 1.500 | .01231 |
| Half that sense | 1.750 | .05778 |
| Double that sense | 2.125 | .04472 |
| Hold sight constant | 1.875 | .37542 |
| Hold touch constant | 1.875 | .33834 |
| Hold effort constant | 1.875 | .35635 |
| Hold joint speeds constant | 1.625 | .04735 |
| Hold joint angles constant | 2.000 | .03333 |
| Hold all senses at 4 s | .125 | .000018 |
| Only turn rate updates | 1.375 | .00090 |

Holding the turn reading at its positive 4 s value differs from setting it to zero. The first leaves mostly slow variation. Joint angles and speeds also tune timing. Removing jet output left a 3.74 mm reach component and rhythmic suction. Silencing every actuator left under .005 mm at this frequency. A jet-driven mechanical oscillator alone fits poorly.

## The surprise from holding still

My prediction of an unchanged intrinsic rhythm failed. A single freeze at 4 s also badly undersold the brain. Copy the full field history and expectations every 20 ms from 4.00 through 4.54 s. In isolation feed each copy its own constant sample for 12 seconds. In the last eight, 16 jet traces oscillate with standard deviation above .24 and peaks from 1.125 to 1.375 Hz. The other 12 have standard deviation below .001. These are neighbouring samples of one swim, not independent animals.

Keep the 4.32 s brain and 4.32 s inputs fixed. Replace just turn rate (-.096 rad/s) by the 4.00 s reading (+.500). Jet standard deviation falls from .254 to below .001. With the same 4.32 s inputs but the earlier brain state, a fast 16.625 Hz oscillation appears. Both input and history matter. The earlier saved state includes adaptive expectations as well as recurrent activity.

## A candidate timing loop

In each lobe, cell 25 receives angular velocity and contributes to the jet readout alongside effort cell 27. It excites 28, which excites 4, which inhibits 25. Delays sum to five brain ticks. This is negative feedback embedded in a larger network. It does not by itself explain a 26 to 27 tick cycle.

Cut one directed input in all eight lobes without rescaling the others. In live water, cutting 25 to 28, 28 to 4 or 4 to 25 leaves .00167, .00517 or .00199 jet amplitude at the original frequency. A control cut 7 to 5 leaves .35608. Each loop cut also silences the isolated 4.32 s pulse (standard deviation below .001). Increasing the first delay from one to three ticks shifts the live peak to 1.75 Hz. Cutting 25 to 9 instead exposes a fast 16.625 Hz peak. This loop is implicated, not uniquely necessary for every rhythm or proven sufficient on its own.

Restoring 25 to 28 at 8 s after a four-second cut does not restore the old beat over the remaining eight seconds (.00904 at 1.875 Hz). Reconnection leaves a different body and internal history. Next swap those independently at reconnection. These exploratory choices followed inspection of the original run. Check independent starts and perturbation times before generalizing. No evidence yet that pulsating helps the animal.
