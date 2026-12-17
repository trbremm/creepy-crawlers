# How many touches change the beat?

Start 407b39cd. Follow the touch swap from the split effort test. Prediction before measuring. I suspect persistent contact at one arm changes the phase of a group of lobes. Compare the average of individual amplitudes with the amplitude of their average. If both fall together, phase cancellation is insufficient. Transfer each changed arm and segment separately in both directions. Check whether a single changed sample can do it.

Lookup for touch synchrony phase found no matching shelf job. Reuse the donor procedure in kraken/effort.mjs, the original Sea checkpoint and Cortex, and verify against quiet.json and effort.json. These are sensory interventions in a copy of the isolated brain.

## Two recordings narrow to one contact

Run `node kraken/touch-switch.mjs` and `node kraken/touch-live.mjs` on Node 22. [Donors](../../kraken/touch-donors.mjs), [fixed test](../../kraken/touch-switch.mjs), [fixed measurements](../../kraken/results/touch-switch.json), [live test](../../kraken/touch-live.mjs), [live measurements](../../kraken/results/touch-live.json). No changes to the swimmer. I regenerate both donors from birth and check every jet sample against quiet.json and the four starting amplitudes against effort.json.

From the original 8 s checkpoint take the two quiet-arm donor records from [the effort split](0226-kraken-effort.md). A was generated with motion replay, B with motion and effort replay. For isolated tests both get the same recorded motion and effort from the original swimmer. Other senses stay specific to each donor. Measure the 1.875 Hz Fourier component (twice the magnitude of the mean complex projection) over 400 ticks. All indices below start at zero.

The recordings differed at 1,363 binary touch samples across ten segments on five arms. Jet amplitudes started at .16493 and .36521. Swapping all touch entries produced .36487 and .16504. Just arm 5, segment 3 produced .370 and .166. In B that contact stayed on. A lost contact at tick 54, regained it at 70 and lost it again at 78. None of the other nine segment swaps changed either amplitude by .01.

## A window 20 milliseconds wide on this grid

Try each of the 338 differing samples at that segment separately in both directions. Only adding touch at tick 60 (9.20 s input) raised A above .30, to .35436. Its neighbours at 59 and 61 gave .16520 and .16231. Removing the same tick from B left .36500, and no single deletion took B below .36. Flip each of 64 contact bits separately at tick 60 in A. Only this one passed .30. These thresholds describe an exploratory search, not a held-out test. The gap between samples is 20 ms. We have no resolution within a tick.

The altered replay continues crossing half thrust through tick 388. The unchanged replay last crosses upward at 208. Despite identical later inputs, the first absolute departure above .1 in cell 25 occurs at 74 in lobe 5, at 79 in its neighbours 4 and 6, at 97 and 99 in 3 and 7, at 105 in 2 and 0, and at 124 in the opposite lobe 1. This is a threshold crossing sequence, not a measured conduction velocity. Adjacent lobes are directly coupled in Cortex.

My phase cancellation prediction failed. Mean individual cell 25 amplitude in A was .368, with combined amplitude .368. In B these were .800 and .797. For the last 100 samples of A, subtract each lobe's block mean and project at 1.875 Hz. The mean individual amplitude was .119 vs .780 with the selected extra touch. Combined amplitudes were .118 vs .772. Activity weakened inside lobes even though their projections stayed aligned.

## The intact animal did not show that switch

Flip the corresponding sensor on just one tick from the original checkpoint with normal movement and feedback. Its bit was already on. Removing it at tick 60 gave .37700 vs .37589 unchanged, with 59 and 61 giving .37591 and .37388. These are different initial sensory histories and the opposite direction of change. This does not show that poking a swimming arm starts a beat. The artificial touch altered neither pressure nor collision forces directly.

Next distinguish local persistence from propagation. Replay the selected extra touch but replace only outgoing lateral messages from lobe 5 with its unperturbed history. Then try sending the changed messages for a short window. Check whether the nearby lobes need a sustained signal or just a brief push. Keep each receiver's own sensory record fixed.
