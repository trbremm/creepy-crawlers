# Can the pulse get past the jet readout?

Start 6ff03dba. Lookup for kraken effort replay found no matching part. Reuse quiet.mjs, the original Sea and two copies of Cortex. Cell 27 receives effort and has two ways to affect output. It directly contributes to the jet and sends a delayed signal to cell 23.

Prediction before testing. I suspect replayed effort drives the visible puff directly. If so, sending recorded effort only to the jet calculation should recover most of the pulse. Sending it only into the network should fail. Check the internal loop and arm requests too. Test the split on identical inputs before letting the changed jet move the body. Remove the recordings and look again.

## Split the return path

Run `node kraken/effort.mjs` from root on Node 22. [Code](../../kraken/effort.mjs) and [spectra](../../kraken/results/effort.json). Start all conditions at the live 8 s checkpoint. Record a normal continuation. From 8 to 16 s, keep arm torque delivery at zero in all interventions and replay the recorded turn rate, joint angles and speeds. The arms still receive commands internally. Suction and jet remain powered. The previous motion-only and motion-plus-effort jet traces match exactly.

For the split, maintain a second field from the same initial conditions with the alternative effort history. Cell 27 has no incoming links from other cell types. Read only its value from the twin when computing the absolute difference from cell 25 at the jet. In the direct condition only the jet calculation gets recorded effort through its twin. In the network condition the brain receives recorded effort but the jet reads the twin's cell 27 driven by actual effort. Changing this readout can change the next physical input. For a fixed comparison, replay all other senses from the motion-only trial. The two configurations sharing internal inputs match exactly on every measured internal and arm channel there.

| Recorded effort goes to | Fixed jet | Moving jet | Moving cell 25 | Cell 28 | Cell 4 | Requested torque |
|---|---:|---:|---:|---:|---:|---:|
| Neither | .025 | .025 | .319 | .156 | .186 | .00574 |
| Jet only | .164 | .136 | .303 | .230 | .265 | .00516 |
| Network only | .035 | .072 | .799 | .775 | .906 | .00878 |
| Both | .165 | .365 | .797 | .775 | .905 | .00895 |
| Both, delayed 13 ticks with wrap | .134 | .307 | .797 | .780 | .911 | .00863 |
| Unmodified animal | n/a | .376 | .812 | .797 | .925 | .00865 |

Entries are 1.875 Hz amplitudes over 400 ticks, twice the magnitude of the mean complex Fourier projection. Cell activity is averaged across the eight lobes before projection, torque across all 64 requests. These are command and field amplitudes, not displacement or phase alignment.

The prediction worked on fixed inputs and failed on the moving animal. In particular the network alone recovered 98% of cell 25 amplitude while the jet showed only 19% of its original component. The direct calculation can hide the internal pulse. This is a replay intervention, not evidence that the brain wants to create sensations.

At 16 s remove every replay and return the normal readout, keeping torque suppressed until 24 s. In the both condition cell 25 now peaks at 1 Hz with amplitude .408 and the jet is dominated by slow variation. Even the unmodified animal has shifted to 2 Hz (cell 25 amplitude .801). The original pattern did not persist unchanged. Single checkpoint and one birth, with no causal claim about purpose.

Why did both paths together differ so much between fixed and moving runs? Swap one remaining channel at a time between those two sensory records while keeping the same motion and effort recording. I suspect contact, because the animal was touching food throughout.

Swapping the binary touch history from the both run into the motion-only background raised fixed jet amplitude from .16493 to .36487. The reverse swap lowered it from .36521 to .16504. Pressure, vision, reserve depletion and hunger each moved the result by less than .00012 in either direction. This identifies a difference between two recordings. It does not show that live touch is necessary in an intact animal. Holding touch at 4 s previously left the pulse strong.

Next isolate which arm, segment and duration of touch carries the difference. Inspect whether a single differing bit can redirect activity in one lobe and whether a contact-free world exhibits a similar switch. Preserve the two donor trajectories. Separate a lobe changing its rhythm from several lobes synchronizing.
